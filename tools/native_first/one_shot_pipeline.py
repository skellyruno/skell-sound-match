"""Bounded cold-start native matching proposal search, no retained preset input.

render_train must import the exact supplied package into the pinned native
processor, then return aligned training PCM only. The caller owns provenance,
chronological split, whole-file/independent qualification and safe publication.
"""
import base64
import copy
import hashlib
import json
import numpy as np
import pyloudnorm as ln
from native_package_io import encode, decode
from robust_fit import balanced_fit
from band_fit17 import propose_band
from window_dynamics import fit_window_curve
from broad_style_eq import broad_eq

RATE=44100

def neutral(gate=False):
    return dict(schemaVersion=2,name='Automatic native match',author='Skelly',bank='Research',activeSlotCount=10,globals=dict(mode=1,inputDb=0.,outputDb=0.,mix=1.,macros=[.5]*8,micGateOn=bool(gate),stereoSeparation=0),chain=[dict(slotId=i,type=0,enabled=False,wet=1.,params=[.5]*16) for i in range(16)])

def append_native(doc,mat,kind=0,lead=0,node=None):
    z=copy.deepcopy(doc);slots=z['chain'];i=max((i for i,s in enumerate(slots) if s['enabled']),default=-1)+1
    if i>=16 or slots[i]['enabled'] or slots[i]['type']!=0:raise ValueError('no vacant final slot')
    mat=np.asarray(mat,dtype='<f4');cols=4 if kind==0 else 6 if kind in (1,3) else 12
    if kind not in (0,1,2,3,4) or mat.ndim!=2 or mat.shape[1]!=cols or not 1<=len(mat)<=16512 or not 0<=lead<=min(128,len(mat)-1) or not np.isfinite(mat).all() or np.max(abs(mat))>16 or np.max(np.sum(abs(mat.reshape(len(mat),-1,2)),axis=(0,1)))>128:raise ValueError('invalid bounded native coefficients')
    root=dict(kind=kind,lead=lead,taps=len(mat),rate=RATE,coefficients_f32le=base64.b64encode(mat.tobytes()).decode('ascii'),output_db=0.,side_db=0.,slope=0.,threshold=-25.,limit_db=0.,release_ms=25.,finish=dict(post_enabled=False,pre_eq=[],post_eq=[],weights=[0.]*13,strength=0.,side_db=0.,clip=0.,output_db=0.,limit_db=0.,release_ms=25.))
    # A neutral envelope node keeps the existing native cascade schema valid.
    if node is None:node=dict(kind='envelope',a=0,trim_db=0.,limit_db=0.,smooth_ms=5.,weights=[0.]*12,strength=0.,eq=[0.]*7,side_db=0.,threshold=1.,slope=0.)
    state=dict(schema='skell.native-vocal-cascade.v1',recipe=dict(root=root,nodes=[node]));slots[i]=dict(type=59,enabled=True,wet=1.,params=[.5]*16,nativeMatchState=json.dumps(state,separators=(',',':'),allow_nan=False),slotId=i);z['activeSlotCount']=max(z['activeSlotCount'],i+1)
    return z

def band_node(coef,ms,strength):
    return dict(kind='band',a=0,trim_db=0.,limit_db=0.,mid_side=False,strength=strength,smooth_ms=12.,ms=ms,coefficients=coef,side_db=0.,threshold=1.,slope=0.)

def curve_node(knots,values,ms):
    return dict(kind='curve',a=0,trim_db=0.,limit_db=0.,ms=ms,knots=knots,values=values,eq=[0.]*7,side_db=0.,threshold=1.,ratio=1.)

