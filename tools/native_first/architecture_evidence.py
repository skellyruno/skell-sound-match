"""Training-only native architecture proposals; not isolated wet stems."""
import copy
import numpy as np
from scipy import signal
from pitch_evidence import pitch_evidence
from one_shot_pipeline import neutral
RATE=44100

def evidence(dry,target):
    x,t=map(np.asarray,(dry,target))
    if x.shape!=t.shape or x.ndim!=2 or x.shape[1]!=2 or not 2*RATE<=len(x)<=30*RATE or any(np.iscomplexobj(v) or not np.isfinite(v).all() or np.mean(v.astype(float)**2)<1e-14 for v in (x,t)):raise ValueError('invalid aligned training pair')
    n=882
    def energy(v):
        v=v[:len(v)//n*n].astype(float).reshape(-1,n,2)
        return np.column_stack((np.mean(v.mean(2)**2,1),np.mean(((v[:,:,0]-v[:,:,1])*.5)**2,1)))
    X,T=map(energy,(x,t));db=lambda v:10*np.log10(np.maximum(v,1e-14));dx,dt=db(X.sum(1)),db(T.sum(1));supported=dx[dx>max(-90.,float(dx.max())-55.)]
    if len(supported)<25:raise ValueError('insufficient active source duration')
    anchor=float(np.percentile(supported,90));active=dx>max(-90.,anchor-18)
    if active.sum()<25:raise ValueError('insufficient active frames')
    qx,qt=(np.percentile(v[active],[20,50,80]) for v in (dx,dt));slope=float(np.clip((qt[2]-qt[0])/max(qx[2]-qx[0],2.),.2,2.))
    quiet=dx<anchor-30;past=signal.lfilter(np.ones(25),[1.],active.astype(float))>0;tail=quiet&past;count=int(tail.sum())
    excess=float(np.median(dt[tail]-np.median(dt[active])-(dx[tail]-np.median(dx[active])))) if count>=8 else 0.
    width=lambda v:float(max(-60.,10*np.log10(max(v[:,1].sum(),1e-14)/max(v[:,0].sum(),1e-14))))
    wdiff=width(T)-width(X)
    f,p=signal.welch(x.mean(1),RATE,nperseg=2048);_,q=signal.welch(t.mean(1),RATE,nperseg=2048)
    def balance(s):return float(10*np.log10(max(s[(f>=3500)&(f<10000)].sum(),1e-14)/max(s[(f>=350)&(f<2000)].sum(),1e-14)))
    return dict(pitch=pitch_evidence(x,t),active_frames=int(active.sum()),tail_frames=count,tail_excess_db=excess,width_delta_db=wdiff,target_width_db=width(T),compression_slope=slope,active_input_db=float(qx[1]),high_mid_delta_db=balance(q)-balance(p),wet_evidence=bool(count>=8 and excess>8),wide_evidence=bool(wdiff>10 and width(T)>-35))

def add(doc,kind,params,wet=1.):
    if kind not in (5,13,18,19,20,30) or not 0<=wet<=1 or len(params)!=4 or any(not np.isfinite(p) or not 0<=p<=1 for p in params):raise ValueError('invalid native slot')
    d=copy.deepcopy(doc);i=max((i for i,s in enumerate(d['chain']) if s['enabled']),default=-1)+1
    if i>=16 or d['chain'][i]['type']!=0:raise ValueError('occupied slot')
    d['chain'][i]=dict(slotId=i,type=kind,enabled=True,wet=float(wet),params=list(map(float,params))+[.5]*12);d['activeSlotCount']=max(d['activeSlotCount'],i+1);return d

def seeds(e):
    base=neutral(False);slope=e['compression_slope'];ratio=float(np.clip(1/max(slope,.2),1.2,6.));th=float(np.clip((e['active_input_db']+55)/53,0,1))
    direct=add(base,19,[th,(ratio-1)/11,.15,.2]) if slope<.85 else base
    room=lambda d,w:add(d,18,[.65,.6,.05,.35],w)
    chorus=lambda d:add(d,20,[.18,.25,.4,.6],.4)
    if e['pitch'] is not None:
        p=e['pitch']['semitones']
        for form in (0.,p*.5,p):
            d=add(direct,30,[.5+p/24,.5+form/24,1.,1.]);yield 'pitch-direct-'+str(form),d
            if e['wet_evidence'] or e['wide_evidence']:yield 'pitch-room-'+str(form),room(d,.65)
    else:
        yield 'direct',direct
        if e['wet_evidence'] or e['wide_evidence']:
            yield 'room',room(direct,.45)
            yield 'chorus',chorus(direct)
            yield 'chorus-room',room(chorus(direct),.65)
            yield 'room-chorus',chorus(room(direct,.65))
        if e['high_mid_delta_db']<-4:
            for cutoff in (.05,.2):yield 'dark-'+str(cutoff),add(direct,13,[.02,cutoff,.15,.15],.8)
        for drive in (.35,.65):
            d=add(direct,5,[drive,.5,.5,.5],.85);yield 'drive-'+str(drive),d
            if e['high_mid_delta_db']<-4:yield 'drive-dark-'+str(drive),add(d,13,[.02,.12,.15,.15],.8)
