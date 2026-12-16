"""Training-only stationary native M/S proposal with chronological robustness.

Fit measured spectral powers in multiple regions; no proxy PCM is rendered,
no holdout is accepted, and all proposed coefficients require native scoring.
"""
import numpy as np
from scipy import signal, optimize
from spectral_balance import BANDS
RATE=44100

def multiview_response(candidate, reference, strength=1., max_db=12.):
    y,t=map(np.asarray,(candidate,reference))
    if (y.shape!=t.shape or y.ndim!=2 or y.shape[1]!=2 or not 2*RATE<=len(y)<=30*RATE
        or any(np.iscomplexobj(v) or not np.isfinite(v).all() or np.mean(v.astype(float)**2)<1e-14 for v in (y,t))
        or not np.isfinite(strength) or not 0<=strength<=1 or not np.isfinite(max_db) or not 0<max_db<=12):
        raise ValueError('invalid multiview evidence')
    def ms(v):
        v=v.astype(float);return np.column_stack((v.mean(1),(v[:,0]-v[:,1])*.5))
    y,t=map(ms,(y,t));f=np.fft.rfftfreq(4096,1/RATE);centers=np.sqrt(BANDS[:,0]*BANDS[:,1]);logc=np.log(centers)
    def design(f):return np.column_stack([np.interp(np.log(np.maximum(f,20.)),logc,np.eye(7)[i]) for i in range(7)])
    D=design(f);m=((f[None,:]>=BANDS[:,0,None])&(f[None,:]<BANDS[:,1,None])).astype(float)
    cut=2*len(y)//3;folds=[]
    for a,b,w in ((0,len(y),.5),(0,cut,.25),(cut,len(y),.25)):
        p,q=[signal.welch(v[a:b],fs=RATE,nperseg=4096,axis=0)[1]*(f[1]-f[0]) for v in (y,t)]
        if min(p.sum(),q.sum())<1e-12:continue
        # Welch energy normalization is the proposal approximation. Preserve
        # the actual width of the rendered candidate in canonical qualification.
        floor=max(q.sum()*1e-8,1e-14)
        bw=10*np.log10(np.maximum(m@q.sum(1),floor)/q.sum());width=max(-40.,10*np.log10(max(q[:,1].sum(),floor)/max(q[:,0].sum(),floor)))
        # Avoid trying to generate a nonexistent side channel. Unsupported
        # spectral bins are excluded from the M/S shape objective.
        a0=m@p;b0=m@q;valid=(a0>max(p.sum()*1e-6,1e-14))&(b0>floor)
        shape=10*np.log10(np.maximum(b0,floor)/q.sum())
        folds.append((w,p,bw,width,shape,valid))
    if not folds:raise ValueError('no active spectral views')
    def loss(v):
        z=v.reshape(7,2);rows=[]
        for w,p,bw,width,shape,valid in folds:
            q=p*10**((D@z)/10);total=max(q.sum(),1e-14);band=10*np.log10(np.maximum(m@q.sum(1),total*1e-8)/total);width2=max(-40.,10*np.log10(max(q[:,1].sum(),1e-14)/max(q[:,0].sum(),1e-14)))
            sh=10*np.log10(np.maximum(m@q,total*1e-8)/total)
            rows.extend(np.sqrt(w)*np.r_[band-bw,.8*(width2-width),.42*(sh-shape)[valid]])
        return np.r_[rows,.08*z.ravel(),.15*np.diff(z,n=2,axis=0).ravel(),.06*(z[:,0]-z[:,1])]
    z=optimize.least_squares(loss,np.zeros(14),bounds=(-max_db,max_db),loss='soft_l1',f_scale=.5,max_nfev=30).x.reshape(7,2)*strength
    grid=design(np.fft.rfftfreq(8192,1/RATE))
    def fir(v):
        cep=np.fft.irfft((grid@v)*np.log(10)/20);c=np.zeros_like(cep);c[0]=cep[0];c[1:4096]=2*cep[1:4096];c[4096]=cep[4096];h=np.fft.irfft(np.exp(np.fft.rfft(c)))[:1025];h[-128:]*=np.cos(np.linspace(0,np.pi/2,128))**2;return h
    mid,side=map(fir,z.T);return np.column_stack((mid,mid,side,-side))
