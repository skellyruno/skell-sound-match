"""Bounded native cascade proposals, without changing slot identities."""
import copy,json
import numpy as np
from one_shot_pipeline import append_native
IDENTITY=np.array([[1.,1.,1.,-1.]])

def _last(doc):
    slots=[s for s in doc['chain'] if s['enabled']]
    if not slots:raise ValueError('empty chain')
    s=slots[-1]
    if s['type']!=59 or s['wet']!=1.:raise ValueError('not a fully wet native final slot')
    st=json.loads(s['nativeMatchState']);r=st.get('recipe',{})
    if st['schema'] not in ('skell.native-vocal-cascade.v1','skell.native-vocal-cascade.v4') or not 1<=len(r.get('nodes',[]))<12 or r.get('post_wet') or r.get('postWet'):raise ValueError('ineligible cascade')
    return s,st,r

def _store(s,st):s['nativeMatchState']=json.dumps(st,separators=(',',':'),allow_nan=False)

def append_correction(doc,node):
    try:return append_native(doc,IDENTITY,node=node)
    except ValueError:pass
    if node['kind'] not in ('curve','envelope') or (node['kind']=='envelope' and any(node['weights'][:6])):raise ValueError('correction depends on different dry signal')
    d=copy.deepcopy(doc);s,st,r=_last(d);n=copy.deepcopy(node);n['a']=len(r['nodes']);r['nodes'].append(n);_store(s,st);return d

def local_variants(doc):
    try:_,_,r=_last(doc)
    except (ValueError,KeyError,TypeError):return
    node=r['nodes'][-1];kind=node['kind']
    if kind=='curve':key,bound='values',12.
    elif kind=='envelope':key,bound='weights',12.
    elif kind=='band':key,bound='coefficients',3. if node.get('mid_side') else 5.
    else:return
    if not np.any(np.asarray(node[key])):return
    for scale in (.75,1.25):
        d=copy.deepcopy(doc);s,st,r=_last(d);n=r['nodes'][-1];n[key]=np.clip(np.asarray(n[key])*scale,-bound,bound).tolist();_store(s,st);yield 'node-strength-'+str(scale),d
    timing='ms' if kind=='curve' else 'smooth_ms'
    if timing in node:
        for scale in (.6,1.6):
            d=copy.deepcopy(doc);s,st,r=_last(d);n=r['nodes'][-1];n[timing]=float(np.clip(n[timing]*scale,1,400 if kind=='curve' else 100 if kind=='envelope' else 150));_store(s,st);yield 'node-time-'+str(scale),d
