"""Train-only envelope-window analysis for a native causal curve proposal.
No audio output is generated here. All candidates require actual native rendering.
"""
import numpy as np
from scipy import signal, optimize
RATE=44100
KNOTS=np.array([-110.,-80.,-60.,-45.,-34.,-24.,-12.,0.])

def fit_window_curve(candidate,reference,output_db,ms):
    if np.iscomplexobj(candidate) or np.iscomplexobj(reference):raise ValueError('complex PCM')
    y,t=(np.asarray(v,dtype=np.float64) for v in (candidate,reference))
    if y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or not RATE<=len(y)<=RATE*60 or not all(np.isfinite(v).all() for v in (y,t)) or min(np.mean(y*y),np.mean(t*t))<1e-14 or not np.isfinite(output_db) or not -24<=output_db<=24 or not np.isfinite(ms) or not 1<=ms<=400:raise ValueError('invalid aligned training input')
    y=y*10**(-output_db/20);t=t*np.sqrt(np.mean(y*y)/np.mean(t*t))
    # The native detector operates before the final trim. Use its actual
    # sample-rate energy estimate; aggregate only the analysis objective.
    step=44;size=len(y)//step*step; y,t=y[:size],t[:size]
    p=np.mean(y*y,axis=1);r=np.mean(t*t,axis=1);a=-np.expm1(-1000/(RATE*ms));det=10*np.log10(np.maximum(signal.lfilter([a],[1,a-1],p),1e-12))[step//2::step]
    D=np.column_stack([np.interp(det,KNOTS,np.eye(8)[i]) for i in range(8)])
    sm=-np.expm1(-1000*step/(RATE*5.));D=signal.lfilter([sm],[1,sm-1],D,axis=0)
    mid=lambda v:np.mean(v.mean(1).reshape(-1,step)**2,axis=1)
    py=p.reshape(-1,step).mean(1);pr=r.reshape(-1,step).mean(1);my,mt=mid(y),mid(t)
    width=25;hop=10;window=lambda v:np.convolve(v,np.ones(width)/width,mode='valid')[::hop]
    floor=10*np.log10(max(np.mean(pr),1e-14))-80
    db=lambda v:np.maximum(10*np.log10(np.maximum(v,1e-14)),floor)
    target=db(window(mt));raw=db(window(my));keep=(np.arange(len(target))>=10)&(np.maximum(target,raw)>floor+1)
    if keep.sum()<30:raise ValueError('insufficient training windows')
    # Protect active phrases as well as noise/breath/tails. The gain model
    # approximates the measurement only; no proxy-rendered samples are scored.
    weights=np.where(target>10*np.log10(np.mean(pr))-30,1.,.75)
    diff=np.diff(np.eye(8),n=2,axis=0)
    def loss(c):
        g=10**(D@c/10);scale=np.mean(pr)/max(np.mean(py*g),1e-14)
        e=(db(window(my*g*scale))-target)*weights
        return np.r_[e[keep],1.5*c,2.5*(diff@c)]
    opt=optimize.least_squares(loss,np.zeros(8),bounds=(-10,10),loss='soft_l1',f_scale=1.5,max_nfev=24)
    return KNOTS.tolist(),opt.x.tolist()
