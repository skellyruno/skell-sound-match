"""Generate native sound-shape challengers without modifying the starting preset."""
import base64
import json
import numpy as np
from native_package_io import decode, encode
from sound_shape import propose_shape, propose_envelope


def package(raw, mat, weights):
    d=decode(raw);s=d['chain'];i=max((i for i,v in enumerate(s) if v['enabled']),default=-1)+1
    if i>=len(s) or s[i]['type']!=0 or s[i]['enabled'] or any(s[i].get(k) for k in ('nativeMatchState','nativeFlState','nativeDelayState')):
        raise ValueError('no empty final rack slot')
    mat=np.asarray(mat,dtype='<f4');weights=np.asarray(weights,dtype=float)
    if mat.shape not in ((1,4),(257,4)) or weights.shape!=(6,) or not np.isfinite(mat).all() or not np.isfinite(weights).all() or np.max(abs(weights))>4 or np.max(abs(mat))>16 or np.max(abs(mat).sum(axis=0))>64:
        raise ValueError('invalid bounded correction')
    root=dict(kind=0,lead=len(mat)//2,taps=len(mat),rate=44100,coefficients_f32le=base64.b64encode(mat.tobytes()).decode(),output_db=0.,side_db=0.,slope=0.,threshold=-25.,limit_db=0.,release_ms=25.,finish=dict(post_enabled=False,pre_eq=[],post_eq=[],weights=[0.]*13,strength=0.,side_db=0.,clip=0.,output_db=0.,limit_db=0.,release_ms=25.))
    node=dict(kind='envelope',a=0,trim_db=0.,limit_db=0.,smooth_ms=5.,weights=[0.]*6+weights.tolist(),strength=1.,eq=[0.]*7,side_db=0.,threshold=1.,slope=0.)
    state=dict(schema='skell.native-vocal-cascade.v1',recipe=dict(root=root,nodes=[node]));s[i]=dict(type=59,enabled=True,wet=1.,params=[.5]*16,nativeMatchState=json.dumps(state,separators=(',',':')),slotId=i);d['activeSlotCount']=max(d['activeSlotCount'],i+1)
    return encode(d)


def variants(raw,candidate_training,reference_training):
    d=decode(raw);g=d['globals']['outputDb'];weights=propose_envelope(candidate_training,reference_training,g);shape=propose_shape(candidate_training,reference_training)
    identity=np.array([[1,1,1,-1]])
    return [(label,package(raw,mat,coef)) for label,mat,coef in [('envelope',identity,weights),('shape',shape,[0.]*6),('joint',shape,weights),('gentle-joint',propose_shape(candidate_training,reference_training,.5),[v*.5 for v in weights])]]
