"""Private content-addressed development kit. Never commit its generated output."""
import argparse, hashlib, json, os, shutil, subprocess, zipfile
from pathlib import Path, PurePosixPath

def digest(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()

def dump(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=True),encoding='utf8')

def selected(root,p):
 rel=p.relative_to(root);parts=rel.parts
 if any(x in ('.git','.aws','.codex','.agents','__pycache__','.pytest_cache')for x in parts):return False
 if p.suffix.lower()in ('.pdb','.obj','.ilk','.ipch','.log')or p.name=='.env':return False
 if 'master_kit' in parts or 'master_restore' in parts:return False
 if parts[0]in ('Skell-Preset-R133-Native-Matching-Test',):return False
 if parts[0]=='preset-integration' and 'r133-build'in parts:
  return p.suffix.lower()in ('.exe','.dll','.vst3')or p.name=='moduleinfo.json'
 if len(parts)==1:return p.suffix.lower()in ('.wav','.flac','.zip','.json','.dll')and not p.name.startswith('SKELLY_SOUND_MATCH_MASTER')
 return parts[0]in ('r123','private_workspace','runtime','runtime_deps','wheels','integration-deps','core-integration','preset-integration','repo')

def database(root,inventory):
 repo=root/'r123';catalog=json.loads((repo/'private_workspace/master_catalog/catalog.json').read_bytes())
 bypath={str(root/k).replace('\\','/'):v for k,v in inventory.items()}
 unavailable=lambda:{'value':None,'status':'unavailable_or_not_curated; consult evidence, never infer zero'}
 metrics=['paired_composite','tone','envelope','dynamics','stereo_width','waveform_relative_rms','waveform_cosine','crest_factor','wet_effect','nominal_true_peak','stress_plus6_true_peak']
 stages={}
 for sid,s in catalog['stages'].items():
  row=dict(s,stage_id=sid,owner_approved=catalog['presets'][s['preset_id']].get('approved',[]),current_best=None,previous_best=None,
    listening_status=catalog['presets'][s['preset_id']].get('status'),metrics={k:unavailable()for k in metrics},
    native_status='Consult linked research; not inferred from preset name',error_reduction_percent=None,
    remaining_problems=catalog['presets'][s['preset_id']].get('missing',[]))
  stages[sid]=row
 recovery=repo/'private_workspace/recovery';selection=json.loads((recovery/'R132/final-selection.json').read_bytes())
 evidence=[];observations=[]
 for style,item in selection.items():
  report=Path(item['report']);r=json.loads(report.read_bytes());plan=recovery/'R132'/(style+'-frozen-plan.json')
  for c in r['candidates']:
   track=c['track']['sha256'];matches=[s for s in stages.values()if track in s.get('candidates',[])and s['stage_id'].startswith('r132-style-')]
   for row in matches:
    row.update(current_best=dict(sha256=track,authority='R132 frozen development selection; not listening approval'),
      recipe_path=plan.relative_to(root).as_posix(),recipe_sha256=digest(plan),algorithm='NativeSpatialStyle frozen R132 / native SkellCore R133',
      native_status='R133 port verified on Onoma and DAMN DAMN; host scan/listening pending',
      measurement_conditions=dict(report_path=report.relative_to(root).as_posix(),report_sha256=digest(report),source=c['source'],start_frame=c['start_frame'],protocol=r.get('protocol')),
      raw_metrics=c['challenger'],previous_raw_metrics=c['baseline'],
      peaks_dbtp=c['peaks_dbtp'],eligible=c['eligible'],reproducible_recipe=json.loads(plan.read_bytes()))
    for key,rawkey in [('tone','tone'),('envelope','level'),('stereo_width','width_db')]:
     row['metrics'][key]={'value':c['challenger'][rawkey],'metric_family':'R132 unpaired descriptor; not paired composite','status':'recorded; later reused diagnostics'}
    for key,i in [('nominal_true_peak',0),('stress_plus6_true_peak',1)]:row['metrics'][key]={'value':c['peaks_dbtp'][i],'unit':'dBTP estimated 4x','status':'recorded'}
    row['component_error_reduction_percent']={k:100*(c['baseline'][k]-v)/c['baseline'][k]if c['baseline'][k]>0 else None for k,v in c['challenger'].items()if k in ('tone','level','side','global_side','width_db')}
 # Preserve every research report, including rejection evidence, with path/hash.
 for p in sorted((repo/'private_workspace').rglob('*.json')):
  if 'master_kit'in p.parts or p.stat().st_size>20*1024*1024:continue
  evidence.append(dict(path=p.relative_to(root).as_posix(),sha256=digest(p),scope='Original report; metric definitions/selection/approval must be read before comparison'))
  try:data=json.loads(p.read_bytes())
  except (ValueError,UnicodeError):continue
  def walk(v,pointer=''):
   if isinstance(v,dict):
    found={k:x for k,x in v.items()if isinstance(x,(int,float))and not isinstance(x,bool)and any(t in k.lower()for t in ('error','score','mae','cosine','crest','relative_rms','peak_dbtp'))}
    if found:observations.append(dict(report=p.relative_to(root).as_posix(),json_pointer=pointer,values=found,authority='Evidence only; not automatically current-best or commensurate across reports'))
    for k,x in v.items():walk(x,pointer+'/'+str(k).replace('~','~0').replace('/','~1'))
   elif isinstance(v,list):
    for i,x in enumerate(v):walk(x,pointer+'/'+str(i))
  walk(data)
 assets={}
 try:import soundfile as sf
 except ImportError:sf=None
 for sha,a in catalog['artifacts'].items():
  locations=[];info=None
  for loc in a.get('locations',[]):
   if 'path'not in loc:continue
   p=Path(loc['path'])
   if p.exists()and p.is_relative_to(root):
    rel=p.relative_to(root).as_posix();locations.append(rel)
    if sf and p.suffix.lower()in ('.wav','.flac','.aiff'):
     try:
      f=sf.info(p);info=dict(sample_rate=f.samplerate,frames=f.frames,channels=f.channels,seconds=f.duration)
     except Exception:pass
  assets[sha]=dict(a,portable_locations=locations,audio=info,available=bool(locations))
 return dict(schema='skell.master-errors.v1',presets=catalog['presets'],stages=stages,assets=assets,
   missing_assets=catalog['missing_assets'],research_evidence=evidence,metric_observations=observations,
   rules='Null is unavailable, never zero. Preserve owner approval independently. No cross-metric ranking. Uncurated stages have no asserted best. Read original reports for exact metrics and alignment.',
   source_catalog_sha256=digest(repo/'private_workspace/master_catalog/catalog.json'))

