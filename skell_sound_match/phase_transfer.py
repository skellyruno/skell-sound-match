"""Experimental offline phase correction from aligned development pairs.

No reference is consumed at replay. Equal-weight recording estimates avoid
letting a long recording dominate. Not a causal or native plugin implementation.
"""
import numpy as np
from scipy.signal import fftconvolve
from .spectral_stereo import _pair, _audio, _ms, _lr, compare
from .spectral_refinement import protect


def _nfft(rate):
    return 2**int(np.ceil(np.log2(rate*.064)))


def _cross(reference, candidate, rate):
    a,b=_pair(reference,candidate,rate)
    n=_nfft(rate); w=np.hanning(n)
    # At most 256 evenly spaced windows per recording. Avoid memory growth.
    starts=np.linspace(0,len(a)-n,min(256,1+(len(a)-n)//(n//2)),dtype=int)
    aa=np.zeros((n//2+1,2)); bb=aa.copy(); ab=np.zeros_like(aa,dtype=complex)
    a,b=_ms(a),_ms(b)
    for i in starts:
        x=np.fft.rfft(a[i:i+n]*w[:,None],axis=0)
        y=np.fft.rfft(b[i:i+n]*w[:,None],axis=0)
        aa+=abs(x)**2; bb+=abs(y)**2; ab+=x*y.conj()
    power=aa*bb
    coh=np.divide(abs(ab)**2,power,out=np.zeros_like(aa),where=power>1e-20)
    # Mask unsupported bins; bounded phase correction, no boost or inversion.
    conf=np.clip((coh-.35)/.45,0,1)
    conf*=((aa>1e-8*aa.max(axis=0))&(bb>1e-8*bb.max(axis=0)))
    return np.clip(np.angle(ab),-.45,.45)*conf


def fit(pairs, rate):
    """Each item is (verified recording group, reference, candidate)."""
    if type(rate) is not int or not 8000<=rate<=192000 or not 1<=len(pairs)<=32:
        raise ValueError('invalid development set')
    groups=set(); phases=[]
    for group,a,b in pairs:
        if not isinstance(group,str) or not group.strip() or group.strip().casefold() in groups:
            raise ValueError('unique development groups required')
        groups.add(group.strip().casefold()); phases.append(_cross(a,b,rate))
    # Median phase across recordings; disagreements shrink rather than amplify.
    phase=np.median(phases,axis=0); phase[[0,-1]]=0
    h=np.fft.fftshift(np.fft.irfft(np.exp(1j*phase),axis=0),axes=0)
    half=max(1,int(rate*.005)); mid=len(h)//2
    h=h[mid-half:mid+half+1].copy()*np.hanning(2*half+1)[:,None]
    # Limit L1 of deviation from identity; controls worst-case perturbation.
    h[half]-=1
    h*=np.minimum(1,.5/np.maximum(np.sum(abs(h),axis=0),1e-12))
    h[half]+=1
    return h


def render(candidate, rate, kernel, *, strength=1., input_gain_db=0.):
    if type(rate) is not int or not 8000<=rate<=192000 or not 0<=strength<=1 or not -12<=input_gain_db<=6:
        raise ValueError('invalid replay settings')
    h=np.asarray(kernel,dtype=float); half=max(1,int(rate*.005))
    if h.shape!=(2*half+1,2) or not np.isfinite(h).all():
        raise ValueError('invalid kernel')
    d=h.copy(); d[half]-=1
    if np.max(np.sum(abs(d),axis=0))>.5000000001:
        raise ValueError('kernel exceeds deviation bound')
    x=_ms(_audio(candidate))*10**(input_gain_db/20)
    y=x+strength*np.column_stack([fftconvolve(x[:,c],d[:,c],mode='same') for c in range(2)])
    return protect(_lr(y),rate)


def assess(reference, baseline, trial, rate):
    a,b=_pair(reference,baseline,rate); _,c=_pair(a,trial,rate)
    r=compare(a,b,c,rate)
    norm=max(np.linalg.norm(a),1e-12)
    old,new=[float(np.linalg.norm(a-x)/norm) for x in (b,c)]
    # 10ms envelope checks preserve short-time dynamics and transient levels.
    n=rate//100
    def env(x):
        x=_ms(x[:len(x)//n*n]).reshape(-1,n,2)
        return 10*np.log10(np.maximum(np.mean(x*x,axis=1),1e-12))
    e,f,g=map(env,(a,b,c)); active=(e>-65)|(f>-65)
    oldenv,newenv=[float(np.mean(abs(e-x)[active])) for x in (f,g)] if active.any() else (120.,120.)
    mask=np.asarray(r['counts'])>=10
    band_delta=np.asarray(r['after'])-np.asarray(r['before'])
    # Phase-specific gate: spectral nonregression, not forced spectral improvement.
    ok=bool(mask.any() and np.all(band_delta[mask]<=.10) and r['new_leakage_cells']==0 and r['peak_dbtp']<=-1 and newenv<=oldenv+.05 and old-new>=.002)
    return dict(eligible=ok,waveform_before=old,waveform_after=new,transient_before_db=oldenv,transient_after_db=newenv,spectral=r,approved=False)


def select(pairs, rate):
    """Freeze a shared kernel and choose strength using development only."""
    h=fit(pairs,rate); best=0.; best_gain=0.; history=[]
    for strength in (.25,.5,.75,1.):
        rows=[assess(a,b,render(b,rate,h,strength=strength)[0],rate) for _,a,b in pairs]
        gain=float(np.mean([r['waveform_before']-r['waveform_after'] for r in rows]))
        passed=all(r['eligible'] for r in rows)
        history.append(dict(strength=strength,eligible=passed,mean_waveform_improvement=gain))
        if passed and gain>best_gain:
            best,best_gain=strength,gain
    return h,best,history
