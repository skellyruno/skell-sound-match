"""Replay four retained original-stage/full-chain selections from a modular restore.

Reads frozen recipes and original sources; references are used only after rendering.
Requires the existing scientific Python environment and restored native libraries.
"""
from pathlib import Path
import argparse, ctypes as C, json, sys, zipfile

def replay(root, index, output):
 ROOT=Path(root).resolve();d=json.loads(Path(index).read_bytes())
 sys.path.insert(0,str(ROOT/'r123'))
 from tools import modular_soundmatch as m
 # Verify all CORE identities before loading native code or fitted state.
 for h,r in m.wanted(d,'_core').items():
  paths=[m.safe(ROOT,p)for p in r['paths']]
  existing=next((p for p in paths if p.is_file()),None)
  if existing is None or m.sha(existing.read_bytes())!=h:raise ValueError('CORE asset missing or modified: '+r['paths'][0])
 import numpy as np,soundfile as sf
 from skell_sound_match.wav_only.native_flangus import NativeFlangusRenderer
 from skell_sound_match.wav_only.native_paired_transfer import NativePairedTransfer
 from skell_sound_match.wav_only.native_limiter import NativeLimiter
 from skell_sound_match.wav_only.dry_chain import DryChain
 from skell_sound_match.wav_only.paired_error import measure
 from skell_sound_match.wav_only.dry_style98 import peak
 P=ROOT/'r123/private_workspace/recovery';R=P/'R130';load=lambda p:json.loads(p.read_bytes());db=load(ROOT/'vocal-errors.json')
 paths={h:[m.safe(ROOT,p) for p in r['paths']]for h,r in d['files'].items()}
 def read(h):
  p=next(p for p in paths[h]if p.exists());assert m.sha(p.read_bytes())==h
  a,s=sf.read(p,dtype='float32',always_2d=True);assert s==44100;return a
 flang=NativeFlangusRenderer(P/'flangus.dll');native=NativePairedTransfer(P/'R127/matrix-v2.dll',P/'R124-native/compressor_v2.dll');compress=DryChain(P/'R124-native/compressor_v2.dll',P/'flangus.dll');lim=NativeLimiter(P/'R131/limiter.dll')
 out=output;out.mkdir(parents=True,exist_ok=True);results=[]
 def check(sid,y,stress,record,b,stop):
  stage=db['stages'][sid];expected=read(stage['current_best']['sha256']);dest=out/(sid+'.flac');sf.write(dest,y[b:stop]*record['trim'],44100,subtype='PCM_24');actual,_=sf.read(dest,dtype='float32',always_2d=True)
  exact=np.array_equal(actual,expected);delta=float(np.max(abs(actual-expected)));assert exact,(sid,delta)
  target=read(stage['reference']);metrics=measure(y[b:stop],target[b:stop]);md=max(abs(metrics[k]-v)for k,v in record['diagnostic'].items());assert md<1e-3,(sid,md)
  peaks=[peak(y*record['trim']),peak(stress*record['trim'])];assert max(peaks)<-1;assert max(abs(a-b)for a,b in zip(peaks,record['peaks']))<1e-3
  results.append(dict(stage=sid,decoded_pcm24_exact=exact,pcm_max_abs=delta,metric_max_delta=md,peaks=peaks));print(sid,'PCM24 EXACT',metrics['score'],flush=True)
 for i in (1,25):
  sid=f'original-{i:02}';x=read(db['stages'][sid]['source']);record=load(R/f'stage-{i:02}-clock-result.json');a,b,begin,stop=load(R/f'stage-{i:02}-result.json')['split'];w=np.array(record['selected']['weights'])
  def render(v):return np.asarray(np.column_stack((v,flang.render_at_clock(v,record['raw'],record['selected']['preroll_frames'])))@w,dtype='f')
  check(sid,render(x),render(x*10**.3),record,begin,stop)
 for key,sid in [('Myers','full-myers-main'),('Nobody','nobody-full')]:
  record=load(P/'R131'/(key+'-order-result.json'));x=read(db['stages'][sid]['source']);controls=load(P/'R131'/(('0'if key=='Myers'else'Nobody')+'-peak-result.json'))['selected'];mode=record['chosen']['mode'];cal=record['chosen']['gain']
  if key=='Myers':
   dyn=load(R/'stage-00-dynamics-result.json');h=np.load(R/'stage-00-model.npz')['impulse'];clock=load(R/'stage-01-clock-result.json');weights=np.array(clock['selected']['weights']);tail=load(R/'stage-02-result.json');th=np.load(R/'stage-02-model.npz')['impulse'];g=load(R/'myers-main-chain-result-v2.json')['gain']
   if tail['selected']=='causal-stereo-echo':th=th.copy();th[0]+=np.eye(2)
   def foundation(v):return compress.render(native.render(v,h,lead=64),dyn['recipe'])*dyn['selected']['gain']
   def wet(v,side):
    v=np.column_stack((v,flang.render_at_clock(v,clock['raw'],clock['selected']['preroll_frames'])))@weights
    return native.render(v,th,lead=64 if tail['selected'].startswith('stereo-response')else 0)*g
  else:
   plan=load(R/'nobody-phase-result.json');h=np.load(R/'Nobody-phase-model.npz')['impulse']
   with zipfile.ZipFile(R/'Nobody-R24/Nobody_R24_Serial_FX_Trial.skellpreset')as z:tail=json.loads(z.read('preset.json'))
   lib=C.CDLL(str(R/'nobody.dll'));F=np.ctypeslib.ndpointer(dtype=np.float32,flags='C_CONTIGUOUS');I=C.c_size_t;V=C.c_float
   effect=lib.render_effect;effect.argtypes=[C.c_int,F,F,F,I,C.c_double,F,V,V,V,V,V,I];effect.restype=C.c_int
   delay=lib.render_delay;delay.argtypes=[F,F,F,I,C.c_double,F,V,V,V,V,I];delay.restype=C.c_int
   def foundation(v):return compress.render(native.render(v,h,lead=64),plan['recipe'])*plan['compressor']['gain']
   def wet(v,side):
    for s in tail['chain'][3:]:
     if not s.get('enabled',True):continue
     dest=np.empty_like(v);params=np.asarray(s['params'],dtype='f');duck=[s.get('duckDepth',0.)if s.get('duckOn',False)else 0.,s.get('duckThreshold',-32.),s.get('duckRelease',320.),s.get('duckAttack',12.)]
     code=delay(v,side,dest,len(v),44100.,params,*duck,256)if s['type']==38 else effect(s['type'],v,side,dest,len(v),44100.,params,s['wet'],*duck,256)
     assert code==0;v=dest
    return v
  def render(v):
   y=foundation(v)
   if mode=='before-wet':y=lim.render(y,controls['controls'])*controls['gain']
   y=wet(y,v)
   if mode=='final-output':y=lim.render(y,controls['controls'])*controls['gain']
   return y*cal
  check(sid,render(x),render(x*10**.3),record,*record['split'][2:])

 (out/'retained-stage-verification.json').write_bytes(m.encoded({'release_id':d['release_id'],'results':results}))
 return results

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('root',type=Path);parser.add_argument('index',type=Path);parser.add_argument('output',type=Path)
 args=parser.parse_args();replay(args.root,args.index,args.output)