def build(root,out):
 root=root.resolve();out.mkdir(parents=True,exist_ok=False)
 files=sorted(p for p in root.rglob('*')if p.is_file()and selected(root,p))
 inventory={};objects={}
 for i,p in enumerate(files):
  h=digest(p);inventory[p.relative_to(root).as_posix()]=dict(sha256=h,bytes=p.stat().st_size);objects.setdefault(h,p)
  if i%500==0:print('hashed',i,'/',len(files),flush=True)
 db=database(root,inventory);dump(out/'vocal-errors.json',db)
 dump(out/'inventory.json',dict(schema='skell.private-kit.v1',original_root=str(root),files=inventory))
 dump(out/'missing-assets.json',db['missing_assets'])
 rows=['| Preset | Family | Owner status | Stages | Unresolved |','|---|---|---|---:|---|']
 for name,p in db['presets'].items():rows.append('|'+ '|'.join([name,p['family'],str(p['status']),str(sum(s['preset_id']==name for s in db['stages'].values())),str(p.get('missing',[]))])+'|')
 (out/'VOCAL_STATUS.md').write_text('\n'.join(rows),encoding='utf8')
 shutil.copy2(Path(__file__),out/'master_development_kit.py')
 (out/'RESTORE.md').write_text('''# Private master kit
Requires Python 3.11+ to restore; bundled Windows Python and dependencies are restored under runtime/python and runtime_deps.

    python master_development_kit.py restore SKELLY_SOUND_MATCH_MASTER_DEVELOPMENT_KIT_2026-12-02.zip C:/SkellRestored
    python master_development_kit.py verify C:/SkellRestored

All original bytes are restored under original workspace-relative paths. Absolute paths INSIDE historical JSON/scripts are preserved as evidence, not silently rewritten. Use portable inventory/catalog mappings and the replay command, which resolves current paths explicitly. Do not execute historical absolute-path scripts unchanged.

    C:/SkellRestored/runtime/python/python.exe C:/SkellRestored/r123/tools/master_development_kit.py replay C:/SkellRestored Adynify Onoma C:/SkellRestored/replayed.flac

Set PYTHONPATH=C:/SkellRestored/runtime_deps;C:/SkellRestored/r123 before replay/tests. The replay command verifies the frozen plan, library hashes, source hash, exact decoded PCM24 output and true peak. R132 contains thirty selected source/style combinations. Native compilation uses pinned sources under integration-deps/core-integration plus cached JUCE and source-only CMake targets; absolute paths in recorded build scripts require local overrides. See r123/docs/R133_NATIVE_PRESET_INTEGRATION_AND_REFINEMENT.md and the original recipe/report protocols.

Challengers must use skell_sound_match.challenger_gate and identical sources/reference regions/metric definitions. Never automatically promote historical R134-R140 FIR experiments over R132/R133. Owner approval is separate. Rejections remain in recovery/R133/*refinement.json. The full lossless listening lab is r123/private_workspace/recovery/SKELL_R132_COMPLETE_CATALOG_AND_SIX_STYLES.html.

Missing recordings and uncurated scores remain explicit. Uncurated stage-best fields are null, not claims of completeness. No private archive is suitable for public Git. Remote upload/clean-restoration results are separate receipts, not implied by this README.
''',encoding='utf8')
 archive=out/'SKELLY_SOUND_MATCH_MASTER_DEVELOPMENT_KIT_2026-12-02.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED,allowZip64=True)as z:
  for i,(h,p)in enumerate(objects.items()):
   z.write(p,'objects/'+h)
   if i%500==0:print('archived',i,'/',len(objects),flush=True)
  for name in ['inventory.json','vocal-errors.json','missing-assets.json','VOCAL_STATUS.md','RESTORE.md','master_development_kit.py']:z.write(out/name,name)
 dump(out/'delivery.json',dict(archive=str(archive),sha256=digest(archive),bytes=archive.stat().st_size,files=len(inventory),objects=len(objects)))
 print('COMPLETE',archive,flush=True)

