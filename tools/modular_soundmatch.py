"""Private modular Sound Match releases: exact identities, selective restore, deltas."""
import argparse,base64,hashlib,io,json,re,struct,zipfile
from pathlib import Path,PurePosixPath

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def safe(root,name):
 p=PurePosixPath(name)
 if p.is_absolute()or '..'in p.parts or ':'in name or '\\'in name:raise ValueError('Unsafe path')
 target=root.joinpath(*p.parts)
 if not target.resolve().is_relative_to(root.resolve()):raise ValueError('Unsafe resolved path')
 return target

def audio_encode(data,suffix):
 """Convert WAV only when both decoded samples and original container rebuild exactly."""
 if suffix.lower()!='.wav' or data[:4]!=b'RIFF' or data[8:12]!=b'WAVE':return data,{'codec':'raw'}
 import numpy as np,soundfile as sf
 pos=12;fmt=None;start=None;size=None
 while pos+8<=len(data):
  tag,n=struct.unpack_from('<4sI',data,pos)
  if tag==b'fmt ':fmt=data[pos+8:pos+8+n]
  if tag==b'data':start=pos+8;size=n;break
  pos+=8+n+(n&1)
 if fmt is None or start is None or start+size>len(data):return data,{'codec':'raw'}
 code,channels,rate,_,align,bits=struct.unpack_from('<HHIIHH',fmt)
 if code not in (1,3)or bits not in (16,24,32)or align!=channels*bits//8:return data,{'codec':'raw'}
 try:
  samples,sr=sf.read(io.BytesIO(data),dtype='float64',always_2d=True)
  if sr!=rate or not np.isfinite(samples).all():return data,{'codec':'raw'}
  stream=io.BytesIO();sf.write(stream,samples,rate,format='FLAC',subtype='PCM_16'if code==1 and bits==16 else'PCM_24')
  flac=stream.getvalue();decoded,dsr=sf.read(io.BytesIO(flac),dtype='float64',always_2d=True)
  if dsr!=rate or not np.array_equal(samples.view('uint64'),decoded.view('uint64')):return data,{'codec':'raw'}
  recipe={'codec':'wav-flac','format':code,'bits':bits,'prefix':base64.b64encode(data[:start]).decode(),'suffix':base64.b64encode(data[start+size:]).decode(),'pcm_sha256':sha(struct.pack('<III',rate,len(samples),channels)+samples.astype('<f8').tobytes()),'rate':rate,'frames':len(samples),'channels':channels}
  if audio_decode(flac,recipe)!=data:return data,{'codec':'raw'}
  if len(flac)+len(encoded(recipe))>=len(data):return data,{'codec':'raw'}
  return flac,recipe
 except (ValueError,RuntimeError):return data,{'codec':'raw'}

