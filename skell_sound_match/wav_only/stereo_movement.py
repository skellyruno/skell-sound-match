"""Time-local stereo evidence and a frozen periodic-gain hypothesis.

Apparent interchannel lag is a correlation measurement, not an identified
delay effect: reflections, polarity and periodic inputs can be ambiguous.
The fit uses only supplied evidence; replay needs no target recording.
"""
import numpy as np
from scipy import signal

def track(x,rate=44100,window=2048,hop=441):
 if type(rate) is not int or not 32000<=rate<=192000 or type(window) is not int or window<32 or type(hop) is not int or not 1<=hop<=window:raise ValueError('invalid analysis geometry')
 x=np.asarray(x,dtype=float)
 if x.ndim!=2 or x.shape[1]!=2 or len(x)<window or not np.isfinite(x).all():raise ValueError('finite stereo required')
 rows=[];win=np.hanning(window);lag=min(round(rate*.002),window//4)
 for pos in range(0,len(x)-window+1,hop):
  z=x[pos:pos+window];r=np.sqrt(np.mean(z*z,axis=0)+1e-20);v=(z-z.mean(0))*win[:,None]
  c=signal.correlate(v[:,0],v[:,1],mode='full',method='fft')[window-1-lag:window+lag]
  k=int(np.argmax(abs(c)));d=0.
  if 0<k<len(c)-1:
   a,b,cc=abs(c[k-1:k+2]);den=a-2*b+cc
   if abs(den)>1e-20:d=float(np.clip(.5*(a-cc)/den,-.5,.5))
  confidence=abs(c[k])/max(np.sqrt(np.sum(v[:,0]**2)*np.sum(v[:,1]**2)),1e-20)
  if min(r)<1e-7:confidence=0.
  rows.append([(pos+window/2)/rate,20*np.log10(r[0]/r[1]),(k-lag+d)*1000/rate,min(1.,confidence),10*np.log10(np.mean(z*z)+1e-20)])
 return dict(zip(['time','ild_db','apparent_lag_ms','confidence','level_db'],np.array(rows).T))

def envelope(frames,model,rate=44100):
 if type(frames) is not int or frames<0 or type(rate) is not int or not 32000<=rate<=192000:raise ValueError('invalid replay geometry')
 c=np.asarray(model['coefficients'],dtype=float);hz=model['hz']
 if c.shape!=(9,) or not np.isfinite(c).all() or not np.isfinite(hz) or not .4<=hz<=12:raise ValueError('invalid periodic model')
 t=np.arange(frames)/rate;v=np.full(frames,c[0])
 for h in range(1,5):v+=c[2*h-1]*np.sin(2*np.pi*model['hz']*h*t)+c[2*h]*np.cos(2*np.pi*model['hz']*h*t)
 return 10**(np.clip(v,-18,18)/20)

def fit_gain(t,db,w):
 t,db,w=[np.asarray(v,dtype=float)for v in (t,db,w)]
 if t.ndim!=1 or t.shape!=db.shape or w.shape!=t.shape or len(t)<50 or not all(np.isfinite(v).all()for v in (t,db,w)) or np.any(w<0) or np.sum(w)<=0 or np.any(np.diff(t)<=0):raise ValueError('invalid evidence')
 rows=[]
 for hz in np.linspace(.4,12,233):
  A=np.column_stack([np.ones(len(t))]+[f(2*np.pi*hz*h*t)for h in range(1,5)for f in [np.sin,np.cos]])
  c=np.linalg.solve(A.T@(w[:,None]*A)+np.eye(9)*.02*w.sum(),A.T@(w*db))
  loss=float(np.sum(w*np.minimum((A@c-db)**2,36))/w.sum())
  rows.append(dict(hz=float(hz),coefficients=c.tolist(),loss=loss))
 return sorted(rows,key=lambda r:r['loss'])[:5]