def restore(archive,dest):
 dest=dest.resolve();dest.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(archive)as z:
  inv=json.loads(z.read('inventory.json'))
  for name,row in inv['files'].items():
   rel=PurePosixPath(name)
   if rel.is_absolute()or '..'in rel.parts or ':'in name or '\\'in name:raise ValueError('Unsafe path')
   target=dest.joinpath(*rel.parts);target.parent.mkdir(parents=True,exist_ok=True)
   if not target.resolve().is_relative_to(dest):raise ValueError('Unsafe resolved path')
   with z.open('objects/'+row['sha256'])as f,target.open('xb')as g:shutil.copyfileobj(f,g)
   if digest(target)!=row['sha256']:raise ValueError('Checksum differs: '+name)
  for name in ['inventory.json','vocal-errors.json','missing-assets.json','VOCAL_STATUS.md','RESTORE.md']: (dest/name).write_bytes(z.read(name))
 print('RESTORED',len(inv['files']),flush=True)

def verify(root):
 inv=json.loads((root/'inventory.json').read_bytes());bad=[]
 for name,row in inv['files'].items():
  p=root/name
  if not p.is_file()or digest(p)!=row['sha256']:bad.append(name)
 if bad:raise ValueError('Missing/changed files: '+str(bad[:20]))
 print('VERIFIED',len(inv['files']))

