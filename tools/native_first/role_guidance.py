"""Optional role-reference evidence for song preparation; no inferred singer identity.

Learn bounded dictionaries from separate, owner-labelled isolated clips. Return
role estimates and leave ambiguous energy unassigned. Never train on the
mixture's evaluation reference stems. This is not an automatic role classifier.
"""
import numpy as np
from scipy import signal, ndimage
from reference_preparation import RATE, ROLES, audio


def estimate_roles(vocal, rate, references):
    x=audio(vocal,minimum=RATE)
    if rate!=RATE or len(x)>30*RATE or not references or not set(references)<=set(ROLES):
        raise ValueError('bounded role-labelled reference clips required')
    fft=1024;hop=256
    def transform(a):return signal.stft(a.T,rate,nperseg=fft,noverlap=fft-hop)[2]
    def features(z):
        # Spectral power and left/right balance share a common feature dictionary.
        return np.concatenate((abs(z[0])**2,abs(z[1])**2),axis=0).astype('float64')
    z=transform(x);p=features(z);blocks=[];owners=[]
    for role in ROLES:
        if role not in references:continue
        a=audio(references[role],minimum=RATE)
        if len(a)>30*RATE:raise ValueError('role reference too long')
        b=features(transform(a));e=b.sum(0);keep=np.flatnonzero(e>max(e.max()*.01,1e-12))
        if len(keep)<12:raise ValueError('role reference has insufficient activity')
        i=keep[np.linspace(0,len(keep)-1,min(48,len(keep))).astype(int)]
        d=b[:,i];d/=np.maximum(d.sum(0),1e-14);blocks.append(d);owners.extend([role]*len(i))
    D=np.concatenate(blocks,axis=1);owners=np.asarray(owners)
    # Normalize feature leverage so loud vowels do not overwhelm consonants.
    scale=np.maximum(np.mean(D,axis=1),np.max(D)*1e-4)
    weights=1/np.sqrt(scale);A=D*weights[:,None];P=p*weights[:,None]
    h=np.broadcast_to(np.maximum(p.sum(0),1e-14)/D.shape[1],(D.shape[1],p.shape[1])).copy()
    rhs=A.T@P;gram=A.T@A
    for _ in range(36):h*=rhs/np.maximum(gram@h,1e-14)
    n=fft//2+1
    powers=[]
    for role in ROLES:
        m=owners==role;v=D[:,m]@h[m] if m.any() else np.zeros_like(p)
        powers.append(v[:n]+v[n:])
    powers=np.stack(powers);observed=p[:n]+p[n:]
    summed=powers.sum(0)
    fractions=powers/np.maximum(summed,1e-14)
    # Reject weakly explained or ambiguous bins; preserve them as unassigned.
    explained=np.clip(summed/np.maximum(observed,1e-14),0,1)
    dominance=fractions.max(0);reliability=explained*np.clip((dominance-.30)/.40,0,1)
    masks=ndimage.gaussian_filter(fractions*reliability[None,:,:],(0,.45,.6))
    out={}
    for role,m in zip(ROLES,masks):
        y=signal.istft(z*m[None,:,:],rate,nperseg=fft,noverlap=fft-hop)[1].T[:len(x)]
        out[role]=audio(y)
    return out
