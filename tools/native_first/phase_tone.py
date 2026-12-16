"""Native M/S spectral proposal from source-active and decay-phase evidence.

Neither phase mask is an isolated effect stem. No time-indexed data enters the
preset: a stationary minimum-phase M/S response is rendered by the native rack.
"""
import numpy as np
from scipy import signal
from spectral_balance import BANDS
RATE=44100

def phase_response(dry,candidate,target,strength=.65,max_db=6.):
    x,y,t=map(np.asarray,(dry,candidate,target))
    if x.shape!=y.shape or y.shape!=t.shape or x.ndim!=2 or x.shape[1]!=2 or not 2*RATE<=len(x)<=30*RATE or any(np.iscomplexobj(v) or not np.isfinite(v).all() or np.mean(v.astype(float)**2)<1e-14 for v in (x,y,t)) or not np.isfinite(strength) or not 0<=strength<=1 or not np.isfinite(max_db) or not 0<max_db<=12:raise ValueError('invalid phase evidence')
    n=2048;hop=1024;win=np.hanning(n)
    def powers(v):
        v=v.astype(float);ms=np.column_stack((v.mean(1),(v[:,0]-v[:,1])*.5));a=np.lib.stride_tricks.sliding_window_view(ms,n,axis=0)[::hop].transpose(0,2,1)
        return np.abs(np.fft.rfft(a*win[None,:,None],axis=1))**2
    X,Y,T=map(powers,(x,y,t));f=np.fft.rfftfreq(n,1/RATE);energy=X.sum((1,2));peak=float(energy.max());active=energy>peak*.015;quiet=energy<peak*.001;past=signal.lfilter(np.ones(18),[1.],active.astype(float))>0;tail=quiet&past
    if active.sum()<20:raise ValueError('insufficient source-active frames')
    # Match gain-normalized M/S band energy. One common normalization retains width.
    Y*=T.sum()/max(Y.sum(),1e-14)
    masks=((f[None,:]>=BANDS[:,0,None])&(f[None,:]<BANDS[:,1,None])).astype(float)
    centers=np.sqrt(BANDS[:,0]*BANDS[:,1]);folds=[]
    cut=2*len(X)//3
    for mask,w in ((active,.8),(tail,.2)):
        for sl in (slice(0,cut),slice(cut,None)):
            m=mask[sl]
            if m.sum()<10:continue
            a=masks@Y[sl][m].mean(0);b=masks@T[sl][m].mean(0)
            floor=max(1e-14,max(float(a.sum()),float(b.sum()))*1e-6)
            valid=(a>floor)&(b>floor)
            err=10*np.log10(np.maximum(b,floor)/np.maximum(a,floor))
            folds.append((w,valid,np.clip(err,-max_db,max_db)))
    if not folds:raise ValueError('insufficient supported folds')
    # Shrink inconsistent directions. Never fabricate a missing side channel.
    out=np.zeros((7,2))
    for b in range(7):
        for ch in range(2):
            vals=[(w,e[b,ch]) for w,v,e in folds if v[b,ch]]
            if len(vals)<2:continue
            ws,vs=map(np.asarray,zip(*vals));v=float(np.average(vs,weights=ws));agree=float(np.sum(ws[np.sign(vs)==np.sign(v)])/ws.sum());out[b,ch]=v*strength*max(0.,2*agree-1.)
    grid=np.fft.rfftfreq(8192,1/RATE)
    def fir(v):
        db=np.interp(np.log(np.maximum(grid,20.)),np.log(centers),v);c=np.fft.irfft(db*np.log(10)/20);h=np.zeros_like(c);h[0]=c[0];h[1:4096]=2*c[1:4096];h[4096]=c[4096];a=np.fft.irfft(np.exp(np.fft.rfft(h)))[:1025];a[-128:]*=np.cos(np.linspace(0,np.pi/2,128))**2;return a
    m,s=map(fir,out.T);return np.column_stack((m,m,s,-s))
