"""Train-only balanced spectral regression for native historical bases.
No render or reference use outside the caller's training interval.
"""
import numpy as np
from scipy import signal


def balanced_fit(x,t,kind,taps,reg,weight=.5):
    if np.iscomplexobj(x) or np.iscomplexobj(t):
        raise ValueError('complex PCM is not supported')
    x,t=(np.asarray(v,dtype=np.float32) for v in (x,t))
    if x.shape!=t.shape or x.ndim!=2 or x.shape[1]!=2 or not 44100<=len(x)<=44100*30 or not all(np.isfinite(v).all() for v in (x,t)) or min(np.mean(x*x),np.mean(t*t))<1e-14:
        raise ValueError('finite aligned stereo training required')
    if type(kind) is not int or kind not in (0,1,2,3,4) or type(taps) is not int or taps not in (513,1025,4097,8193,16385) or type(reg) not in (int,float) or not .001<=reg<=.2 or type(weight) not in (int,float) or not 0<=weight<=1:
        raise ValueError('invalid model options')
    m=x.mean(1)
    if kind==0:b=np.column_stack((m,(x[:,0]-x[:,1])*.5))
    else:
        p=m.astype(float)**2 if kind>=3 else np.mean(x.astype(float)**2,axis=1)
        a,g,v,w=[np.sqrt(np.maximum(signal.lfilter([q],[1,q-1],p),1e-12)) for q in [-np.expm1(-1000/(44100*ms)) for ms in (3,85 if kind>=3 else 90,85,350)]]
        g=np.clip(np.maximum(a,g)/.063,.03,30)
        b=np.column_stack((m,m*(np.clip(g**-.5,.2,4)-1),m*(np.clip(g**-.85,.1,6)-1)))
        if kind in (2,4):b=np.column_stack((b,m*(np.clip(a/(v+1e-6),.2,4)-1),m*(np.clip(v/(w+1e-6),.2,4)-1),m*np.abs(m)/(.08+np.abs(m))))
    n=2048 if taps<=1025 else 8192 if taps<=4097 else 32768
    hop=n//4
    def stft(a):return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,n,axis=0)[::hop].transpose(0,2,1)*np.hanning(n)[None,:,None],axis=1)
    X,Y=stft(b),stft(t)
    e=np.mean(np.abs(X[:,:,0])**2,axis=1);active=e>max(np.max(e)*1e-5,1e-12)
    if not active.any():raise ValueError('inactive training')
    w=np.clip((np.median(e[active])/np.maximum(e,1e-12))**weight,.15,6.);w[~active]=.05
    X*=np.sqrt(w)[:,None,None];Y*=np.sqrt(w)[:,None,None]
    cov=np.einsum('nfi,nfj->fij',X.conj(),X,optimize=True);cross=np.einsum('nfi,nfj->fij',X.conj(),Y,optimize=True)
    diag=np.maximum(np.diagonal(cov,axis1=1,axis2=2).real,0);floor=np.maximum(np.percentile(diag,75,axis=0)*.015,1e-10)
    h=np.linalg.solve(cov+reg*(diag+floor)[:,:,None]*np.eye(b.shape[1])[None],cross)
    h*=np.minimum(1,8/np.maximum(abs(h),1e-12));z=np.fft.irfft(h,n=n,axis=0);z=np.concatenate([z[-128:],z[:taps-128]],axis=0)
    z[:128]*=np.sin(np.linspace(0,np.pi/2,128))[:,None,None]**2;tail=min(512,(taps-128)//4);z[-tail:]*=np.cos(np.linspace(0,np.pi/2,tail))[:,None,None]**2
    z*=min(1.,120/max(np.sum(abs(z),axis=(0,1))))
    return z.reshape(taps,-1)
