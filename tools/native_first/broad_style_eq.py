"""Minimum-phase broad-band style EQ proposal; native rendering required."""
import numpy as np
from scipy import signal, ndimage
SR=44100

def broad_eq(y,t,strength):
    if np.iscomplexobj(y) or np.iscomplexobj(t):raise ValueError('complex audio')
    y,t=(np.asarray(v) for v in (y,t))
    if any(v.ndim!=2 or v.shape[1]!=2 or not 44100<=len(v)<=44100*30 or not np.isfinite(v).all() or np.mean(v.astype(float)**2)<1e-14 for v in (y,t)) or type(strength) not in (int,float) or not 0<=strength<=1:raise ValueError('invalid training clips or strength')
    # Fit integrated broad band energy instead of tracking the different singers' individual notes.
    ms=lambda v:np.column_stack([v.mean(1),(v[:,0]-v[:,1])*.5]);f,p=signal.welch(ms(y),SR,nperseg=4096,axis=0);_,q=signal.welch(ms(t),SR,nperseg=4096,axis=0)
    edges=np.geomspace(70,16000,13);center=np.sqrt(edges[:-1]*edges[1:]);grid=np.fft.rfftfreq(8192,1/SR);out=[]
    for i in range(2):
        P=np.array([p[(f>=a)&(f<b),i].sum() for a,b in zip(edges[:-1],edges[1:])]);Q=np.array([q[(f>=a)&(f<b),i].sum() for a,b in zip(edges[:-1],edges[1:])]);floor=max(P.sum(),Q.sum(),1e-20)*1e-7
        if i==1 and (P.sum()<p[:,0].sum()*1e-6 or Q.sum()<q[:,0].sum()*1e-6):v=np.zeros_like(grid)
        else:
            delta=10*np.log10((Q+floor)/(P+floor));delta-=np.median(delta);delta=ndimage.gaussian_filter1d(delta,.5);v=np.interp(np.log(np.maximum(grid,30)),np.log(center),np.clip(delta,-15,15))*strength
        logmag=v*np.log(10)/20;cep=np.fft.irfft(logmag,n=8192);cmin=np.zeros_like(cep);cmin[0]=cep[0];cmin[1:4096]=2*cep[1:4096];cmin[4096]=cep[4096];h=np.fft.irfft(np.exp(np.fft.rfft(cmin)))[:1025];h[-128:]*=np.cos(np.linspace(0,np.pi/2,128))**2;out.append(h)
    return np.column_stack((out[0],out[0],out[1],-out[1]))

