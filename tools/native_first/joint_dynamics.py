"""Training-only joint envelope/crest parameter proposals for native envelope node.
Moment approximation is used only to propose parameters, not to render or score.
"""
import numpy as np
from scipy import signal, optimize
from temporal_fit import envelope_node
RATE=44100


def joint_proposals(candidate, reference, output_db):
    if np.iscomplexobj(candidate) or np.iscomplexobj(reference):
        raise ValueError('complex PCM')
    y,t=(np.asarray(v,dtype=np.float64) for v in (candidate,reference))
    if (y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or not RATE<=len(y)<=RATE*30
            or any(not np.isfinite(v).all() or np.mean(v*v)<1e-14 for v in (y,t))
            or not np.isfinite(output_db) or not -24<=output_db<=24):
        raise ValueError('invalid training PCM')
    y=y*10**(-output_db/20);t=t*np.sqrt(np.mean(y*y)/np.mean(t*t))
    # 0.5 ms moments approximate the native sample-wise envelope and transient
    # transfer. Use the same 25 ms / 10 ms measurement geometry as score.
    step=21;n=len(y)//step*step;y=y[:n];t=t[:n]
    p=np.mean(y*y,axis=1);q=np.mean(t*t,axis=1)
    def detector(ms):
        a=-np.expm1(-1000/(RATE*ms));return 10*np.log10(np.maximum(signal.lfilter([a],[1,a-1],p),1e-12))[step//2::step]
    a,b,c,d,e=[detector(ms) for ms in (2,10,25,80,250)]
    z=np.clip((c+30)/20,-3,2)
    F=np.column_stack((z,np.clip((a-c)/12,-3,3),np.clip((b-d)/12,-3,3),np.clip((c-e)/12,-3,3),np.maximum(z,0),np.minimum(z,0)**2))
    pblock=p.reshape(-1,step).mean(1);qblock=q.reshape(-1,step).mean(1)
    mid=lambda x:np.mean(x.mean(1).reshape(-1,step)**2,axis=1)
    my,mt=mid(y),mid(t);peak=np.max(abs(y),axis=1).reshape(-1,step).max(1)
    target_crest=20*np.log10(max(np.max(abs(t)),1e-12)/np.sqrt(q.mean()))
    win=round(.025*RATE/step);hop=round(.010*RATE/step)
    w=lambda v:np.convolve(v,np.ones(win)/win,mode='valid')[::hop]
    floor=10*np.log10(q.mean())-80
    db=lambda v:np.maximum(10*np.log10(np.maximum(v,1e-14)),floor)
    target=db(w(mt));keep=(np.arange(len(target))>=10)&(np.maximum(target,db(w(my)))>floor+1)
    if keep.sum()<30:return []
    active=peak[peak>max(peak.max()*.003,1e-8)]
    if len(active)<100:return []
    out=[]
    for ms,percentile in ((8.,85.),(35.,95.)):
        smooth=-np.expm1(-1000*step/(RATE*ms));threshold=float(np.clip(np.percentile(active,percentile),1e-7,8.))
        def objective(v):
            gain=signal.lfilter([smooth],[1,smooth-1],np.clip(F@v[:6],-6,6))
            ag=10**(gain/20)
            # Block RMS is the representative peak for energy; block maximum
            # estimates crest separately, using the native post-envelope order.
            z=np.clip(np.sqrt(pblock)*1.41421356237*ag/threshold,1.,8.)
            eg=(ag*z**v[6])**2
            maxout=np.max(peak*ag*np.clip(peak*ag/threshold,1.,8.)**v[6])
            power=np.mean(pblock*eg)
            delta=(db(w(my*eg*qblock.mean()/max(power,1e-14)))-target)[keep]
            crest=20*np.log10(max(maxout,1e-12)/np.sqrt(max(power,1e-14)))-target_crest
            return .32*np.mean(np.sqrt(delta*delta+.04)-.2)+.08*(np.sqrt(crest*crest+.04)-.2)+.003*np.sum(v[:6]**2)+.012*v[6]**2
        zero=np.zeros(7);res=optimize.minimize(objective,zero,method='L-BFGS-B',bounds=[(-6.,6.)]*6+[(-.7,.5)],options={'maxiter':35,'ftol':1e-6})
        if not np.isfinite(res.x).all() or objective(res.x)>=objective(zero)-.006:continue
        node=envelope_node(res.x[:6],ms);node.update(threshold=threshold,slope=float(res.x[6]))
        out.append((f'joint-{int(ms)}-{int(percentile)}',node))
    return out
