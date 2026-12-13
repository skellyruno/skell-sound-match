"""Training-only native envelope and spectral proposals; no renderer."""
import numpy as np
from scipy import signal, ndimage, optimize


def _pair(candidate, reference):
    y,t=(np.asarray(v,dtype=np.float64) for v in (candidate,reference))
    if y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or len(y)<44100 or not (np.isfinite(y).all() and np.isfinite(t).all()):
        raise ValueError('expected finite aligned 44.1 kHz stereo')
    if min(np.mean(y*y),np.mean(t*t))<1e-14:raise ValueError('insufficient signal')
    return y,t


def propose_shape(candidate,reference,strength=1.):
    y,t=_pair(candidate,reference)
    if not 0<strength<=1:raise ValueError('invalid strength')
    t=t*np.sqrt(np.mean(y*y)/np.mean(t*t))
    def ms(v):return np.column_stack(((v[:,0]+v[:,1])*.5,(v[:,0]-v[:,1])*.5))
    f,p=signal.welch(ms(y),44100,nperseg=4096,axis=0);_,q=signal.welch(ms(t),44100,nperseg=4096,axis=0)
    floor=max(p.max(),q.max())*1e-7;db=10*np.log10((q+floor)/(p+floor));grid=np.geomspace(40,20000,128);h=[]
    for i in range(2):
        vals=ndimage.gaussian_filter1d(np.interp(np.log(grid),np.log(f[1:]),db[1:,i]),1.5)
        if max(p[:,i].sum(),q[:,i].sum())<max(p.sum(),q.sum())*1e-5:vals[:]=0
        vals=np.clip(vals,-8,8)*strength
        h.append(signal.firwin2(257,np.r_[0,grid,22050]/22050,10**(np.r_[vals[0],vals,0]/20)))
    return np.column_stack((h[0],h[0],h[1],-h[1]))


def propose_envelope(candidate,reference,global_db):
    y,t=_pair(candidate,reference)
    if not np.isfinite(global_db) or not -24<=global_db<=24:raise ValueError('invalid gain')
    py,pt=(np.mean(v*v,axis=1) for v in (y,t));p=py*10**(-global_db/10)
    def env(p,ms):
        a=-np.expm1(-1000/(44100*ms));return 10*np.log10(np.maximum(signal.lfilter([a],[1,a-1],p),1e-12))
    v=np.column_stack([env(p,ms) for ms in (2,10,25,80,250)])[::441];z=np.clip((v[:,2]+30)/20,-3,2)
    a=np.column_stack([z,np.clip((v[:,0]-v[:,2])/12,-3,3),np.clip((v[:,1]-v[:,3])/12,-3,3),np.clip((v[:,2]-v[:,4])/12,-3,3),np.maximum(0,z),np.minimum(0,z)**2])
    e=env(pt,25)[::441]-env(py,25)[::441]-10*np.log10(pt.mean()/py.mean())
    good=(v[:,2]>max(-95,np.percentile(v[:,2],95)-65)) & (np.arange(len(v))>=5)
    if good.sum()<30:raise ValueError('insufficient envelope coverage')
    a,e=a[good],np.clip(e[good],-10,10);w=np.ones(len(e))
    for _ in range(3):
        coef=optimize.lsq_linear(np.vstack((a*w[:,None],np.eye(6)*3)),np.r_[e*w,np.zeros(6)],bounds=(-4,4)).x
        w=np.sqrt(np.minimum(1,3/np.maximum(abs(e-a@coef),1e-6)))
    return coef.tolist()
