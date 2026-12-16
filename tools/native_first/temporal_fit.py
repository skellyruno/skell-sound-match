"""Train-only fitting of the existing native causal envelope node.
Proxy energy windows estimate bounded coefficients; no proxy PCM is scored.
"""
import numpy as np
from scipy import signal,optimize
RATE=44100

def fit_temporal(candidate,reference,output_db=0.,smooth_ms=5.,regularization=2.,*,state_balanced=False,phrase_balanced=False):
    if np.iscomplexobj(candidate) or np.iscomplexobj(reference):raise ValueError('complex audio')
    y,t=(np.asarray(v,dtype=np.float64) for v in (candidate,reference))
    if y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or not RATE<=len(y)<=RATE*60 or not all(np.isfinite(v).all() for v in (y,t)) or min(np.mean(y*y),np.mean(t*t))<1e-14 or not np.isfinite(output_db) or not -24<=output_db<=24 or not np.isfinite(smooth_ms) or not 1<=smooth_ms<=100 or not np.isfinite(regularization) or not .1<=regularization<=20:raise ValueError('invalid training input')
    y=y*10**(-output_db/20);t=t*np.sqrt(np.mean(y*y)/np.mean(t*t));p=np.mean(y*y,axis=1);q=np.mean(t*t,axis=1)
    step=21;n=len(p)//step*step
    def detector(ms):
        a=-np.expm1(-1000/(RATE*ms));return 10*np.log10(np.maximum(signal.lfilter([a],[1,a-1],p),1e-12))[step//2:n:step]
    a,b,c,d,e=[detector(ms) for ms in (2,10,25,80,250)]
    z=np.clip((c+30)/20,-3,2)
    F=np.column_stack((z,np.clip((a-c)/12,-3,3),np.clip((b-d)/12,-3,3),np.clip((c-e)/12,-3,3),np.maximum(z,0),np.minimum(z,0)**2))
    my=np.mean(y[:n].mean(1).reshape(-1,step)**2,axis=1);mt=np.mean(t[:n].mean(1).reshape(-1,step)**2,axis=1)
    py=p[:n].reshape(-1,step).mean(1);pr=q[:n].reshape(-1,step).mean(1)
    win=round(.025*RATE/step);hop=round(.010*RATE/step);a=-np.expm1(-1000*step/(RATE*smooth_ms))
    w=lambda v:np.convolve(v,np.ones(win)/win,mode='valid')[::hop]
    floor=10*np.log10(pr.mean())-80;db=lambda v:np.maximum(10*np.log10(np.maximum(v,1e-14)),floor)
    target=db(w(mt));initial=db(w(my));keep=(np.arange(len(target))>=10)&(np.maximum(target,initial)>floor+1)
    if keep.sum()<30:raise ValueError('insufficient active windows')
    weights=np.ones(len(target))
    if state_balanced:
        # Codex vocal-state insight: balance voiced bodies, sharp onsets / hiss,
        # and low-energy tails without introducing a different runtime detector.
        # Training-only weighting; native envelope node stays unchanged.
        mid=y[:n].mean(1)
        high=np.diff(mid,prepend=mid[0]);high=np.mean(high.reshape(-1,step)**2,axis=1)
        tilt=10*np.log10(np.maximum(w(high),1e-14)/np.maximum(w(my),1e-14))
        active=target>float(np.percentile(target[keep],90))-30.
        onset=np.r_[0.,np.diff(initial)]>4.
        hiss=tilt>float(np.percentile(tilt[keep],70))
        states=np.where(~active,0,np.where(onset|hiss,1,2))
        for state in range(3):
            member=keep&(states==state);count=int(member.sum())
            if count>=10:weights[member]=np.clip(np.sqrt(keep.sum()/(3*count)),.65,1.8)
        weights/=np.sqrt(np.mean(weights[keep]**2))
    if phrase_balanced:
        # Balance short and long voiced runs using training-only activity.
        # No time-indexed gain table or target signal is needed at playback.
        from scipy.ndimage import label,binary_closing
        active=keep&(target>float(np.percentile(target[keep],90))-30.)
        groups,n_groups=label(binary_closing(active,structure=np.ones(7,dtype=bool)))
        counts=np.bincount(groups[active],minlength=n_groups+1)
        valid=counts[1:][counts[1:]>=10]
        if len(valid)>=2:
            typical=float(np.median(valid))
            for i in range(1,n_groups+1):
                member=keep&(groups==i)&active
                if counts[i]>=10:weights[member]*=np.clip(np.sqrt(typical/counts[i]),.55,1.8)
            weights/=np.sqrt(np.mean(weights[keep]**2))
    def residual(co):
        gain=signal.lfilter([a],[1,a-1],np.clip(F@co,-6,6));g=10**(gain/10);scale=pr.mean()/max(np.mean(py*g),1e-14)
        return np.r_[((db(w(my*g*scale))-target)*weights)[keep],regularization*co]
    fit=optimize.least_squares(residual,np.zeros(6),bounds=(-6,6),loss='soft_l1',f_scale=1.5,max_nfev=28)
    return fit.x.tolist()

def envelope_node(coefficients,smooth_ms,strength=1.):
    c=np.asarray(coefficients,dtype=float)
    if c.shape!=(6,) or not np.isfinite(c).all() or np.max(abs(c))>6 or not 0<=strength<=1 or not 1<=smooth_ms<=100:raise ValueError('invalid envelope node')
    return dict(kind='envelope',a=0,trim_db=0.,limit_db=0.,smooth_ms=smooth_ms,weights=[0.]*6+c.tolist(),strength=strength,eq=[0.]*7,side_db=0.,threshold=1.,slope=0.)
