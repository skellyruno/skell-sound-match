"""Bounded M/S frequency-response proposal from measured training spectra.
Only proposes native FIR coefficients; actual candidate audio must be rendered by the native processor.
"""
import numpy as np
from scipy import signal, optimize
RATE=44100
BANDS=np.array([[80,160],[160,350],[350,700],[700,1600],[1600,4000],[4000,8000],[8000,14000]])

def proposal(candidate,reference,strength=1.,max_db=6.):
    if np.iscomplexobj(candidate) or np.iscomplexobj(reference):raise ValueError('complex audio')
    y,t=(np.asarray(v,dtype=np.float64) for v in (candidate,reference))
    if any(v.ndim!=2 or v.shape[1]!=2 or not RATE<=len(v)<=RATE*60 or not np.isfinite(v).all() or np.mean(v*v)<1e-14 for v in (y,t)) or not np.isfinite(strength) or not 0<=strength<=1 or not np.isfinite(max_db) or not 0<max_db<=12:raise ValueError('invalid audio or bounds')
    def spectra(a):
        ms=np.column_stack((a.mean(1),(a[:,0]-a[:,1])*.5));return signal.welch(ms,fs=RATE,nperseg=4096,axis=0)
    f,p=spectra(y);_,q=spectra(t);df=f[1]-f[0];p*=df;q*=df
    masks=((f[None,:]>=BANDS[:,0,None])&(f[None,:]<BANDS[:,1,None])).astype(float)
    # Same broadband power normalization as canonical metric. Welch is an approximation of RMS.
    def features(s):
        rms=max(s.sum(),1e-14);band=10*np.log10(np.maximum(masks@s.sum(1),1e-14)/rms);width=max(-40.,10*np.log10(max(s[:,1].sum(),1e-14)/max(s[:,0].sum(),1e-14)))
        return band,width
    target,tw=features(q);_,cw=features(p);centers=np.sqrt(BANDS[:,0]*BANDS[:,1]);logf=np.log(np.maximum(f,20.));D=np.column_stack([np.interp(logf,np.log(centers),np.eye(7)[i]) for i in range(7)])
    # Avoid manufacturing stereo from almost mono evidence; otherwise fit a bounded scalar side offset.
    side_enabled=cw>-39.9 and tw>-39.9
    def loss(v):
        db=D@v[:7];g=10**(db/10);s=p*g[:,None];s[:,1]*=10**((v[7] if side_enabled else 0.)/10);b,w=features(s)
        return np.r_[b-target,.65*(w-tw) if side_enabled else 0.,.07*v[:7],.10*np.diff(v[:7],n=2),.10*v[7]]
    z=optimize.least_squares(loss,np.zeros(8),bounds=(-max_db,max_db),loss='soft_l1',f_scale=.5,max_nfev=35).x*strength
    if not side_enabled:z[7]=0.
    grid=np.fft.rfftfreq(8192,1/RATE);v=np.interp(np.log(np.maximum(grid,20.)),np.log(centers),z[:7]);cep=np.fft.irfft(v*np.log(10)/20,n=8192);cmin=np.zeros_like(cep);cmin[0]=cep[0];cmin[1:4096]=2*cep[1:4096];cmin[4096]=cep[4096];h=np.fft.irfft(np.exp(np.fft.rfft(cmin)))[:1025];h[-128:]*=np.cos(np.linspace(0,np.pi/2,128))**2
    s=h*10**(z[7]/20)
    return np.column_stack((h,h,s,-s))
