"""Optional reference-assisted stereo role demixing; no verified role labels."""
import numpy as np
from scipy import signal, ndimage
from reference_preparation import RATE, ROLES, audio

def spatial_roles(vocal, rate, references):
    x=audio(vocal,minimum=RATE)
    if rate!=RATE or len(x)>30*RATE or not references or not set(references)<=set(ROLES):
        raise ValueError('bounded stereo role references required')
    n=1024; hop=256
    def stft(a): return signal.stft(a.T,rate,nperseg=n,noverlap=n-hop)[2].transpose(1,2,0).astype(np.complex128)
    z=stft(x); F,T,_=z.shape; keys=list(references); D=[]; cov=[]; owner=[]
    for i,k in enumerate(keys):
        a=audio(references[k],minimum=RATE)
        if len(a)>30*RATE: raise ValueError('reference too long')
        s=stft(a); p=np.sum(abs(s)**2,axis=2); e=p.sum(0); ix=np.flatnonzero(e>max(e.max()*.01,1e-12))
        if len(ix)<12: raise ValueError('insufficient reference activity')
        ix=ix[np.linspace(0,len(ix)-1,min(48,len(ix))).astype(int)]
        D.append(p[:,ix]/np.maximum(e[ix],1e-14)); owner.extend([i]*len(ix))
        c=np.einsum('ftc,ftd->fcd',s,s.conj()); c=ndimage.gaussian_filter1d(c,1.5,axis=0)
        tr=np.trace(c,axis1=-2,axis2=-1).real
        rel=tr/(tr+max(float(tr.max())*1e-4,1e-14))
        c=c/np.maximum(tr[:,None,None],1e-14); w=.92*rel[:,None,None]
        cov.append(w*c+(1-w)*np.eye(2)[None]/2)
    D=np.concatenate(D,axis=1); owner=np.asarray(owner); cov=np.stack(cov)
    obs=np.sum(abs(z)**2,axis=2); scale=np.maximum(D.mean(1),D.max()*1e-4); A=D/np.sqrt(scale[:,None]); P=obs/np.sqrt(scale[:,None]); h=np.broadcast_to(np.maximum(obs.sum(0),1e-14)/D.shape[1],(D.shape[1],T)).copy()
    rhs=A.T@P; gram=A.T@A
    for _ in range(36): h*=rhs/np.maximum(gram@h,1e-14)
    power=np.stack([D[:,owner==i]@h[owner==i] for i in range(len(keys))]); power=ndimage.gaussian_filter(power,(0,.45,.6)); total=power.sum(0)
    residual=np.maximum(obs-total,0)+.12*np.maximum(obs,total)+1e-14
    estimates=np.empty((len(keys),F,T,2),dtype=np.complex64)
    # Bound covariance working memory independently of excerpt length.
    for a in range(0,T,96):
        b=min(T,a+96); C=power[:,:,a:b,None,None]*cov[:,:,None,:,:]
        S=C.sum(0)+residual[:,a:b,None,None]*np.eye(2)[None,None]/2
        whiten=np.linalg.solve(S,z[:,a:b,:,None])[...,0]
        estimates[:,:,a:b]=np.einsum('kftcd,ftd->kftc',C,whiten)
    out={k:np.zeros_like(x) for k in ROLES}
    for k,v in zip(keys,estimates):
        y=signal.istft(v.transpose(2,0,1),rate,nperseg=n,noverlap=n-hop)[1].T[:len(x)]
        out[k]=audio(y)
    return out
