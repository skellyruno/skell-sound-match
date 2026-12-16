"""Cross-phrase stationary native transfer proposal (analysis only).

Fit shared direct/nonlinear and delayed response from chronological training
folds. Penalize fold-varying complex transfer before converting to a bounded
native FIR. Never evaluate proxy-rendered audio or consume holdout data.
"""
import numpy as np
from scaled_native_fit import native_basis

RATE=44100

def transfer_candidates(source,reference,kind=0,taps=8193,reg=.035):
    x,t=map(np.asarray,(source,reference))
    if (x.shape!=t.shape or x.ndim!=2 or x.shape[1]!=2 or not RATE*2<=len(x)<=RATE*30
        or any(np.iscomplexobj(v) or not np.isfinite(v).all() or np.mean(v.astype(float)**2)<1e-14 for v in (x,t))
        or type(kind) is not int or kind not in (0,4) or type(taps) is not int or taps not in (1025,4097,8193,16001)
        or not np.isfinite(reg) or not .005<=reg<=.2):raise ValueError('invalid shared transfer evidence')
    n=4096 if taps==1025 else 16384 if taps==4097 else 32768
    b=native_basis(x,kind);p=b.shape[1];hop=n//8
    win=np.hanning(n)
    def stft(a):return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,n,axis=0)[::hop].transpose(0,2,1)*win[None,:,None],axis=1)
    X,Y=map(stft,(b,t));e=np.mean(abs(X[:,:,0])**2,axis=1);active=e>max(float(e.max())*1e-4,1e-12)
    folds=np.array_split(np.arange(len(X)),3)
    if min(sum(active[i]) for i in folds)<3:raise ValueError('insufficient source-active transfer folds')
    # Balance phrases, but avoid excessive weighting of nearly silent frames.
    w=np.clip((np.median(e[active])/np.maximum(e,1e-12))**.35,.2,4.);w[~active]=.01
    cov=[];cross=[]
    for i in folds:
        a=X[i]*np.sqrt(w[i])[:,None,None];z=Y[i]*np.sqrt(w[i])[:,None,None]
        cov.append(np.einsum('nfi,nfj->fij',a.conj(),a,optimize=True)/len(i));cross.append(np.einsum('nfi,nfj->fij',a.conj(),z,optimize=True)/len(i))
    C=np.asarray(cov);B=np.asarray(cross);c=C.mean(0);q=B.mean(0)
    diag=np.maximum(np.diagonal(c,axis1=1,axis2=2).real,0);floor=np.maximum(np.percentile(diag,75,axis=0)*.015,1e-10);D=diag+floor
    eye=np.eye(p)[None];h=np.linalg.solve(c+reg*D[:,:,None]*eye,q)
    # Fold-local disagreement expressed in normalized prediction space. Apply
    # a common confidence per frequency/output, not per arbitrarily scaled basis.
    hs=np.stack([np.linalg.solve(a+reg*D[:,:,None]*eye,z) for a,z in zip(C,B)])
    diff=hs-h[None];variance=np.maximum(np.einsum('kfio,fij,kfjo->kfo',diff.conj(),c,diff,optimize=True).real.mean(0),0)
    power=np.maximum(np.einsum('fio,fij,fjo->fo',h.conj(),c,h,optimize=True).real,0)
    confidence=power/(power+variance+1e-12)
    for strength in (0.,.75):
        z=h*((1-strength)+strength*confidence[:,None,:]);z*=np.minimum(1,8/np.maximum(abs(z),1e-12))
        z=np.fft.irfft(z,n=n,axis=0);z=np.concatenate([z[-128:],z[:taps-128]],axis=0)
        z[:128]*=np.sin(np.linspace(0,np.pi/2,128))[:,None,None]**2;tail=min(1024,(taps-128)//4);z[-tail:]*=np.cos(np.linspace(0,np.pi/2,tail))[:,None,None]**2
        z*=min(1.,120/max(float(np.max(np.sum(abs(z),axis=(0,1)))),1e-12))
        yield 'pooled' if strength==0 else 'consensus',z.reshape(taps,-1)
