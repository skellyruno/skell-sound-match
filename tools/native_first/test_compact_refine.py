import copy,json
import numpy as np
import pytest
from compact_refine import append_correction,local_variants
from one_shot_pipeline import neutral,append_native,curve_node
from temporal_fit import envelope_node

def filled():
    d=neutral()
    for i in range(16):d=append_native(d,[[1.,1.,1.,-1.]],node=curve_node([-90.,0.],[-2.,2.],25.))
    return d

def test_full_rack():
    d=filled();snapshot=copy.deepcopy(d);q=append_correction(d,curve_node([-90.,0.],[-1.,1.],25.));assert d==snapshot
    assert q['chain'][:15]==d['chain'][:15]
    s=json.loads(q['chain'][15]['nativeMatchState']);assert len(s['recipe']['nodes'])==2 and s['recipe']['nodes'][-1]['a']==1
    assert all(x['slotId']==i for i,x in enumerate(q['chain']))

def test_free_slot():
    d=neutral();q=append_correction(d,curve_node([-90.,0.],[-1.,1.],25.));assert q['chain'][0]['enabled'] and not d['chain'][0]['enabled']

def test_no_dry_basis_in_compact():
    n=envelope_node([1.]*6,12.);n['weights'][0]=1.
    with pytest.raises(ValueError):append_correction(filled(),n)

def test_partial_wet_rejected():
    d=filled();d['chain'][-1]['wet']=.5
    with pytest.raises(ValueError):append_correction(d,curve_node([-90.,0.],[-1.,1.],25.))

def test_local_variants_only_change_last():
    d=filled();snap=copy.deepcopy(d);v=list(local_variants(d));assert len(v)==4 and d==snap
    for label,q in v:
        assert q['chain'][:15]==d['chain'][:15] and q['globals']==d['globals']
        assert q['chain'][15]['slotId']==15 and q['chain'][15]['nativeMatchState']!=d['chain'][15]['nativeMatchState']

def test_limit_nodes():
    d=filled();s=json.loads(d['chain'][-1]['nativeMatchState']);s['recipe']['nodes']*=12;d['chain'][-1]['nativeMatchState']=json.dumps(s)
    with pytest.raises(ValueError):append_correction(d,curve_node([-90.,0.],[-1.,1.],25.))

def test_invalid_extended_budget():
    from unified_search import search
    for v in (True,7,81,30.5):
        with pytest.raises(ValueError,match='invalid budget'):search(None,None,None,None,None,None,max_renders=v)
