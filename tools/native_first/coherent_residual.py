"""Frequency-coherence-weighted residual proposal for an existing native model.
Fit only from aligned training audio; no substitute rendering or scoring.
"""
import numpy as np
from scipy import ndimage
RATE=44100

def propose_residual(candidate, reference, strength=.7, taps=513):
    if np.iscomplexobj(candidate) or np.iscomplexobj(reference):raise ValueError('complex PCM')
    y,t=(np.asarray(v,dtype=np.float64) for v in (candidate,reference))
    if y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or not RATE<=len(y)<=RATE*60 or not all(np.isfinite(v).all() for v in (y,t)) or min(np.mean(y*y),np.mean(t*t))<1e-14 or type(taps) is not int or taps not in (257,513,1025) or not np.isfinite(strength) or not 0<=strength<=1:raise ValueError('invalid residual input')
    t=t*np.sqrt(np.mean(y*y)/np.mean(t*t));x=np.column_stack((y.mean(1),(y[:,0]-y[:,1])*.5));n=4096;hop=1024
    stft=lambda a:np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,n,axis=0)[::hop].transpose(0,2,1)*np.hanning(n)[None,:,None],axis=1)
    X,Y=stft(x),stft(t-y);cov=np.einsum('nfi,nfj->fij',X.conj(),X,optimize=True);cross=np.einsum('nfi,nfj->fij',X.conj(),Y,optimize=True)
    diag=np.maximum(np.diagonal(cov,axis1=1,axis2=2).real,0);floor=np.maximum(np.percentile(diag,75,axis=0)*.025,1e-10);h=np.linalg.solve(cov+.08*(diag+floor)[:,:,None]*np.eye(2)[None],cross)
    # Estimated coherent residual fraction, shrunk independently for each output.
    rp=np.sum(abs(Y)**2,axis=0);expl=np.maximum(np.real(np.sum(cross.conj()*h,axis=1)),0.);coh=np.clip(expl/np.maximum(rp,1e-10),0,1);conf=np.clip((ndimage.gaussian_filter1d(coh,3,axis=0)-.08)/.6,0,1)
    h*=conf[:,None,:];h*=np.minimum(1,1.25/np.maximum(abs(h),1e-12));f=np.fft.rfftfreq(n,1/RATE);h*=np.clip(f/65,0,1)[:,None,None]*np.clip((21000-f)/3000,0,1)[:,None,None]
    z=np.fft.irfft(h,n=n,axis=0);z=np.concatenate((z[-128:],z[:taps-128]),axis=0);z[:128]*=np.sin(np.linspace(0,np.pi/2,128))[:,None,None]**2;end=min(128,(taps-128)//2);z[-end:]*=np.cos(np.linspace(0,np.pi/2,end))[:,None,None]**2;z*=strength;z[128]+=np.array([[1,1],[1,-1]])
    z*=min(1.,64/max(np.sum(abs(z),axis=(0,1))));return z.reshape(taps,4)
