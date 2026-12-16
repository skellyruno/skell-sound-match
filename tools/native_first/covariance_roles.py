"""Reference-assisted joint spectral/spatial demixing.
Fit nonnegative activations using all stereo covariance entries rather than
only total power. No inferred role labels; preserve unassigned residual.
"""
import numpy as np
from scipy import signal, ndimage
from reference_preparation import RATE, ROLES, audio


def _covariance(z):
    return np.einsum('ftc,ftd->ftcd',z,z.conj())


def _features(c):
    return np.stack((c[...,0,0].real,c[...,1,1].real,
                     np.sqrt(2)*c[...,0,1].real,np.sqrt(2)*c[...,0,1].imag),axis=-1)


def _nnls(A, P, initial, steps=64):
    gram=A.T@A; rhs=A.T@P
    L=max(float(np.max(np.sum(abs(gram),axis=1))),1e-12)
    x=initial.copy(); y=x.copy(); t=1.
    for _ in range(steps):
        q=np.maximum(0.,y+(rhs-gram@y)/L)
        nt=(1+np.sqrt(1+4*t*t))/2
        z=q+(t-1)/nt*(q-x)
        if float(np.sum((y-q)*(q-x)))>0: z=q;nt=1.
        x,y,t=q,z,nt
    return x


def covariance_roles(vocal, rate, references, *, nuisance_reference=None):
    x=audio(vocal,minimum=RATE)
    if rate!=RATE or len(x)>30*RATE or not references or not set(references)<=set(ROLES):
        raise ValueError('bounded stereo role references required')
    fft=1024; hop=256
    def stft(a):return signal.stft(a.T,rate,nperseg=fft,noverlap=fft-hop)[2].transpose(1,2,0).astype(np.complex128)
    z=stft(x); F,T,_=z.shape;keys=[k for k in ROLES if k in references]
    references=dict(references)
    if nuisance_reference is not None:
        references["nuisance"]=audio(nuisance_reference,minimum=RATE);keys.append("nuisance")
    columns=[]; owners=[]; cov=[]
    for i,k in enumerate(keys):
        a=audio(references[k],minimum=RATE)
        if len(a)>30*RATE:raise ValueError('role reference too long')
        s=stft(a);p=np.sum(abs(s)**2,axis=-1);e=p.sum(0)
        ix=np.flatnonzero(e>max(e.max()*.01,1e-12))
        if len(ix)<12:raise ValueError('insufficient reference activity')
        ix=ix[np.linspace(0,len(ix)-1,min(48,len(ix))).astype(int)]
        c=ndimage.gaussian_filter1d(_covariance(s).sum(1),1.5,axis=0)
        tr=np.trace(c,axis1=-2,axis2=-1).real
        rel=tr/(tr+max(float(tr.max())*1e-4,1e-14))
        c=c/np.maximum(tr[:,None,None],1e-14)
        w=.92*rel[:,None,None];c=w*c+(1-w)*np.eye(2)[None]/2
        cov.append(c);columns.append(p[:,ix]/np.maximum(e[ix],1e-14));owners.extend([i]*len(ix))
    D=np.concatenate(columns,axis=1); owners=np.asarray(owners); C=np.stack(cov)
    obs=np.sum(abs(z)**2,axis=2)
    Q=ndimage.gaussian_filter(_covariance(z),(0.,1.2,0.,0.))
    feat=_features(C);A=np.concatenate([feat[i,:,None,:]*D[:,owners==i,None] for i in range(len(keys))],axis=1)
    scale=np.maximum(D.mean(1),D.max()*1e-4)
    A=(A/np.sqrt(scale[:,None,None])).transpose(0,2,1).reshape(F*4,-1)
    P=(_features(Q)/np.sqrt(scale[:,None,None])).transpose(0,2,1).reshape(F*4,T)
    h=_nnls(A,P,np.broadcast_to(obs.sum(0)/D.shape[1],(D.shape[1],T)).copy())
    power=np.stack([D[:,owners==i]@h[owners==i] for i in range(len(keys))]);power=ndimage.gaussian_filter(power,(0,.45,.6));total=power.sum(0)
    residual=np.maximum(obs-total,0)+.12*np.maximum(obs,total)+1e-14
    estimates=np.empty((len(keys),F,T,2),dtype=np.complex64)
    for a in range(0,T,96):
        b=min(T,a+96);R=power[:,:,a:b,None,None]*C[:,:,None,:,:]
        S=R.sum(0)+residual[:,a:b,None,None]*np.eye(2)[None,None]/2
        white=np.linalg.solve(S,z[:,a:b,:,None])[...,0]
        estimates[:,:,a:b]=np.einsum('kftcd,ftd->kftc',R,white)
    out={k:np.zeros_like(x) for k in ROLES}
    for k,v in zip(keys,estimates):
        y=signal.istft(v.transpose(2,0,1),rate,nperseg=fft,noverlap=fft-hop)[1].T[:len(x)]
        if k in ROLES:out[k]=audio(y)
    return out
