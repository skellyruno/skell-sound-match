import json,copy,pytest
from compact_refine import earlier_variants
from one_shot_pipeline import neutral,append_native,curve_node

def test_skips_identity_and_preserves_slots():
    d=append_native(neutral(),[[1,1,1,-1]],node=curve_node([-90.,0.],[-3.,3.],25.))
    d=append_native(d,[[1,1,1,-1]])
    before=copy.deepcopy(d);v=list(earlier_variants(d));assert len(v)==2 and d==before
    for label,q in v:
        assert 'slot-0-node-0' in label and q['chain'][1:]==d['chain'][1:] and q['globals']==d['globals']
        assert q['chain'][0]['slotId']==d['chain'][0]['slotId']

def test_partial_and_limit():
    d=append_native(neutral(),[[1,1,1,-1]],node=curve_node([-90.,0.],[-3.,3.],25.));d['chain'][0]['wet']=.5
    assert list(earlier_variants(d))==[]
    with pytest.raises(ValueError):list(earlier_variants(d,0))
