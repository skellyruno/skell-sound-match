"""Offline source-only rhythmic stereo modulation trials.

Style comparisons are distributional, not take-aligned waveform comparisons.
The frozen renderer requires no reference; absolute sample clock is explicit.
No approval, preset export or claim of exact original plugin reconstruction.
"""
from dataclasses import dataclass
import numpy as np
from scipy.signal import butter, sosfilt
from .spectral_stereo import _audio, _levels, _ms, _peak, _edges
from .spectral_refinement import protect


@dataclass(frozen=True)
class Recipe:
    rate_hz: float
    delay_ms: float
    depth_ms: float
    wet: float
    pan_phase: float
    cutoff_hz: float
    gain_db: float = 0.
    phase: float = 0.


def render(source, rate, recipe, *, input_gain_db=0.):
    """Causal cubic interpolation with bounded read-head speed; offline lookahead protection."""
    if type(rate) is not int or not 8000 <= rate <= 192000:
        raise ValueError('invalid sample rate')
    if not isinstance(recipe, Recipe):
        raise ValueError('invalid recipe')
    p = recipe
    values = [p.rate_hz,p.delay_ms,p.depth_ms,p.wet,p.pan_phase,p.cutoff_hz,p.gain_db,p.phase,input_gain_db]
    if not np.isfinite(values).all() or not (.1<=p.rate_hz<=16 and 2<=p.delay_ms<=100 and 0<=p.depth_ms<=p.delay_ms-1 and 2*np.pi*p.rate_hz*p.depth_ms/1000<=.85 and 0<=p.wet<=1 and 0<=p.pan_phase<=2*np.pi and 1000<=p.cutoff_hz<=20000 and -18<=p.gain_db<=12 and 0<=p.phase<=2*np.pi and -12<=input_gain_db<=6):
        raise ValueError('recipe outside bounds')
    x=_audio(source)*10**(input_gain_db/20)
    if not len(x): raise ValueError('empty source')
    # Causal wet filtering. Preserve dry channel identity and delay tails within
    # the supplied input length; caller may supply zero padding to flush tails.
    sos=butter(2,min(p.cutoff_hz,rate*.45),fs=rate,output='sos')
    wet=sosfilt(sos,x,axis=0)
    t=np.arange(len(x),dtype=float); w=2*np.pi*p.rate_hz*t/rate+p.phase
    y=np.empty_like(x)
    for ch in range(2):
        delay=(p.delay_ms+p.depth_ms*np.sin(w+ch*p.pan_phase))*rate/1000
        position=t-delay; i=np.floor(position).astype(np.int64); f=position-i
        # Four-point Lagrange; zero history, never reads future input because
        # minimum delay is at least 1 ms (8 samples at the lowest rate).
        weights=(-f*(f-1)*(f-2)/6,(f+1)*(f-1)*(f-2)/2,-(f+1)*f*(f-2)/2,(f+1)*f*(f-1)/6)
        v=np.zeros(len(t))
        for off,weight in zip((-1,0,1,2),weights):
            j=i+off; mask=(j>=0)&(j<len(t)); v[mask]+=weight[mask]*wet[j[mask],ch]
        y[:,ch]=(1-p.wet)*x[:,ch]+p.wet*v
    return protect(y*10**(p.gain_db/20),rate)


def descriptors(audio, rate):
    """Active distributions independent of time alignment. Separate dynamics,
    relative spectral shape, stereo balance and short-time movement.
    """
    if type(rate) is not int or not 8000<=rate<=192000: raise ValueError('invalid rate')
    x=_audio(audio); n=rate//10
    if len(x)<rate: raise ValueError('at least one second required')
    ms=_ms(x); levels=_levels(ms,rate)
    def short(block):
        a=ms[:len(ms)//block*block].reshape(-1,block,2)
        return 10*np.log10(np.maximum(np.mean(a*a,axis=1),1e-12))
    env=short(n); active=env[:,0]>max(-65,np.max(env[:,0])-35)
    if active.sum()<8: raise ValueError('insufficient active audio')
    e=env[active]; width=np.clip(e[:,1]-e[:,0],-80,20)
    # Level-independent band shape, using medians to reduce phoneme sensitivity.
    shape=np.median(np.clip(levels[active]-e[:,None,:],-70,10),axis=0)
    s=short(rate//100); mask=(s[:-1,0]>-65)&(s[1:,0]>-65)
    if mask.sum()<10: raise ValueError('insufficient movement evidence')
    motion=np.median(abs(np.diff(np.clip(s[:,1]-s[:,0],-80,20)))[mask])
    return dict(level=float(np.median(e[:,0])),shape=shape,width=np.percentile(width,[25,50,75]),
                dynamics=np.percentile(e[:,0],[10,50,90])-np.median(e[:,0]),motion=float(motion))


def distance(reference, candidate):
    """Descriptor distances in dB, not perceptual similarity percentages."""
    parts=dict(level=abs(reference['level']-candidate['level']),
        tone=float(np.mean(abs(reference['shape'][:,0]-candidate['shape'][:,0]))),
        side_tone=float(np.mean(abs(reference['shape'][:,1]-candidate['shape'][:,1]))),
        width=float(np.mean(abs(reference['width']-candidate['width']))),
        dynamics=float(np.mean(abs(reference['dynamics']-candidate['dynamics']))),
        movement=abs(reference['motion']-candidate['motion']))
    parts['score']=sum(parts.values())/6
    return parts
