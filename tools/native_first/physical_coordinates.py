"""Bounded proposals on existing native nonlinear/modulation controls.

No offline candidate audio, no new renderer. Existing rack topology, gate,
limiter, resource identity and unrelated slot settings remain unchanged.
"""
import copy
import json
import numpy as np


def variants(doc):
    """Yield independently editable, native-renderable physical coordinates.

    The caller's one tournament owns the budget and all selection. Only
    non-neutral nonlinear envelopes and the known Studio Chorus (type 49)
    are touched. No assumptions about other modulation parameter layouts.
    """
    for i,s in enumerate(doc['chain']):
        if not s['enabled'] or s['wet']<=0:
            continue
        if s['type']==49:
            p=np.asarray(s['params'],dtype=float)
            if p.shape!=(16,) or not np.isfinite(p).all() or np.any((p<0)|(p>1)):
                continue
            # Studio Chorus base delay, modulation depth and three square-law
            # rate coordinates. Change linked rates together, retain ratios.
            for label,ids,scale in [('depth-down',(1,),.8),('depth-up',(1,),1.2),
                                    ('rate-down',(3,4,5),np.sqrt(.8)),('rate-up',(3,4,5),np.sqrt(1.2)),
                                    ('base-down',(0,),.85),('base-up',(0,),1.15)]:
                d=copy.deepcopy(doc);q=d['chain'][i]['params']
                for j in ids:q[j]=float(np.clip(p[j]*scale,0,1))
                if q!=s['params']:yield f'slot-{i}-chorus-{label}',d
        if s['type']!=59 or s['wet']!=1.:
            continue
        try:
            st=json.loads(s['nativeMatchState']);nodes=st['recipe']['nodes']
        except (ValueError,TypeError,KeyError):
            continue
        if st.get('schema') not in ('skell.native-vocal-cascade.v1','skell.native-vocal-cascade.v4','skell.native-vocal-cascade.v6'):
            continue
        for j,n in enumerate(nodes):
            if n.get('kind')!='envelope':continue
            slope=n.get('slope',0.);th=n.get('threshold',0.)
            if not (np.isfinite(slope) and np.isfinite(th) and .005<abs(slope)<=.65 and 1e-7<=th<=8):continue
            # Preserve slope sign and avoid changing peak/limiter controls.
            for axis,scale in [('threshold',.8),('threshold',1.25),('slope',.8),('slope',1.2)]:
                d=copy.deepcopy(doc);q=copy.deepcopy(st);node=q['recipe']['nodes'][j]
                node[axis]=float(np.clip(node[axis]*scale,1e-7,8.) if axis=='threshold' else np.clip(node[axis]*scale,-.65,.5))
                if node==n:continue
                d['chain'][i]['nativeMatchState']=json.dumps(q,separators=(',',':'),allow_nan=False)
                yield f'slot-{i}-node-{j}-{axis}-{scale:g}',d
