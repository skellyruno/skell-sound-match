"""Bounded iterative offline FIR refinement and linked peak protection.

Training selection uses development audio only. The protector is a candidate
post-FIR stage, not proof of full native chain input-stress safety.
"""
import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import resample_poly
from .spectral_stereo import _pair, _audio, _peak, fit, apply, compare


def protect(x, rate, *, ceiling=-1.0):
    """Offline linked gain envelope, with lookahead and a smoothed release.

    Bypass exactly when safe. A 0.2 dB guard allows for resampling changes;
    verify reconstructed audio, with a final common gain only if necessary.
    """
    x=_audio(x)
    if type(rate) is not int or not 8000<=rate<=192000 or not -12<=ceiling<=-0.1 or not len(x):
        raise ValueError('invalid protector input')
    p=_peak(x)
    if p<=ceiling:
        return x.copy(),dict(peak_dbtp=p,max_reduction_db=0.,mean_reduction_db=0.)
    target=10**((ceiling-.2)/20)
    # Peak at each base-rate frame, including intersample positions.
    peaks=np.max(np.abs(resample_poly(x,4,1,axis=0)).reshape(len(x),4,2),axis=(1,2))
    required=np.maximum(0.,20*np.log10(np.maximum(peaks,1e-12)/target))
    # Extend peak requirements symmetrically by 4ms, then smooth with a
    # positive 4ms box. This is offline lookahead, not causal plugin code.
    half=max(1,int(rate*.004))
    spread=maximum_filter1d(required,size=2*half+1,mode='constant',cval=0.)
    from scipy.ndimage import uniform_filter1d
    reduction=uniform_filter1d(spread,size=2*half+1,mode='constant',cval=0.)
    # A one-pole 60 ms release tail reduces abrupt recovery.
    # Take the larger of the lookahead envelope and its smoothed tail.
    from scipy.signal import lfilter
    a=np.exp(-1/(rate*.06))
    release=lfilter([1-a],[1,-a],reduction)
    reduction=np.maximum(reduction,release)
    reduction=np.maximum(reduction,required)
    y=x*10**(-reduction[:,None]/20)
    out=_peak(y)
    if out>ceiling:
        extra=out-ceiling+.001
        y*=10**(-extra/20); reduction+=extra; out=_peak(y)
    return y,dict(peak_dbtp=out,max_reduction_db=float(np.max(reduction)),mean_reduction_db=float(np.mean(reduction)))


def render(candidate, rate, gains, *, input_gain_db=0., ceiling=-1.):
    """Render the same frozen linear FIR + linked protector at nominal/stress input."""
    if not np.isfinite(input_gain_db) or not -12<=input_gain_db<=6:
        raise ValueError('invalid input gain')
    return protect(apply(_audio(candidate)*10**(input_gain_db/20),rate,gains),rate,ceiling=ceiling)


def select(reference, candidate, rate):
    """Actual-render search, bounded +/-3 dB. No later data used here.

    Only choose candidates that pass the development spectral gate. Multiple
    residual steps address gain interactions between adjacent FIR bands.
    """
    a,b=_pair(reference,candidate,rate)
    first=fit(a,b,rate)
    candidates=[first*.5,first, np.clip(first*1.5,-3,3)]
    best=np.zeros_like(first); best_score=0.; history=[]
    for i in range(9):
        if i<len(candidates):
            g=candidates[i]
        else:
            # Refit remaining discrepancy from actual current render, using
            # the best training recipe so far. Cycle conservative step sizes.
            residual=fit(a,apply(b,rate,best),rate)
            step=(.5,1.,1.5)[(i-len(candidates))%3]
            g=np.clip(best+step*residual,-3,3)
        y,lim=render(b,rate,g)
        r=compare(a,b,y,rate)
        score=r['mean_improvement_db']
        history.append(dict(improvement_db=score,eligible=r['eligible'],nominal_reduction_db=lim['max_reduction_db']))
        if r['eligible'] and score>best_score:
            best,best_score=g.copy(),score
    return best,history
