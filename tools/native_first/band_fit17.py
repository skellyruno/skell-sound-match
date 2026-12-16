"""Train-only multiband dynamics proposals for the existing HistoricalBandFinish.
The native processor, not this analysis, renders and scores each candidate.
"""
import numpy as np
from scipy import signal, optimize
RATE=44100

def _split(x):
    prev=np.zeros_like(x);bands=[]
    for hz in (300,1600,5000):
        b,a=signal.butter(2,hz,fs=RATE);low=signal.lfilter(b,a,x,axis=0);bands.append(low-prev);prev=low
    return bands+[x-prev]

def _env(x,ms):
    a=-np.expm1(-1000/(RATE*ms));p=np.mean(x*x,axis=1)
    return 10*np.log10(np.maximum(signal.lfilter([a],[1,a-1],p),1e-12))

def propose_band(candidate,reference,output_db,ms=10.):
    if np.iscomplexobj(candidate) or np.iscomplexobj(reference):raise ValueError('complex PCM')
    y,t=(np.asarray(v,dtype=np.float64) for v in (candidate,reference))
    if y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or not RATE<=len(y)<=RATE*60 or not all(np.isfinite(v).all() for v in (y,t)) or min(np.mean(y*y),np.mean(t*t))<1e-14 or not np.isfinite(output_db) or not -24<=output_db<=24 or not 1<=ms<=400:raise ValueError('invalid aligned training input')
    y=y*10**(-output_db/20);t=t*np.sqrt(np.mean(y*y)/np.mean(t*t));whole=_env(y,ms)[::441];idx=np.arange(len(whole));rows=[]
    for x,z in zip(_split(y),_split(t)):
        e,q,s=(_env(x,m)[::441] for m in (ms,4,150));r=_env(z,ms)[::441]
        f=np.column_stack([np.ones(len(e)),np.clip((whole+30)/20,-3,2),np.clip((whole+30)/20,-3,2),np.clip((e-whole)/20,-3,2),np.clip((q-e)/12,-3,3),np.clip((e-s)/12,-3,3)])
        good=(idx>=12)&(np.maximum(e,r)>max(-95,np.percentile(r,90)-55));d=np.clip(r-e,-8,8)
        if good.sum()<30:rows.append([0.]*6);continue
        f,d=f[good],d[good];w=np.ones(len(d));ridge=np.diag([1.8,3.,3.,3.,3.,3.]);coef=np.zeros(6)
        for _ in range(3):
            coef=optimize.lsq_linear(np.vstack((f*w[:,None],ridge)),np.r_[d*w,np.zeros(6)],bounds=(-5,5)).x
            w=np.sqrt(np.minimum(1,2./np.maximum(abs(f@coef-d),1e-9)))
        rows.append(coef.tolist())
    return rows