def search(target,render_train,metric):
    """Run one fixed, train-only search; no prior models, no whole-reference input.

    Returns immutable exact native bytes and a receipt. `metric` returns the
    unchanged canonical aligned sound score dict. No production approval.
    """
    t=np.asarray(target)
    if t.ndim!=2 or t.shape[1]!=2 or not 2*RATE<=len(t)<=30*RATE or np.iscomplexobj(t) or not np.isfinite(t).all() or np.mean(t.astype(float)**2)<1e-14:raise ValueError('finite active aligned stereo training target required')
    meter=ln.Meter(RATE);tl=float(meter.integrated_loudness(t));cut=2*len(t)//3;rows=[];seen=set();best=None
    if not np.isfinite(tl):raise ValueError('undefined reference loudness')
    def render(raw):
        y=np.asarray(render_train(raw))
        if y.shape!=t.shape or np.iscomplexobj(y) or not np.isfinite(y).all():raise ValueError('invalid native render geometry')
        return y
    def ev(label,doc):
        nonlocal best
        raw=encode(doc);sha=hashlib.sha256(raw).hexdigest()
        if sha in seen:return
        seen.add(sha);y=render(raw);lu=float(meter.integrated_loudness(y)-tl)
        if not np.isfinite(lu):raise ValueError('undefined candidate loudness')
        all_=metric(t,y);first=metric(t[:cut],y[:cut]);last=metric(t[cut:],y[cut:]);vals=[all_['score'],first['score'],last['score']]
        if not all(np.isfinite(vals)):raise ValueError('nonfinite metric')
        rank=.65*vals[0]+.35*max(vals[1:]);row=dict(label=label,sha256=sha,score=vals[0],first=vals[1],last=vals[2],rank=rank,lu=lu);rows.append(row)
        if best is None or rank<best[0]-.005:best=(rank,label,copy.deepcopy(doc),y.copy())
    for gate in (False,True):
        doc=neutral(gate);dry=render(encode(doc))
        for kind,taps,reg,weight in ((0,1025,.012,.45),(3,1025,.012,.55),(4,4097,.02,.55),(2,8193,.035,.35)):
            try:ev(f'root-{kind}-{taps}-{gate}',append_native(doc,balanced_fit(dry,t,kind,taps,reg,weight),kind,128))
            except (ValueError,np.linalg.LinAlgError,RuntimeError) as exc:rows.append(dict(label=f'root-{kind}-{taps}-{gate}',error=str(exc)[:160]))
    if best is None:raise RuntimeError('no valid native root model')
    identity=np.array([[1.,1.,1.,-1.]])
    _,_,anchor,y=best
    for strength in (.6,1.):
        try:ev(f'tone-{strength}',append_native(anchor,broad_eq(y,t,strength)))
        except (ValueError,RuntimeError) as exc:rows.append(dict(label=f'tone-{strength}',error=str(exc)[:160]))
    _,_,anchor,y=best;g=anchor['globals']['outputDb']
    for ms in (10.,35.):
        try:ev(f'band-{ms}',append_native(anchor,identity,node=band_node(propose_band(y,t,g,ms),ms,.8)))
        except (ValueError,RuntimeError) as exc:rows.append(dict(label=f'band-{ms}',error=str(exc)[:160]))
    _,_,anchor,y=best;g=anchor['globals']['outputDb']
    for ms in (5.,25.,100.):
        try:
            knots,values=fit_window_curve(y,t,g,ms);ev(f'curve-{ms}',append_native(anchor,identity,node=curve_node(knots,values,ms)))
        except (ValueError,RuntimeError) as exc:rows.append(dict(label=f'curve-{ms}',error=str(exc)[:160]))
    _,selected,doc,y=best;doc['globals']['outputDb']=float(np.clip(doc['globals']['outputDb']-(float(meter.integrated_loudness(y))-tl),-24,24));raw=encode(doc);calibrated=render(raw)
    return raw,dict(scope='cold-start training-only research, no retained preset input',rows=rows,selected=selected,selected_sha256=hashlib.sha256(raw).hexdigest(),train=metric(t,calibrated),train_lu=float(meter.integrated_loudness(calibrated)-tl),promotion=False,independent=False)
