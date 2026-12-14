"""Reversible native nonlinear root coordinate proposals; no renderer here."""
import base64,copy,json
import numpy as np


def root_variants(doc):
    """Scale existing nonlinear basis groups, preserving all other rack state."""
    chain=doc['chain'];active=[(i,s) for i,s in enumerate(chain) if s['enabled']]
    if not active:return
    i,s=active[0]
    if s['type']!=59 or s['wet']!=1.:return
    st=json.loads(s['nativeMatchState']);r=st['recipe']['root'];kind=r['kind'];taps=r['taps']
    if kind not in (1,2,3,4) or type(taps) is not int or not 1<=taps<=16512:return
    n=3 if kind in (1,3) else 6
    mat=np.frombuffer(base64.b64decode(r['coefficients_f32le'],validate=True),dtype='<f4').reshape(taps,n,2)
    if not np.isfinite(mat).all() or np.max(abs(mat))>16 or np.max(np.sum(abs(mat),axis=(0,1)))>128:return
    groups=[('compression',slice(1,3))]
    if n==6:groups += [('temporal',slice(3,5)),('harmonic',slice(5,6))]
    for label,sl in groups:
        if not np.any(mat[:,sl]):continue
        for scale in (.9,1.1):
            q=mat.copy();q[:,sl]*=scale
            if np.max(abs(q))>16 or np.max(np.sum(abs(q),axis=(0,1)))>128:continue
            d=copy.deepcopy(doc);ss=json.loads(d['chain'][i]['nativeMatchState']);ss['recipe']['root']['coefficients_f32le']=base64.b64encode(q.tobytes()).decode('ascii');d['chain'][i]['nativeMatchState']=json.dumps(ss,separators=(',',':'),allow_nan=False)
            if d!=doc:yield label+'-'+str(scale),d
