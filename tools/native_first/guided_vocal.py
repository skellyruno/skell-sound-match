"""Optional instrumental-context vocal estimate for Full Song Match.
Use only a confirmed vocal-free passage, never a matched candidate or target.
The linked soft mask is a research estimate, not isolated-vocal ground truth.
"""
import numpy as np
from scipy import signal, ndimage
from reference_preparation import audio, RATE


def estimate_vocals(mix, rate, backing):
    x,b=audio(mix),audio(backing,minimum=RATE)
    if rate!=RATE or len(x)>RATE*30 or len(b)>RATE*30:
        raise ValueError('bounded 44.1 kHz training context required')
    f,_,z=signal.stft(x.T,rate,nperseg=2048,noverlap=1536)
    _,_,bz=signal.stft(b.T,rate,nperseg=2048,noverlap=1536)
    p=np.mean(abs(z)**2,axis=0)
    bp=np.mean(abs(bz)**2,axis=0)
    prior=np.percentile(bp,65,axis=1)
    if np.max(prior)<1e-12:
        raise ValueError('inaudible backing context')
    # Estimate level from relatively strong accompaniment bins. Use the lower
    # half of ratios so dominant vocal harmonics cannot set the background gain.
    mask=(prior>np.max(prior)*1e-4)&((f<130)|(f>6500))
    if mask.sum()<12:mask=prior>np.max(prior)*1e-3
    if mask.sum()<5:raise ValueError('insufficient backing evidence')
    ratio=p[mask]/np.maximum(prior[mask,None],1e-14)
    gain=np.clip(np.percentile(ratio,35,axis=0),.02,6.)
    gain=ndimage.median_filter(gain,size=9)
    residual=np.maximum(p-gain[None,:]*prior[:,None],.015*p)
    w=np.sqrt(residual/np.maximum(p,1e-14))
    w=ndimage.gaussian_filter(np.clip(w,.08,1.),(.65,.75))
    y=signal.istft(z*w[None,:,:],rate,nperseg=2048,noverlap=1536)[1].T[:len(x)]
    return audio(y)


def estimate_vocals_adaptive(mix, rate, backing):
    """Instrumental-context spectral dictionary, without exact beat alignment.

    Fit nonnegative backing power on anchor bins using asymmetric residual
    weights. A bounded linked Wiener mask preserves stereo phase. This is a
    research estimate, not a pretrained neural separator or isolated reference.
    """
    x,b=audio(mix),audio(backing,minimum=RATE)
    if rate!=RATE or len(x)>RATE*30 or len(b)>RATE*30:
        raise ValueError('bounded 44.1 kHz training context required')
    f,_,z=signal.stft(x.T,rate,nperseg=2048,noverlap=1536)
    _,_,bz=signal.stft(b.T,rate,nperseg=2048,noverlap=1536)
    p=np.mean(abs(z)**2,axis=0).astype(np.float64)
    bp=np.mean(abs(bz)**2,axis=0).astype(np.float64)
    power=bp.sum(0);keep=np.flatnonzero(power>max(power.max()*.004,1e-12))
    if len(keep)<8:raise ValueError('insufficient backing context')
    # Select evenly spread context frames; preserve their spectral variations.
    ii=keep[np.linspace(0,len(keep)-1,min(48,len(keep))).astype(int)]
    D=bp[:,ii];D=D/np.maximum(D.sum(0),1e-14)
    prior=np.percentile(bp,65,axis=1);prior/=max(prior.sum(),1e-14)
    # Learn from bass/upper-band evidence, not from the loudest vocal bands.
    anchor=(prior>prior.max()*1e-4)&((f<135)|(f>6200))
    if anchor.sum()<10:anchor=prior>prior.max()*1e-3
    if anchor.sum()<5:raise ValueError('insufficient backing anchors')
    weights=np.ones(len(f))*.15;weights[anchor]=1.
    scale=np.maximum(np.percentile(bp,75,axis=1),bp.max()*1e-6)
    w=weights/np.sqrt(scale)
    Dw=D*w[:,None];P=p*w[:,None]
    # Use a robust, nonnegative multiplicative fit. Downweight unexplained
    # positive energy (possible singing) while penalizing over-subtraction.
    h=np.repeat(np.maximum(p.sum(0),1e-14)[None,:]/D.shape[1],D.shape[1],axis=0)
    for _ in range(18):
        estimate=Dw@h
        ratio=estimate/np.maximum(P,1e-12)
        robust=np.clip(ratio*2.,.10,1.)
        h*= (Dw.T@(robust*P))/(np.maximum(Dw.T@(robust*estimate),1e-14)+1e-12)
    fitted=D@h
    # Avoid large uncertain attenuation in bins outside the learned context.
    fitted=ndimage.gaussian_filter(fitted,(.45,.7))
    noise=np.minimum(fitted,p*1.8)
    residual=np.maximum(p-noise,.008*p)
    mask=np.sqrt(residual/np.maximum(residual+noise,1e-14))
    mask=ndimage.gaussian_filter(np.clip(mask,.06,1.),(.55,.65))
    y=signal.istft(z*mask[None,:,:],rate,nperseg=2048,noverlap=1536)[1].T[:len(x)]
    return audio(y)
