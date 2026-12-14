"""Train-only gate proposals. Never modifies approved presets or renders audio."""
import copy
import numpy as np
RATE=44100

def gate_proposals(dry, reference):
    if np.iscomplexobj(dry) or np.iscomplexobj(reference):raise ValueError('complex PCM')
    x,t=(np.asarray(v,dtype=np.float64) for v in (dry,reference))
    if x.shape!=t.shape or x.ndim!=2 or x.shape[1]!=2 or not RATE<=len(x)<=RATE*60 or not all(np.isfinite(v).all() for v in (x,t)) or min(np.mean(x*x),np.mean(t*t))<1e-14:raise ValueError('invalid paired training PCM')
    n=882;l=len(x)//n*n
    db=lambda v:10*np.log10(np.maximum(np.mean(v[:l].reshape(-1,n,2)**2,axis=(1,2)),1e-14))
    d,r=db(x),db(t);quiet=d[r<-60];active=d[r>-40]
    if len(quiet)<5 or len(active)<5:return []
    th=float(np.clip(min(np.percentile(quiet,85)+3,np.percentile(active,10)-8),-78,-40))
    return [dict(micGateOn=True,micGateThreshold=th,micGateDepth=.55,micGateHold=80.,micGateRelease=180.,micGateAttackMs=4.,micGateHysteresisDb=3.),dict(micGateOn=True,micGateThreshold=min(th+6,-34.),micGateDepth=1.,micGateHold=45.,micGateRelease=125.,micGateAttackMs=4.,micGateHysteresisDb=3.)]

def staged_root_gain(doc,delta):
    if type(delta) not in (int,float) or not np.isfinite(delta):raise ValueError('invalid gain')
    import json
    d=copy.deepcopy(doc);s=d['chain'][0];st=json.loads(s['nativeMatchState']);r=st['recipe']['root'];old=float(r['output_db'])
    if st['schema']!='skell.native-vocal-cascade.v1' or s['type']!=59 or not s['enabled'] or not -48<=old<=18:raise ValueError('invalid root')
    r['output_db']=float(np.clip(old+delta,-48,18));s['nativeMatchState']=json.dumps(st,separators=(',',':'),allow_nan=False);return d
