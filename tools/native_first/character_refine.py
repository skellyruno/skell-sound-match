"""Bounded, training-only transient character and room-coordinate proposals.
No proxy audio is rendered or scored. Native processor remains authoritative.
"""
import copy
import numpy as np
from scipy.optimize import minimize_scalar
from temporal_fit import envelope_node
RATE=44100

def transient_proposals(candidate,reference,output_db):
    """Fit linked peak-dependent gain to the reference crest, then native-test it.
    The proxy only measures moments of the instantaneous transfer, not audio.
    """
    if np.iscomplexobj(candidate) or np.iscomplexobj(reference):raise ValueError('complex input')
    y,t=(np.asarray(v,dtype=np.float64) for v in (candidate,reference))
    if y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or not RATE<=len(y)<=30*RATE or any(not np.isfinite(v).all() or np.mean(v*v)<1e-14 for v in (y,t)) or not np.isfinite(output_db) or not -24<=output_db<=24:raise ValueError('invalid training audio')
    y=y*10**(-output_db/20);p=np.max(np.abs(y),axis=1);energy=np.mean(y*y,axis=1)
    def crest(v):return 20*np.log10(max(float(np.max(abs(v))),1e-12)/np.sqrt(max(float(np.mean(v*v)),1e-14)))
    tc=crest(t);bc=crest(y)
    if abs(tc-bc)<.6:return []
    active=p[p>max(np.max(p)*.003,1e-8)]
    if len(active)<RATE//10:return []
    out=[]
    for q in (85.,95.):
        threshold=float(np.clip(np.percentile(active,q),1e-7,8.));a=np.clip(p/threshold,1.,8.)
        def error(s):
            g=a**s;cr=20*np.log10(max(float(np.max(p*g)),1e-12)/np.sqrt(max(float(np.mean(energy*g*g)),1e-14)))
            return abs(cr-tc)+.12*abs(s)
        bounds=(-.7,0.) if tc<bc else (0.,.5)
        result=minimize_scalar(error,bounds=bounds,method='bounded',options={'maxiter':18,'xatol':.005});s=float(result.x)
        if abs(s)<.03 or result.fun>=abs(tc-bc)-.15:continue
        n=envelope_node([0.]*6,5.,0.);n.update(threshold=threshold,slope=s)
        out.append((f'transient-{int(q)}',n))
    return out

def room_variants(doc):
    """Only modify an already selected active native room/pitch lineage."""
    slots=doc['chain'];ids=[i for i,s in enumerate(slots) if s['enabled'] and s['type']==18]
    if not ids:return
    i=ids[0];s=slots[i];p=s['params']
    if len(p)<4 or not all(np.isfinite(v) and 0<=v<=1 for v in p[:4]) or not 0<s['wet']<=1:return
    for label,j,delta in [('room-decay-short',3,-.12),('room-decay-long',3,.15),('room-wet-down',None,-.15),('room-wet-up',None,.15),('room-size-down',0,-.15),('room-size-up',0,.15)]:
        d=copy.deepcopy(doc);v=d['chain'][i]
        if j is None:v['wet']=float(np.clip(v['wet']+delta,0,1))
        else:v['params'][j]=float(np.clip(v['params'][j]+delta,0,1))
        if v!=s:yield label,d
