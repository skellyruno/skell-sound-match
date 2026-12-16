"""Bounded nonlinear basis calibration using actual native response probes.
The local response model proposes settings only; native rendering selects winners.
"""
import base64, copy, json
import numpy as np
from scipy import signal, optimize
from structural_ablation import _root
RATE=44100
GROUPS=((1,2),(3,4),(5,))

def scaled_groups(doc,slot,factors):
    f=np.asarray(factors,dtype=float)
    if f.shape!=(3,) or not np.isfinite(f).all() or np.any(abs(f-1)>.400001):raise ValueError('invalid factors')
    d=copy.deepcopy(doc);s=d['chain'][slot];found=_root(s)
    if found is None:raise ValueError('missing native root')
    st,r=found
    if r['kind'] not in (2,4):raise ValueError('unsupported basis')
    a=np.frombuffer(base64.b64decode(r['coefficients_f32le'],validate=True),dtype='<f4').reshape(int(r['taps']),6,2).copy()
    for g,k in zip(GROUPS,f):a[:,g,:]*=k
    if not 1<=len(a)<=16512 or not np.isfinite(a).all() or np.max(abs(a))>16 or np.max(np.sum(abs(a),axis=(0,1)))>128:raise ValueError('native bounds')
    r['coefficients_f32le']=base64.b64encode(a.tobytes()).decode('ascii');s['nativeMatchState']=json.dumps(st,separators=(',',':'),allow_nan=False)
    return d

def fit_tangent(y,t,probes,step=-.2):
    if len(probes)!=3 or not .05<=abs(step)<=.4 or any(np.iscomplexobj(v) for v in [y,t,*probes]):raise ValueError('invalid probes')
    y,t,*p=[np.asarray(v,dtype=np.float64) for v in [y,t,*probes]]
    if y.ndim!=2 or y.shape[1]!=2 or not RATE<=len(y)<=30*RATE or any(v.shape!=y.shape or not np.isfinite(v).all() for v in [y,t,*p]) or min(np.mean(y*y),np.mean(t*t))<1e-14:raise ValueError('invalid PCM')
    x=np.stack([y,*[(v-y)/step for v in p]],axis=-1)
    def moments(a):
        f,_,z=signal.stft(a,fs=RATE,nperseg=2048,noverlap=1024,axis=0)
        bands=[]
        for lo,hi in ((80,160),(160,350),(350,700),(700,1600),(1600,4000),(4000,8000),(8000,14000)):
            q=z[(f>=lo)&(f<hi)].transpose(0,1,3,2).reshape(-1,a.shape[-1]);bands.append((q.conj().T@q).real)
        q=np.lib.stride_tricks.sliding_window_view(a.mean(1),1102,axis=0)[::441].transpose(0,2,1)
        env=np.einsum('nki,nkj->nij',q,q,optimize=True)/1102
        flat=a.reshape(-1,a.shape[-1]);return np.asarray(bands),env,flat.T@flat/len(flat)
    B,E,G=moments(x);Bt,Et,Gt=moments(t[:,:,None]);tr=float(Gt[0,0]);db=lambda a:10*np.log10(np.maximum(a,1e-14));tb=db(Bt[:,0,0]/tr);te=db(np.maximum(Et[:,0,0]/tr,1e-8))
    def objective(d):
        w=np.r_[1.,d];g=max(float(w@G@w),1e-14)
        b=db(np.einsum('i,nij,j->n',w,B,w)/g);e=db(np.maximum(np.einsum('i,nij,j->n',w,E,w)/g,1e-8));err=abs(e-te);cut=2*len(err)//3
        return .42*np.mean(abs(b-tb))+.32*(.7*np.mean(err)+.3*max(np.mean(err[:cut]),np.mean(err[cut:])))+.05*np.sum(d*d)
    r=optimize.minimize(objective,np.zeros(3),method='Powell',bounds=[(-.4,.4)]*3,options={'maxfev':150,'xtol':.005,'ftol':1e-5})
    if not np.isfinite(r.x).all() or objective(r.x)>=objective(np.zeros(3))-.002:return None
    return 1+r.x

def refine_sensitivity(pool):
    from native_package_io import decode,encode
    if pool.budget-pool.calls<5:return
    q=pool.survivors[0];doc=decode(q.raw)
    i=next((i for i,s in enumerate(doc['chain']) if _root(s) is not None and _root(s)[1].get('kind') in (2,4)),None)
    if i is None:return
    start=pool.calls;before=q.rank;probes=[]
    try:
        for k in range(3):
            f=np.ones(3);f[k]-=.2
            c=pool.offer(q.label+f'+sensitivity-probe-{k}',encode(scaled_groups(doc,i,f)),q.lineage)
            if c is None:return
            probes.append(c.pcm)
        f=fit_tangent(q.pcm,pool.t,probes)
        if f is not None:
            for strength in (1.,.5):
                if pool.calls>=pool.budget-1:break
                pool.propose(q.label+f'+sensitivity-fit-{strength}',q.lineage,lambda:scaled_groups(doc,i,1+strength*(f-1)))
    except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:pool.rows.append(dict(label='native-sensitivity',error=str(e)[:180]))
    finally:pool.rounds.append(dict(name='native-sensitivity',before=before,after=pool.survivors[0].rank,renders=pool.calls-start))
