"""Training-only native cascade rebalancing, preserving rack and FIR topology."""
import copy,json
import numpy as np
SCHEMAS={'skell.native-vocal-cascade.v1','skell.native-vocal-cascade.v4'}
def _nodes(doc):
    for i,s in enumerate(doc['chain']):
        if not s['enabled'] or s['type']!=59 or s['wet']!=1.:continue
        st=json.loads(s['nativeMatchState'])
        if st.get('schema') not in SCHEMAS:continue
        for j,n in enumerate(st['recipe']['nodes']):
            key={'curve':'values','envelope':'weights','band':'coefficients'}.get(n.get('kind'))
            if key is None:continue
            a=np.asarray(n[key],dtype=float);strength=float(n.get('strength',1.))
            if not a.size or not np.isfinite(a).all() or not np.isfinite(strength):raise ValueError('invalid dynamics node')
            magnitude=float(np.sqrt(np.mean(a*a)))*strength
            if magnitude>.05:yield i,j,key,magnitude
def _scaled(doc,selected,factor):
    d=copy.deepcopy(doc)
    for i,j,key,_ in selected:
        s=d['chain'][i];st=json.loads(s['nativeMatchState']);n=st['recipe']['nodes'][j]
        n[key]=(np.asarray(n[key],dtype=float)*factor).tolist()
        s['nativeMatchState']=json.dumps(st,separators=(',',':'),allow_nan=False)
    return d
def rebalance_variants(doc):
    nodes=list(_nodes(doc))
    if not nodes:return
    for factor in (.5,.75,.9):yield f'cascade-shrink-{factor}',_scaled(doc,nodes,factor)
    for i,j,key,mag in sorted(nodes,key=lambda n:(-n[3],n[0],n[1]))[:3]:
        for factor in (0.,.5):yield f'slot-{i}-node-{j}-shrink-{factor}',_scaled(doc,[(i,j,key,mag)],factor)