def audio_decode(blob,recipe):
 if recipe['codec']=='raw':return blob
 import numpy as np,soundfile as sf
 samples,rate=sf.read(io.BytesIO(blob),dtype='float64',always_2d=True)
 if sha(struct.pack('<III',rate,len(samples),samples.shape[1])+samples.astype('<f8').tobytes())!=recipe['pcm_sha256']:raise ValueError('PCM identity differs')
 if recipe['format']==3:body=samples.astype('<f4').tobytes()
 else:
  values=np.rint(samples*(2**(recipe['bits']-1))).astype('<i4')
  body=values.astype('<i2').tobytes()if recipe['bits']==16 else values.view('uint8').reshape(-1,4)[:,:recipe['bits']//8].copy().tobytes()
 return base64.b64decode(recipe['prefix'])+body+base64.b64decode(recipe['suffix'])

class Packs:
 def __init__(self,dest,limit,prefix=''):self.dest=dest;self.limit=limit;self.prefix=prefix;self.open={};self.packs={};self.objects={}
 def add(self,data,tier,family):
  h=sha(data)
  if h in self.objects:return h
  key=self.prefix+tier+'-'+re.sub('[^a-z0-9_-]','_',family.lower());state=self.open.get(key)
  budget=min(self.limit,99_000_000)if tier=='core'else self.limit
  if len(data)>budget-1024*1024:raise ValueError('Object exceeds pack budget; split source explicitly')
  if state is None or state['bytes']+len(data)>budget-1024*1024:
   if state:state['zip'].close()
   number=1 if state is None else state['number']+1;name=key+f'-{number:03}.zip'
   state=dict(number=number,name=name,bytes=0,zip=zipfile.ZipFile(self.dest/name,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6));self.open[key]=state;self.packs[name]=dict(tier=tier,family=family)
  state['zip'].writestr('objects/'+h,data);state['bytes']+=len(data);self.objects[h]={'pack':state['name'],'bytes':len(data)};return h
 def close(self):
  for s in self.open.values():s['zip'].close()
  for name,p in self.packs.items():
   data=(self.dest/name).read_bytes();p.update(bytes=len(data),sha256=sha(data))
   if len(data)>self.limit:raise ValueError('Pack exceeds budget')

def build(backup,current_db,source,dest,previous=None):
 dest.mkdir(parents=True,exist_ok=False);source=source.resolve();workspace=source.parent
 with zipfile.ZipFile(backup)as old:
  inv=json.loads(old.read('inventory.json'));original=inv['files'];db=json.loads(current_db.read_bytes());records={};owners={};roles={};families={}
  def mark(h,f,role):
   if isinstance(h,str):owners.setdefault(h,set()).add(f);roles.setdefault(h,set()).add(role)
  for sid,s in db['stages'].items():
   f=db['presets'][s['preset_id']]['family'];family=families.setdefault(f,{'current':set(),'history':set(),'stages':[]});family['stages'].append(sid)
   for h in (s.get('source'),s.get('reference')):mark(h,f,'references');family['current'].add(h)
   for h in s.get('candidates',[]):mark(h,f,'history');family['history'].add(h)
   if s.get('current_best'):h=s['current_best']['sha256'];mark(h,f,'current');family['current'].add(h)
   for h in s.get('owner_approved',[]):
    if isinstance(h,str):mark(h,f,'current');family['current'].add(h)
   mr=s.get('metric_reference')
   if mr:mark(mr['sha256'],f,'references');family['current'].add(mr['sha256'])
  required=set()
  def hashes(v):
   if isinstance(v,str)and re.fullmatch('[a-f0-9]{64}',v):required.add(v)
   elif isinstance(v,dict):
    for x in v.values():hashes(x)
   elif isinstance(v,list):
    for x in v:hashes(x)
  for s in db['stages'].values():
   if s.get('current_best'):hashes(s.get('reproducible_recipe',{}))
  aliases={}
  for name,r in original.items():aliases.setdefault(r['sha256'],[]).append(name)
  packs=Packs(dest,399_000_000);excluded={};converted=0
  audio_ext={'.wav','.flac','.mp3','.aiff','.aif','.ogg'}
  # All loose audio is retained, including uncatalogued history. Nested containers
  # and embedded labs remain byte-preserved in the immutable full backup.
  for n,(h,names)in enumerate(sorted(aliases.items())):
   first=names[0];ext=Path(first).suffix.lower();is_audio=any(Path(x).suffix.lower()in audio_ext for x in names)
   if is_audio:
    fs=owners.get(h,set());f=next(iter(fs))if len(fs)==1 else'shared'if fs else'uncatalogued'
    rs=roles.get(h,set());tier='references'if'references'in rs else'current'if'current'in rs else'history'
    data=old.read('objects/'+h);assert sha(data)==h
    payload,codec=audio_encode(data,ext);converted+=codec['codec']=='wav-flac';obj=packs.add(payload,tier,f)
    records[h]=dict(sha256=h,bytes=len(data),paths=names,object=obj,encoding=codec,tier=tier,families=sorted(fs),kind='audio')
   else:
    private=first.startswith('r123/private_workspace/');replay_source=(first.startswith('core-integration/SkellCore/')and ext in ('.h','.cpp','.txt','.md'))or first.startswith('preset-integration/Source/chain/NativeMatched')or '/native-flangus/'in first or first.endswith('gridline/src/engine/FullReverbRef.h')
    include=first.startswith('preset-integration/licenses/')or first=='r123/private_workspace/recovery/R127/gridline/LICENSE'or h in required or (private and ext in ('.json','.py','.npz','.fst','.flp','.dll','.cpp','.h')and '/historical/'not in first and '/dependencies/'not in first)or replay_source or any(x.startswith('r123/private_workspace/')and '/historical/'not in x and Path(x).suffix.lower()in ('.json','.py','.npz','.dll')for x in names)
    if include:
     data=old.read('objects/'+h);assert sha(data)==h
     tier='core'if ext not in ('.fst','.flp')and (ext!='.npz'or len(data)<1_000_000 or h in required)else'history'
     obj=packs.add(data,tier,'data'if tier=='core'else'models-states');records[h]=dict(sha256=h,bytes=len(data),paths=names,object=obj,encoding={'codec':'raw'},tier=tier,families=[],kind='research')
    else:excluded[h]=dict(paths=names,bytes=original[first]['bytes'],reason='reused offline dependency/cache'if first.startswith(('integration-deps/','runtime','wheels/'))or '/dependencies/'in first else'backup-only original container, generated lab, build output or redundant artifact')
   if n%500==0:print('INDEXED',n,'/',len(aliases),'audio',sum(r['kind']=='audio'for r in records.values()),flush=True)
  # Current reusable source; no Git history or binary fixtures bundled twice.
  import subprocess
  public=dest/'source-snapshot.zip';subprocess.run(['git','-C',str(source),'archive','--format=zip','--output',str(public),'HEAD'],check=True)
  with zipfile.ZipFile(public)as z:
   for name in z.namelist():
    if name.endswith('/'):continue
    data=z.read(name);h=sha(data);obj=packs.add(data,'core','data')
    paths=sorted(set(records.get(h,{}).get('paths',[])+['r123/'+name]));records[h]=dict(sha256=h,bytes=len(data),paths=paths,object=obj,encoding={'codec':'raw'},tier='core',families=[],kind='source')
  public.unlink()
  for name,data in [('vocal-errors.json',current_db.read_bytes()),('inventory.json',encoded(inv))]:
   h=sha(data);obj=packs.add(data,'core','data');records[h]=dict(sha256=h,bytes=len(data),paths=[name],object=obj,encoding={'codec':'raw'},tier='core',families=[],kind='metadata')
  packs.close()
  bysha={h:r for h,r in records.items()}
  for f,v in families.items():
   for tier in ('current','history'):v[tier]=sorted(h for h in v[tier]if h in bysha)
   v['stages'].sort()
  index=dict(schema='skell.modular-release.v1',backup_sha256=json.loads((backup.parent/'FINAL_DELIVERY.json').read_bytes())['sha256'],original_root=inv['original_root'],files=records,objects=packs.objects,packs=packs.packs,families=families,backup_only=excluded,dependencies={'JUCE':'Reuse existing verified Quick4/JUCE 8.0.12 offline cache; not duplicated','Python':'Reuse Python 3.12 and verified numpy/scipy/soundfile environment or install project requirements'},flac_converted=converted,privacy='Private fitted data/audio. No remote publication performed.')
  index['release_id']=sha(encoded(index));(dest/'release-index.json').write_bytes(encoded(index))
  (dest/'RESTORE.md').write_text('''# Modular private Sound Match release
Keep release-index.json and modular_soundmatch.py beside downloaded packs.
Use `python modular_soundmatch.py plan release-index.json FAMILY` to list only required ZIPs.
Download those ZIPs, then `python modular_soundmatch.py restore release-index.json DEST FAMILY`.
Add --history for historical alternatives. Shared objects are downloaded once, with aliases reconstructed by exact original SHA-256. WAV-to-FLAC conversion retains and reconstructs original headers/chunks; floating-point files that cannot roundtrip exactly remain original lossless bytes. No lossy substitution is allowed.
CORE packs include current code, fitted data, database, manifests and evaluators; audio packs are separate. Original listening HTML and original archive containers remain in the full backup and are excluded here. Reuse the existing verified Quick4/JUCE and Python caches; native playback bridges are included, compiler/system SDKs are prerequisites.
Historical absolute paths inside research evidence remain unchanged. The frozen replay command is `python DEST/r123/tools/master_development_kit.py replay DEST STYLE SOURCE OUTPUT.flac`, using the existing scientific Python environment. Evaluators use the original full reference/scoring window; playback excerpts remain separate.
An incremental ZIP is generated with `delta NEW_INDEX PREVIOUS_INDEX OUTPUT.zip`; apply with `apply DELTA.zip DEST`. Only changed/new logical files are written, dirty existing files are refused, removals are reported without deleting history. The complete original backup is retained.
''')
  import shutil;shutil.copy2(Path(__file__),dest/'modular_soundmatch.py')
  print('BUILT',len(records),'unique files',len(packs.packs),'packs','FLAC',converted,flush=True)
 finalize(dest/'release-index.json',backup,source)
 if previous:delta(dest/'release-index.json',previous,dest/'INCREMENTAL.zip')

def finalize(index_path,backup,source):
 """Assign shared payloads by strongest role, and retain exact nested states."""
 index=json.loads(index_path.read_bytes());directory=index_path.parent;opened={}
 def payload(obj):
  name=index['objects'][obj]['pack']
  if name not in opened:opened[name]=zipfile.ZipFile(directory/name)
  data=opened[name].read('objects/'+obj)
  if sha(data)!=obj:raise ValueError('Staged payload differs')
  return data
 dbrow=next(r for r in index['files'].values()if 'vocal-errors.json'in r['paths']);db=json.loads(audio_decode(payload(dbrow['object']),dbrow['encoding']))
 owners={}
 for h,r in index['files'].items():owners[h]=set(r['families'])
 for p in db['presets'].values():
  for h in p.get('states',[]):
   if isinstance(h,str):owners.setdefault(h,set()).add(p['family'])
 for _ in range(5):
  for h,a in db['assets'].items():
   if a.get('parent_sha256')in owners:owners.setdefault(h,set()).update(owners[a['parent_sha256']])
 extra={}
 with zipfile.ZipFile(backup)as z:
  inv=json.loads(z.read('inventory.json'))['files'];original_root=Path(index['original_root'])
  for h,a in db['assets'].items():
   if h in index['files']:continue
   for location in a['locations']:
    if 'member'not in location:continue
    try:path=Path(location['path']).relative_to(original_root).as_posix();data=z.read('objects/'+inv[path]['sha256'])
    except (ValueError,KeyError):continue
    for member in location['member'].split('!'):
     with zipfile.ZipFile(io.BytesIO(data))as inner:data=inner.read(member)
    if sha(data)!=h:raise ValueError('Nested state identity differs')
    name='r123/private_workspace/modular_states/'+h+'/'+Path(location['member'].split('!')[-1]).name
    extra[h]=data;index['files'][h]=dict(sha256=h,bytes=len(data),paths=[name],object=h,encoding={'codec':'raw'},tier='history',families=sorted(owners.get(h,set())),kind='research',original_container=location)
    break
 # Freeze the newest reusable source, including this finalizer, in CORE.
 import subprocess
 snapshot=directory/'source-final.zip';subprocess.run(['git','-C',str(source),'archive','--format=zip','--output',str(snapshot),'HEAD'],check=True)
 with zipfile.ZipFile(snapshot)as z:
  for name in z.namelist():
   if name.endswith('/'):continue
   path='r123/'+name;data=z.read(name);h=sha(data)
   for old in list(index['files']):
    r=index['files'][old]
    if path in r['paths']and old!=h:
     r['paths'].remove(path)
     if not r['paths']:del index['files'][old]
   if h not in index['files']:
    extra[h]=data;index['files'][h]=dict(sha256=h,bytes=len(data),paths=[path],object=h,encoding={'codec':'raw'},tier='core',families=[],kind='source')
   else:
    r=index['files'][h];r['paths']=sorted(set(r['paths']+[path]));r['tier']='core'
 snapshot.unlink()
 # Hints route only otherwise-unmapped history; they never confer approval.
 for h,r in index['files'].items():
  fs=owners.get(h,set())or set(r['families'])
  if not fs and r['tier']!='core':
   text=re.sub('[^a-z0-9]',' ', ' '.join(r['paths']).lower());hits=[]
   for f in index['families']:
    token=re.sub('[^a-z0-9]','',f.lower())
    if len(token)>=3 and token in re.sub('[^a-z0-9]','',text):hits.append(f)
    elif token=='up'and re.search(r'\bup\b',text):hits.append(f)
   if len(hits)==1:fs=set(hits);r['family_assignment']='path hint; routing only, not approval or file identity'
  r['families']=sorted(fs)
  if r['tier']=='history':
   for f in fs:index['families'][f]['history']=sorted(set(index['families'][f]['history']+[h]))
 # Older catalog rows predate hash-pinned dependency lists. This frozen full-chain
 # replay calls stage 2 directly; its fitted delay model must travel with CORE.
 if db['stages'].get('full-myers-main',{}).get('current_best'):
  path='r123/private_workspace/recovery/R130/stage-02-model.npz'
  row=next((r for r in index['files'].values()if path in r['paths']),None)
  if row is None:raise ValueError('Missing retained Myers full-chain delay model')
  row['tier']='core'
 routing={}
 for h,r in index['files'].items():
  obj=r['object'];t=10 if r['tier']=='core'else 3 if r['tier']=='references'else 2 if r['tier']=='current'else 1
  entry=routing.setdefault(obj,{'priority':t,'families':set(),'tier':r['tier']})
  entry['families'].update(r['families'])
  if t>entry['priority']:entry.update(priority=t,tier=r['tier'])
 import uuid
 packs=Packs(directory,399_000_000,'final-'+uuid.uuid4().hex[:8]+'-')
 for obj,entry in routing.items():
  fs=entry['families'];family='data'if entry['tier']=='core'else next(iter(fs))if len(fs)==1 else'shared'if fs else'uncatalogued'
  data=extra[obj]if obj in extra else payload(obj);assert packs.add(data,entry['tier'],family)==obj
 packs.close()
 for z in opened.values():z.close()
 for name in index['packs']:(directory/name).unlink()
 index.update(objects=packs.objects,packs=packs.packs,source_commit=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip(),nested_states_extracted=len([r for r in index['files'].values()if 'original_container'in r]))
 index.pop('release_id',None);index['release_id']=sha(encoded(index));index_path.write_bytes(encoded(index))
 import shutil;shutil.copy2(Path(__file__),directory/'modular_soundmatch.py')
 print('FINALIZED',len(index['packs']),'packs; exact nested states',index['nested_states_extracted'],flush=True)
 refresh_core(index_path,backup,source)

def refresh_core(index_path,backup,source):
 """Keep essential notices, dependency locks and current reusable source in CORE."""
 index=json.loads(index_path.read_bytes());directory=index_path.parent;extra={}
 with zipfile.ZipFile(backup)as z:
  inv=json.loads(z.read('inventory.json'))['files'];versions=[]
  for name,r in inv.items():
   if name.startswith('preset-integration/licenses/')or name=='r123/private_workspace/recovery/R127/gridline/LICENSE':extra[name]=z.read('objects/'+r['sha256'])
   # Compact standalone preset recipes are required state, not redundant audio containers.
   if name.startswith('r123/private_workspace/')and name.endswith('.skellpreset')and r['bytes']<1_000_000:
    extra[name]=z.read('objects/'+r['sha256']);index['backup_only'].pop(r['sha256'],None)
   if name.startswith('runtime_deps/')and name.endswith('.dist-info/METADATA'):
    text=z.read('objects/'+r['sha256']).decode('utf8',errors='replace');fields={k:v for k,v in re.findall(r'^(Name|Version): (.+)$',text,re.M)};versions.append(dict(fields,metadata_sha256=r['sha256']))
 extra['DEPENDENCIES.json']=encoded({'packages':versions,'reuse':'Existing verified scientific Python/Quick4/JUCE offline caches; no repeated runtime included','JUCE':'8.0.12','Quick4_offline_kit_sha256':'cd3e689c410cf4a7f6503659b0125a36c1c9e001f50b83fa29a2244d943307a6'})
 import subprocess
 snapshot=directory/'current-source.zip';subprocess.run(['git','-C',str(source),'archive','--format=zip','--output',str(snapshot),'HEAD'],check=True)
 with zipfile.ZipFile(snapshot)as z:
  for name in z.namelist():
   if not name.endswith('/'):extra['r123/'+name]=z.read(name)
 snapshot.unlink();payloads={}
 for name,data in extra.items():
  h=sha(data)
  for old in list(index['files']):
   r=index['files'][old]
   if name in r['paths']and old!=h:
    r['paths'].remove(name)
    if not r['paths']:del index['files'][old]
  if h in index['files']:index['files'][h]['paths']=sorted(set(index['files'][h]['paths']+[name]));index['files'][h]['tier']='core'
  else:index['files'][h]=dict(sha256=h,bytes=len(data),paths=[name],object=h,encoding={'codec':'raw'},tier='core',families=[],kind='source')
  payloads[h]=data
 import uuid
 old_core={n for n,p in index['packs'].items()if p['tier']=='core'};handles={};packs=Packs(directory,399_000_000,'CORE-'+uuid.uuid4().hex[:8]+'-')
 try:
  for obj in {r['object']for r in index['files'].values()if r['tier']=='core'}:
   if obj in payloads:data=payloads[obj]
   else:
    name=index['objects'][obj]['pack']
    if name not in handles:handles[name]=zipfile.ZipFile(directory/name)
    data=handles[name].read('objects/'+obj)
   assert sha(data)==obj;packs.add(data,'core','data')
 finally:
  for z in handles.values():z.close()
 packs.close()
 for name in old_core:(directory/name).unlink();del index['packs'][name]
 index['objects']={h:r for h,r in index['objects'].items()if r['pack']not in old_core};index['objects'].update(packs.objects);index['packs'].update(packs.packs)
 index['source_commit']=subprocess.check_output(['git','-C',str(source),'rev-parse','HEAD'],text=True).strip();index.pop('release_id',None);index['release_id']=sha(encoded(index));index_path.write_bytes(encoded(index))
 import shutil;shutil.copy2(Path(__file__),directory/'modular_soundmatch.py');print('CORE refreshed',sum(p['bytes']for p in packs.packs.values()),'bytes',flush=True)
 seal_core(index_path)

def seal_core(index_path):
 """Embed bootstrap instructions and asset mapping without a circular self-hash."""
 index=json.loads(index_path.read_bytes());directory=index_path.parent
 mapping=json.loads(encoded(index));mapping.pop('release_id',None);mapping['schema']='skell.modular-core-map.v1'
 for name,info in mapping['packs'].items():
  if info['tier']=='core':info.update(sha256=None,bytes=None)
 mapping['integrity']='Use external release-index.json / SHA256SUMS for final CORE checksum; original/object hashes are preserved here.'
 for name,info in index['packs'].items():
  if info['tier']!='core':continue
  with zipfile.ZipFile(directory/name,'a',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
   z.writestr('asset-manifest.json',encoded(mapping));z.writestr('modular_soundmatch.py',Path(__file__).read_bytes())
   z.writestr('README.md','CORE contains current recipes, code, database and evaluators as hash-addressed objects. Use accompanying release-index.json for final ZIP checksums. Extract modular_soundmatch.py; run plan INDEX _core, then restore INDEX DEST _core. For audio use the requested family; add --history for archived comparisons. Scientific Python and pinned Quick4/JUCE caches are reused. asset-manifest.json omits the self-referential CORE hash. See external RESTORE.md for replay/delta commands. Private data: do not publish.\n')
  data=(directory/name).read_bytes();info.update(bytes=len(data),sha256=sha(data))
  if len(data)>=100_000_000:raise ValueError('CORE exceeded 100 MB')
 index.pop('release_id',None);index['release_id']=sha(encoded(index));index_path.write_bytes(encoded(index))

def wanted(index,family,history=False):
 if index.get('schema')!='skell.modular-release.v1':raise ValueError('Use the external release-index.json')
 if family=='_core':return {h:r for h,r in index['files'].items()if r['tier']=='core'}
 if family not in index['families']:raise ValueError('Unknown family: '+family)
 f=index['families'][family];selected=set(f['current'])|(set(f['history'])if history else set())
 return {h:r for h,r in index['files'].items()if r['tier']=='core'or h in selected or(history and r['tier']=='history'and r['kind']!='audio'and(not r['families']or family in r['families']))}

def restore(index_path,dest,family,history=False):
 index=json.loads(index_path.read_bytes());records=wanted(index,family,history);dest.mkdir(parents=True,exist_ok=True);handles={};checked=set()
 try:
  for h,r in records.items():
   name=index['objects'][r['object']]['pack'];p=safe(index_path.parent,name)
   if name not in handles:
    if sha(p.read_bytes())!=index['packs'][name]['sha256']:raise ValueError('Pack checksum differs: '+name)
    handles[name]=zipfile.ZipFile(p)
   payload=handles[name].read('objects/'+r['object'])
   if sha(payload)!=r['object']:raise ValueError('Stored object checksum differs')
   data=audio_decode(payload,r['encoding'])
   if sha(data)!=h:raise ValueError('Original identity reconstruction differs')
   for name in r['paths']:
    target=safe(dest,name);target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():
     if sha(target.read_bytes())!=h:raise ValueError('Refuse overwrite: '+name)
    else:target.write_bytes(data)
   checked.add(h)
 finally:
  for z in handles.values():z.close()
 (dest/'modular-selection.json').write_bytes(encoded({'release_id':index['release_id'],'family':family,'history':history,'verified_files':sorted(checked)}))
 print('RESTORED',family,len(checked),'unique files from',len(handles),'packs',flush=True)

def delta(index_path,previous_path,output):
 index=json.loads(index_path.read_bytes());previous=json.loads(previous_path.read_bytes())
 old={p:h for h,r in previous.get('files',{}).items()for p in r.get('paths',[])}if previous.get('schema')=='skell.modular-release.v1'else {p:r['sha256']for p,r in previous['files'].items()}
 changed={h:dict(r,paths=[p for p in r['paths']if old.get(p)!=h])for h,r in index['files'].items()};changed={h:r for h,r in changed.items()if r['paths']}
 objects={r['object']for r in changed.values()}
 with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for obj in objects:
   with zipfile.ZipFile(index_path.parent/index['objects'][obj]['pack'])as pack:z.writestr('objects/'+obj,pack.read('objects/'+obj))
  z.writestr('delta.json',encoded({'schema':'skell.modular-delta.v1','base_schema':previous.get('schema'),'base':previous.get('release_id',sha(encoded(previous))),'release_id':index['release_id'],'files':changed,'prior_paths':{p:old.get(p)for r in changed.values()for p in r['paths']},'removals':sorted(set(old)-{p for r in index['files'].values()for p in r['paths']}),'removed_assets_policy':'report only; preserve original history'}))
 print('DELTA',len(changed),'changed identities',output.stat().st_size,'bytes',flush=True)

def apply_delta(archive,dest):
 with zipfile.ZipFile(archive)as z:
  d=json.loads(z.read('delta.json'));writes=[]
  marker=dest/'modular-selection.json'
  if d.get('base_schema')=='skell.modular-release.v1':
   if not marker.exists()or json.loads(marker.read_bytes())['release_id']not in (d['base'],d['release_id']):raise ValueError('Delta base release differs')
  for h,r in d['files'].items():
   blob=z.read('objects/'+r['object'])
   if sha(blob)!=r['object']:raise ValueError('Delta object differs')
   data=audio_decode(blob,r['encoding'])
   if sha(data)!=h:raise ValueError('Delta identity differs')
   for name in r['paths']:
    p=safe(dest,name);old=d['prior_paths'][name]
    if old is not None and not p.exists():raise ValueError('Missing base file: '+name)
    if p.exists()and sha(p.read_bytes())not in (old,h):raise ValueError('Dirty destination: '+name)
    writes.append((p,data))
  for p,data in writes:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
  if marker.exists():
   state=json.loads(marker.read_bytes());state['release_id']=d['release_id'];marker.write_bytes(encoded(state))
 print('APPLIED',len(writes),'paths; historical removals left untouched')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='action',required=True)
 b=s.add_parser('build');b.add_argument('backup',type=Path);b.add_argument('database',type=Path);b.add_argument('source',type=Path);b.add_argument('dest',type=Path);b.add_argument('--previous',type=Path)
 for mode in ('plan','restore'):
  b=s.add_parser(mode);b.add_argument('index',type=Path)
  if mode=='restore':b.add_argument('dest',type=Path)
  b.add_argument('family');b.add_argument('--history',action='store_true')
 b=s.add_parser('delta');b.add_argument('index',type=Path);b.add_argument('previous',type=Path);b.add_argument('output',type=Path)
 b=s.add_parser('apply');b.add_argument('archive',type=Path);b.add_argument('dest',type=Path)
 b=s.add_parser('finalize');b.add_argument('index',type=Path);b.add_argument('backup',type=Path);b.add_argument('source',type=Path)
 b=s.add_parser('refresh-core');b.add_argument('index',type=Path);b.add_argument('backup',type=Path);b.add_argument('source',type=Path)
 a=p.parse_args()
 if a.action=='build':build(a.backup,a.database,a.source,a.dest,a.previous)
 elif a.action=='restore':restore(a.index,a.dest,a.family,a.history)
 elif a.action=='delta':delta(a.index,a.previous,a.output)
 elif a.action=='apply':apply_delta(a.archive,a.dest)
 elif a.action=='finalize':finalize(a.index,a.backup,a.source)
 elif a.action=='refresh-core':refresh_core(a.index,a.backup,a.source)
 else:
  i=json.loads(a.index.read_bytes());rs=wanted(i,a.family,a.history);names=sorted({i['objects'][r['object']]['pack']for r in rs.values()});print(json.dumps([dict(name=n,**i['packs'][n])for n in names],indent=2))
