"""Isolated, paired gate-stage measurement. No wet-stem or Main substitution."""
import numpy as np
RATE=44100
FRAME=882

def _frames(source,target):
    x,y=map(np.asarray,(source,target))
    if (x.shape!=y.shape or x.ndim!=2 or x.shape[1]!=2 or len(x)<FRAME*10
        or any(np.iscomplexobj(v) or not np.isfinite(v).all() or np.mean(v.astype(float)**2)<1e-14 for v in (x,y))):raise ValueError('invalid aligned gate stage')
    n=len(x)//FRAME*FRAME
    return x[:n].reshape(-1,FRAME,2),y[:n].reshape(-1,FRAME,2)

def open_gain(source,target):
    a,b=_frames(source,target);e=np.mean(a*a,axis=(1,2));f=np.mean(b*b,axis=(1,2));active=e>max(e.max()*.01,1e-8)
    if active.sum()<10:raise ValueError('insufficient open gate evidence')
    # Require scalar-gain-like active frames and a closely aligned full pair.
    u=a[active].astype(float);v=b[active].astype(float)
    den=np.sqrt(np.sum(u*u,axis=(1,2))*np.sum(v*v,axis=(1,2)))
    corr=np.sum(u*v,axis=(1,2))/np.maximum(den,1e-20)
    gain=float(10*np.log10(np.median(f[active]/e[active])))
    coh=float(np.corrcoef(source[:,0],target[:,0])[0,1])
    if not np.isfinite(coh) or coh<.98 or np.median(corr)<.995 or not np.isfinite(gain) or abs(gain)>12:raise ValueError('pair is not supported as an isolated gain/gate stage')
    return gain,coh

def stage_error(candidate,reference):
    y,t=_frames(candidate,reference);a=np.mean(y*y,axis=(1,2));b=np.mean(t*t,axis=(1,2));floor=max(float(b.max())*1e-9,1e-12)
    q=10*np.log10(np.maximum(a,floor)/np.maximum(b,floor))
    return float(np.mean(abs(q))),float(np.sqrt(np.mean((y-t)**2)/np.mean(t*t)))

def training_rank(candidate,reference):
    """Absolute-level stage objective; never replaces canonical Main metric."""
    a=stage_error(candidate,reference);cut=len(reference)//2
    first=stage_error(candidate[:cut],reference[:cut]);last=stage_error(candidate[cut:],reference[cut:])
    return .6*a[0]+.4*max(first[0],last[0])+a[1],a,first,last
