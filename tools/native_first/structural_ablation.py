"""Structural proposals for existing native cascades; no new DSP renderer.

Ablate whole identifiable native basis groups, or change serial order of
supported adjacent stages. Never modify gate, limiter or protected presets.
All hypotheses require exact native rendering in the existing tournament.
"""
import base64
import copy
import json
import numpy as np


def _root(slot):
    if not slot.get('enabled') or slot.get('type')!=59 or slot.get('wet')!=1:
        return None
    try:
        st=json.loads(slot['nativeMatchState']); r=st['recipe']['root']
    except (KeyError,TypeError,ValueError):return None
    if st.get('schema')!='skell.native-vocal-cascade.v1':return None
    return st,r


def _groups(kind):
    # Native basis semantics from RootEvidence.fit (kind 2/4: six basis lanes).
    if kind in (1,3):return [('level-dependent',(1,2))]
    if kind in (2,4):return [('level-dependent',(1,2)),('memory-dependent',(3,4)),('instantaneous-saturation',(5,)),('all-nonlinear',(1,2,3,4,5))]
    return []


def variants(doc):
    for i,s in enumerate(doc['chain']):
        found=_root(s)
        if found is None:continue
        st,r=found;groups=_groups(r.get('kind'))
        if not groups:continue
        try:
            n=int(r['taps']);raw=base64.b64decode(r['coefficients_f32le'],validate=True)
            a=np.frombuffer(raw,dtype='<f4').reshape(n,-1,2)
        except (KeyError,ValueError,TypeError):continue
        if n<1 or n>16512 or a.shape[1]!=(3 if r['kind'] in (1,3) else 6) or not np.isfinite(a).all():continue
        for label,lanes in groups:
            if not np.any(a[:,lanes,:]):continue
            d=copy.deepcopy(doc);q=copy.deepcopy(st);v=a.copy();v[:,lanes,:]=0
            q['recipe']['root']['coefficients_f32le']=base64.b64encode(v.astype('<f4').tobytes()).decode('ascii')
            d['chain'][i]['nativeMatchState']=json.dumps(q,separators=(',',':'),allow_nan=False)
            yield f'root-{i}-without-{label}',d
    # The initial native pitch module and reverb may be noncommutative.
    # Swap only the two entire known adjacent wet stages; never move a gate,
    # limiter, external plug-in or user automation identity in shipping state.
    for i,(a,b) in enumerate(zip(doc['chain'],doc['chain'][1:])):
        if not (a.get('enabled') and b.get('enabled')):continue
        if {a.get('type'),b.get('type')}!={18,30}:continue
        if not (0<a.get('wet',0)<=1 and 0<b.get('wet',0)<=1):continue
        d=copy.deepcopy(doc);d['chain'][i],d['chain'][i+1]=d['chain'][i+1],d['chain'][i]
        d['chain'][i]['slotId']=i;d['chain'][i+1]['slotId']=i+1
        yield f'pitch-room-order-{i}',d
