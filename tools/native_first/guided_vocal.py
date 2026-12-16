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
