"""Paired voiced-frame pitch evidence; native pitch module proposals only."""
import numpy as np
from scipy import signal
RATE=44100

def _track(x):
    # Downsample for analysis, not rendering. YIN cumulative-mean difference
    # selects first credible period rather than strongest harmonic.
    y=signal.resample_poly(np.asarray(x,dtype=np.float64).mean(1),1,4)
    sr=RATE/4;n=1024;hop=220;lo=int(sr/480);hi=int(sr/55)
    a=np.lib.stride_tricks.sliding_window_view(y,n)[::hop].copy()
    a-=a.mean(1,keepdims=True);power=np.mean(a*a,axis=1)
    voiced=power>max(np.percentile(power,90)*.003,1e-9)
    z=a[:,:n-hi];d=np.stack([np.mean((z-a[:,lag:lag+n-hi])**2,axis=1) for lag in range(1,hi+1)],axis=1)
    d=d*np.arange(1,hi+1)/np.maximum(np.cumsum(d,axis=1),1e-16)
    out=np.full(len(a),np.nan)
    for i,row in enumerate(d):
        if not voiced[i]:continue
        inds=np.flatnonzero((row[lo-1:-2]<.18)&(row[lo-1:-2]<=row[lo-2:-3])&(row[lo-1:-2]<row[lo:-1]))+lo-1
        if not len(inds):continue
        j=inds[0];l=j+1;den=row[j-1]-2*row[j]+row[j+1]
        if den>1e-10:l+=np.clip(.5*(row[j-1]-row[j+1])/den,-.5,.5)
        out[i]=sr/l
    return out

def pitch_evidence(dry,target):
    x,t=(np.asarray(v) for v in (dry,target))
    if x.shape!=t.shape or x.ndim!=2 or x.shape[1]!=2 or not RATE*2<=len(x)<=RATE*30 or any(np.iscomplexobj(v) or not np.isfinite(v).all() for v in (x,t)):raise ValueError('invalid paired pitch input')
    f,g=_track(x),_track(t);good=np.isfinite(f)&np.isfinite(g);delta=12*np.log2(g[good]/f[good]);
    if len(delta)<20:return None
    med=float(np.median(delta));mad=float(np.median(abs(delta-med)));support=float(np.mean(abs(delta-med)<.75));coverage=float(good.mean())
    # Reject octave/harmonic ambiguity: require temporal consistency on both halves.
    first=good.copy();first[len(first)//2:]=False;last=good.copy();last[:len(last)//2]=False
    if min(first.sum(),last.sum())<8:return None
    halves=[float(np.median(12*np.log2(g[m]/f[m]))) for m in (first,last)]
    if not .75<=abs(med)<=12.5 or mad>.55 or support<.7 or coverage<.2 or abs(halves[0]-halves[1])>.75:return None
    return dict(semitones=float(np.clip(med,-12,12)),mad=mad,support=support,coverage=coverage,frames=int(good.sum()))

def pitch_start(doc,semitones,formant=0.):
    import copy
    if not np.isfinite(semitones) or not np.isfinite(formant) or not -12<=semitones<=12 or not -12<=formant<=12:raise ValueError('invalid shift')
    d=copy.deepcopy(doc)
    if any(s['enabled'] or s['type']!=0 for s in d['chain']):raise ValueError('pitch start requires neutral rack')
    d['chain'][0]=dict(slotId=0,type=30,enabled=True,wet=1.,params=[.5+semitones/24,.5+formant/24,1.,1.]+[.5]*12)
    return d

def pitch_room_start(doc,semitones,formant,wet):
    """Native room challenger following native pitch; no fitted prior state."""
    if not np.isfinite(wet) or not 0<=wet<=1:raise ValueError('invalid room wet')
    d=pitch_start(doc,semitones,formant)
    d['chain'][1]=dict(slotId=1,type=18,enabled=True,wet=float(wet),params=[.6,.6,.06,.25]+[.5]*12)
    return d

def room_evidence(dry,target):
    """Strong target side-energy increase; not a claim of exact reverb identity."""
    if np.iscomplexobj(dry) or np.iscomplexobj(target):raise ValueError('complex room evidence')
    x,t=(np.asarray(v,dtype=np.float64) for v in (dry,target))
    if x.shape!=t.shape or x.ndim!=2 or x.shape[1]!=2 or not RATE*2<=len(x)<=RATE*30 or any(not np.isfinite(v).all() for v in (x,t)):raise ValueError('invalid room evidence')
    def width(v):
        mid=v.mean(1);side=(v[:,0]-v[:,1])*.5
        return max(-40.,10*np.log10(max(np.mean(side*side),1e-14)/max(np.mean(mid*mid),1e-14)))
    return bool(width(t)>width(x)+12 and width(t)>-15)