def replay(root,style,source,output):
 import sys
 sys.path.insert(0,str(root/'r123'));sys.path.insert(0,str(root/'runtime_deps'))
 import numpy as np,soundfile as sf
 from tools.replay_vocal_style import replay as render
 d=root/'r123/private_workspace/recovery';plan=d/'R132'/(style+'-frozen-plan.json')
 selection=json.loads((d/'R132/final-selection.json').read_bytes());reportname=Path(selection[style]['report']).name
 report=json.loads((d/'R132'/reportname).read_bytes());row=next(c for c in report['candidates']if c['source']==source)
 cat=json.loads((root/'vocal-errors.json').read_bytes());stage=next(s for s in cat['stages'].values()if s.get('current_best',{} )and s['current_best']['sha256']==row['track']['sha256'])
 asset=cat['assets'][stage['source']];dry=root/asset['portable_locations'][0]
 if digest(dry)!=stage['source']:raise ValueError('Dry recording checksum differs')
 libs=dict(tone=d/'R124-native/compressor_v2.dll',flangus=d/'flangus.dll',delay=d/'R130/nobody.dll',room=d/'R127/space.dll')
 receipt=render(plan,dry,output,libs,block=127)
 target=root/next(k for k,v in json.loads((root/'inventory.json').read_bytes())['files'].items()if v['sha256']==row['track']['sha256'])
 a,sr=sf.read(output,always_2d=True,dtype='float32');b,tr=sf.read(target,always_2d=True,dtype='float32')
 if sr!=tr or not np.array_equal(a,b):raise ValueError('Frozen PCM24 baseline mismatch')
 from skell_sound_match.wav_only import cross_take_features98 as ft,spatial_style as sp
 from skell_sound_match.wav_only.native_spatial_style import NativeSpatialStyle
 from skell_sound_match.wav_only.input_calibration import fit_gain,apply_gain
 from skell_sound_match.wav_only.dry_style98 import peak
 if style=='Take2':
  # The listening excerpt is 80--92 s; frozen measurements used 80--100 s.
  # Preserve the listening asset and use the original scoring window explicitly.
  ref=d/'R126/Take_2_vocals.wav'
  refhash=json.loads((root/'inventory.json').read_bytes())['files'][ref.relative_to(root).as_posix()]['sha256']
  if digest(ref)!=refhash:raise ValueError('Scoring reference checksum differs')
  t,rate=sf.read(ref,always_2d=True,dtype='float32');t=t[80*rate:100*rate]
 else:
  ref=root/cat['assets'][stage['reference']]['portable_locations'][0]
  if digest(ref)!=stage['reference']:raise ValueError('Reference checksum differs')
  t,rate=sf.read(ref,always_2d=True,dtype='float32');t=t[len(t)*3//4:]
 x=a[row['start_frame']:];des=lambda v:ft.descriptors(ft.power(ft.spec(v)))
 dx,dt=des(x),des(t);measured={k:float(np.mean(abs(dx[k]-dt[k])))for k in ('tone','level','side','global_side')}
 measured['median_db']=float(dx['median']-dt['median']);measured.update(sp.distance(sp.describe(x),sp.describe(t)))
 deltas={k:abs(measured[k]-v)for k,v in row['challenger'].items()}
 if max(deltas.values())>1e-3:raise ValueError('Recorded metric differs: '+str(deltas))
 source_audio,_=sf.read(dry,always_2d=True,dtype='float32')
 if source_audio.shape[1]==1:source_audio=np.repeat(source_audio,2,axis=1)
 cal=fit_gain(source_audio[:min(3*sr,len(source_audio)//2)])
 engine=NativeSpatialStyle(*(libs[k]for k in ('tone','flangus','delay','room')))
 stress=engine.render(apply_gain(source_audio,cal)*10**.3,json.loads(plan.read_bytes())['recipe'],block=127)
 stress_peak=peak(stress)
 if stress_peak>-1 or abs(stress_peak-row['peaks_dbtp'][1])>1e-3:raise ValueError('Stress baseline differs')
 result=dict(receipt,decoded_pcm24_exact=True,metrics=measured,metric_max_delta=max(deltas.values()),metric_tolerance=1e-3,stress_peak_dbtp=stress_peak)
 dump(output.with_suffix('.verification.json'),result);print(json.dumps(result))

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['build','restore','verify','replay']);p.add_argument('paths',nargs='+');a=p.parse_args()
 if a.action=='build':build(*map(Path,a.paths))
 elif a.action=='restore':restore(*map(Path,a.paths))
 elif a.action=='verify':verify(Path(a.paths[0]))
 else:replay(Path(a.paths[0]),a.paths[1],a.paths[2],Path(a.paths[3]))
