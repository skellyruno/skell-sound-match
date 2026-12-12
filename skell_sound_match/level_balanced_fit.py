"""Level-balanced native vocal FIR research fit (44.1 kHz, training only).

Caller must verify paired audio identity and alignment, reserve validation data,
and qualify with the native processor. No render or automatic promotion here.
Kind 4 coefficients are exploratory: the pinned native preset importer may
reject that standalone recipe. Coefficients are tap/basis/output order.
"""
import numpy as np
import scipy.signal as sig
import scipy.ndimage as nd
SR=44100

def basis(x,kind):
 mid=x.mean(axis=1).astype(float);side=(x[:,0]-x[:,1]).astype(float)*.5
 if kind==0:return np.column_stack([mid,side])
 p=mid**2 if kind==4 else np.mean(x.astype(float)**2,axis=1);e=[]
 for ms in (3,85 if kind==4 else 90,85,350):
  a=-np.expm1(-1000/(SR*ms));e.append(sig.lfilter([a],[1,a-1],p))
 g=np.clip(np.sqrt(np.maximum(np.maximum(e[0],e[1]),1e-12))/.063,.03,30);a,v,w=[np.sqrt(np.maximum(e[i],1e-12)) for i in (0,2,3)]
 return np.column_stack([mid,mid*(np.clip(g**-.5,.2,4)-1),mid*(np.clip(g**-.85,.1,6)-1),mid*(np.clip(a/(v+1e-6),.2,4)-1),mid*(np.clip(v/(w+1e-6),.2,4)-1),mid*abs(mid)/(.08+abs(mid))])
def fit(x,y,kind,n,ridge):
 if kind not in (0,2,4) or type(kind) is not int or type(n) is not int or not 256<=n<=8192 or not isinstance(ridge,(float,int)) or isinstance(ridge,bool) or not np.isfinite(ridge) or not 0<ridge<=1:raise ValueError("Invalid model configuration")
 x=np.asarray(x);y=np.asarray(y)
 if x.shape!=y.shape or x.ndim!=2 or x.shape[1]!=2 or len(x)<10240 or not np.isfinite(x).all() or not np.isfinite(y).all() or np.mean(x.astype(float)**2)<1e-14 or np.mean(y.astype(float)**2)<1e-14:raise ValueError("Expected finite, active, aligned stereo training audio")
 b=basis(x,kind);N=8192;win=np.sqrt(np.hanning(N));scale=np.maximum(np.sqrt(np.mean(b*b,axis=0)),1e-7);b/=scale
 starts=list(range(0,len(b)-N+1,N//4));assert len(starts)>=2
 X=np.array([np.fft.rfft(b[i:i+N]*win[:,None],axis=0) for i in starts]);Y=np.array([np.fft.rfft(y[i:i+N]*win[:,None],axis=0) for i in starts]);energy=np.array([np.mean(x[i:i+N].astype(float)**2) for i in starts]);w=np.clip((np.maximum(np.maximum(energy,np.percentile(energy,70)*.025),1e-30)/max(np.percentile(energy,70),1e-12))**-.65,.3,12.)
 xx=np.einsum('n,nfb,nfc->fbc',w,X.conj(),X);xy=np.einsum('n,nfb,nfc->fbc',w,X.conj(),Y);xx=nd.gaussian_filter1d(xx,1.5,axis=0);xy=nd.gaussian_filter1d(xy,1.5,axis=0);power=np.trace(xx,axis1=1,axis2=2).real;reg=ridge*np.maximum(power,np.percentile(power,85)*.003)+1e-8;xx+=reg[:,None,None]*np.eye(b.shape[1])[None,:,:]
 h=np.fft.irfft(np.linalg.solve(xx,xy),n=N,axis=0)/scale[None,:,None];lead=128;h=np.concatenate([h[-lead:],h[:n-lead]],axis=0);h[:24]*=np.linspace(0,1,24)[:,None,None];h[-min(256,n//4):]*=np.linspace(1,0,min(256,n//4))[:,None,None]
 divisor=max(1,np.max(np.abs(h))/15,np.max(np.abs(h).sum(axis=(0,1)))/118);h/=divisor;return h.astype('<f4'),float(20*np.log10(divisor))
