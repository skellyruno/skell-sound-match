"""Different-performance transient proposal using shared crest evidence only."""
import numpy as np
from scipy.optimize import minimize_scalar
from temporal_fit import envelope_node
RATE=44100


def common_transient(a,b,target,output_db,strength=1.):
    if any(np.iscomplexobj(v) for v in (a,b,target)):raise ValueError('complex PCM')
    x,y,t=(np.asarray(v,dtype=np.float64) for v in (a,b,target))
    if any(v.ndim!=2 or v.shape[1]!=2 or not RATE<=len(v)<=RATE*30 or not np.isfinite(v).all() or np.mean(v*v)<1e-14 for v in (x,y,t)) or not np.isfinite(output_db) or not -24<=output_db<=24 or not np.isfinite(strength) or not 0<=strength<=1:raise ValueError('invalid training audio')
    x,y=(v*10**(-output_db/20) for v in (x,y));crest=lambda v:20*np.log10(max(np.max(abs(v)),1e-12)/np.sqrt(np.mean(v*v)))
    c=crest(t);diff=[crest(v)-c for v in (x,y)]
    if min(abs(np.asarray(diff)))<.6 or diff[0]*diff[1]<=0:return None
    peak=[np.max(abs(v),axis=1) for v in (x,y)];power=[np.mean(v*v,axis=1) for v in (x,y)];active=np.concatenate([p[p>max(np.max(p)*.003,1e-8)] for p in peak]);th=float(np.clip(np.percentile(active,90),1e-7,8.));z=[np.clip(p/th,1.,8.) for p in peak]
    def residual(s):
        g=[v**s for v in z];err=[abs(20*np.log10(max(np.max(p*q),1e-12)/np.sqrt(np.mean(e*q*q)))-c) for p,q,e in zip(peak,g,power)]
        return err
    def loss(s):return max(residual(s))+.08*abs(s)
    r=minimize_scalar(loss,bounds=(-.7,0.) if diff[0]>0 else (0.,.5),method='bounded',options={'maxiter':18,'xatol':.005});s=float(r.x)*strength
    if abs(s)<.03 or any(u>=abs(v)-.05 for u,v in zip(residual(s),diff)):return None
    n=envelope_node([0.]*6,5.,0.);n.update(threshold=th,slope=s);return n
