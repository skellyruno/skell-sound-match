import copy,json
import pytest
from cascade_rebalance import rebalance_variants
from one_shot_pipeline import neutral,append_native,curve_node,band_node
from native_package_io import encode,decode

def fixture_doc():
    d=append_native(neutral(),[[1.,1.,1.,-1.]],node=curve_node([-90.,0.],[-4.,2.],25.))
    return append_native(d,[[1.,1.,1.,-1.]],node=band_node([[1.,-2.,1.,0.,0.,0.]]*4,10.,.8))

def test_topology_and_original_immutable():
    d=fixture_doc();before=copy.deepcopy(d);variants=list(rebalance_variants(d));assert len(variants)==7 and d==before
    for label,v in variants:
        assert decode(encode(v))['globals']==d['globals']
        assert v['chain'][2:]==d['chain'][2:]
        for i in (0,1):
            old,new=(json.loads(x['chain'][i]['nativeMatchState']) for x in (d,v))
            assert old['recipe']['root']==new['recipe']['root']
            assert v['chain'][i]['slotId']==d['chain'][i]['slotId']
            key=['values','coefficients'][i];a,b=old['recipe']['nodes'][0],new['recipe']['nodes'][0]
            assert {k:x for k,x in a.items() if k!=key}=={k:x for k,x in b.items() if k!=key}

def test_joint_shrink_and_stage_locality():
    d=fixture_doc();v=dict(rebalance_variants(d))
    def values(d,i):return json.loads(d['chain'][i]['nativeMatchState'])['recipe']['nodes'][0]['values']
    assert values(v['cascade-shrink-0.5'],0)==[-2.,1.]
    assert values(v['slot-0-node-0-shrink-0.0'],0)==[0.,0.]
    assert v['slot-0-node-0-shrink-0.0']['chain'][1]==d['chain'][1]

def test_no_proposals_for_neutral_or_partial_wet():
    assert not list(rebalance_variants(neutral()))
    d=fixture_doc();d['chain'][0]['wet']=.5;d['chain'][1]['enabled']=False
    assert not list(rebalance_variants(d))

def test_inactive_strength():
    d=fixture_doc();d['chain'][0]['enabled']=False;s=d['chain'][1];st=json.loads(s['nativeMatchState']);st['recipe']['nodes'][0]['strength']=0.;s['nativeMatchState']=json.dumps(st)
    assert not list(rebalance_variants(d))

def test_nonfinite_rejected():
    d=fixture_doc();s=d['chain'][0];st=json.loads(s['nativeMatchState']);st['recipe']['nodes'][0]['values'][0]=float('nan');s['nativeMatchState']=json.dumps(st)
    with pytest.raises(ValueError):list(rebalance_variants(d))
