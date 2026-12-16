"""Append bounded native oversampled peak projection to a research challenger.

No DSP renderer here. V6 schema requires compatible Skell Preset/SkellCore.
Preserve the exact original package; never reorder or replace occupied slots.
"""
import base64
import json
import math
import struct
from numbers import Real

from native_package_io import decode, encode


def projected_variants(raw, correction_db):
    if not isinstance(correction_db, Real) or isinstance(correction_db, bool) or not math.isfinite(correction_db):
        raise ValueError('finite measured training correction required')
    original = decode(raw)
    g = original['globals']['outputDb']
    if type(g) not in (int, float) or not math.isfinite(g) or not -24 <= g <= 24:
        raise ValueError('invalid output trim')
    slots = original['chain']
    last = max((i for i,s in enumerate(slots) if s.get('enabled') is True), default=-1)
    # Do not silently move an existing bypassed or occupied module.
    i = last+1
    if i >= len(slots) or slots[i].get('type') != 0 or slots[i].get('enabled') is not False or any(slots[i].get(k) for k in ('nativeMatchState','nativeFlState','nativeDelayState')):
        return []
    if original['globals'].get('mix') != 1 or original['globals'].get('stereoSeparation',0) != 0:
        # The final projection cannot protect a downstream parallel dry mix or stereo transform.
        return []
    identity = base64.b64encode(struct.pack('<4f',1,1,1,-1)).decode('ascii')
    root = dict(kind=0,lead=0,taps=1,rate=44100,coefficients_f32le=identity,output_db=0.,side_db=0.,slope=0.,threshold=-25.,limit_db=0.,release_ms=25.,finish=dict(post_enabled=False,pre_eq=[],post_eq=[],weights=[0.]*13,strength=0.,side_db=0.,clip=0.,output_db=0.,limit_db=0.,release_ms=25.))
    variants = []
    for offset, ceiling, soft in ((0.,-1.5,0.),(.5,-2.,0.),(1.,-2.5,1.5)):
        trim = g+min(12.,max(-12.,float(correction_db)+offset))
        if not -48 <= trim <= 18:
            continue
        d = decode(raw)
        d['globals']['outputDb'] = 0.
        node = dict(kind='curve',a=0,trim_db=trim,limit_db=0.,ms=25,knots=[-105,-75,-60,-48,-36,-24,-12,0],values=[0,0,0,0,0,-soft*.1,-soft*.4,-soft],eq=[0.]*7,side_db=0.,threshold=1.,ratio=1.)
        state = dict(schema='skell.native-vocal-cascade.v6',recipe=dict(root=root,nodes=[node],peak_projection_db=ceiling))
        d['chain'][i] = dict(type=59,enabled=True,wet=1.,params=[.5]*16,nativeMatchState=json.dumps(state,separators=(',',':')),slotId=i)
        d['activeSlotCount'] = max(d['activeSlotCount'],i+1)
        variants.append(encode(d))
    return variants
