"""Training-only native sound-refinement proposals, not an audio renderer."""
import json
import numpy as np
from scipy import signal, optimize
from native_package_io import decode, encode
from sound_shape_candidates import package

def curve(y,t,global_db,ms,strength):
    y,t=(np.asarray(x,dtype=np.float64) for x in (y,t))
    if y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or len(y)<44100 or not all(np.isfinite(x).all() for x in (y,t)) or not np.isfinite(global_db) or not 1<=ms<=400 or not 0<strength<=1:raise ValueError('invalid training pair')
    p=np.mean(y*y,axis=1); q=np.mean(t*t,axis=1)
    if min(p.mean(),q.mean())<1e-14:raise ValueError('inactive audio')
    a=-np.expm1(-1000/(44100*ms)); det=10*np.log10(np.maximum(signal.lfilter([a],[1,a-1],p*10**(-global_db/10)),1e-12))
    # Compare chronological mid envelopes at a common reference-relative floor.
    win=1102;hop=441; m=y.mean(1);n=t.mean(1)
    rms=lambda z:10*np.log10(np.maximum(np.mean(np.lib.stride_tricks.sliding_window_view(z*z,win)[::hop],axis=1),1e-14))
    x,z=rms(m),rms(n);gain=10*np.log10(q.mean()/p.mean());floor=10*np.log10(q.mean())-80
    vals=np.clip(np.maximum(z,floor)-np.maximum(x+gain,floor),-12,12);lev=det[win//2:win//2+len(vals)*hop:hop]
    knots=np.clip(np.array([-110,-80,-60,-45,-34,-24,-12,0])-global_db,-120,12)
    if np.any(np.diff(knots)<=0):raise ValueError('bad detector domain')
    design=np.column_stack([np.interp(lev,knots,np.eye(8)[i]) for i in range(8)])
    # Do not fit the first 50 ms or frames with both signals below floor.
    keep=(np.arange(len(vals))>=5)&((z>floor+3)|(x+gain>floor+3));design=design[keep];vals=vals[keep]
    if len(vals)<40:raise ValueError('insufficient envelope coverage')
    smooth=np.diff(np.eye(8),n=2,axis=0);w=np.ones(len(vals))
    for _ in range(3):
      coef=optimize.lsq_linear(np.vstack([design*w[:,None],np.eye(8)*2,smooth*3]),np.r_[vals*w,np.zeros(14)],bounds=(-10,10)).x;w=np.sqrt(np.minimum(1,2/np.maximum(abs(design@coef-vals),1e-8)))
    return knots.tolist(),(coef*strength).tolist()

def with_curve(raw,knots,vals,ms):
    d=decode(package(raw,np.array([[1,1,1,-1]]),[0.]*6));slot=[s for s in d['chain'] if s['enabled']][-1];state=json.loads(slot['nativeMatchState']);node=dict(kind='curve',a=0,trim_db=0.,limit_db=0.,ms=ms,knots=knots,values=vals,eq=[0.]*7,side_db=0.,threshold=1.,ratio=1.);state['recipe']['nodes']=[node];slot['nativeMatchState']=json.dumps(state,separators=(',',':'));return encode(d)

def coherent(y,t,strength):
    y,t=(np.asarray(x,dtype=np.float64) for x in (y,t))
    if y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or len(y)<44100 or not all(np.isfinite(x).all() for x in (y,t)) or min(np.mean(y*y),np.mean(t*t))<1e-14 or not 0<strength<=1:raise ValueError('invalid training pair')
    t=t*np.sqrt(np.mean(y*y)/np.mean(t*t));x=np.column_stack([y.mean(1),(y[:,0]-y[:,1])*.5]);n=2048
    stft=lambda a:np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,n,axis=0)[::512].transpose(0,2,1)*np.hanning(n)[None,:,None],axis=1)
    X=stft(x);Y=stft(t-y);cov=np.einsum('nfi,nfj->fij',X.conj(),X,optimize=True);cross=np.einsum('nfi,nfj->fij',X.conj(),Y,optimize=True);p=np.trace(cov,axis1=1,axis2=2).real;reg=.15*(p+np.percentile(p,75)*.02)+1e-9;h=np.linalg.solve(cov+reg[:,None,None]*np.eye(2)[None],cross);h*=np.minimum(1,1.5/np.maximum(abs(h),1e-12));f=np.fft.rfftfreq(n,1/44100);h*=np.clip(f/60,0,1)[:,None,None]*np.clip((21000-f)/3000,0,1)[:,None,None];z=np.fft.irfft(h,n=n,axis=0);z=np.concatenate([z[-128:],z[:129]],axis=0)*np.hanning(257)[:,None,None]*strength;z[128]+=np.array([[1,1],[1,-1]]);return z.reshape(257,4)

