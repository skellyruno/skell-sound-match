import copy
import pytest
from evidence_route import route_root_limit,wants_joint,gate_variants
from one_shot_pipeline import neutral

def test_budget():
    assert route_root_limit({},True,40)==5
    assert route_root_limit(None,True,40)==15
    assert route_root_limit({},False,10)==7
    with pytest.raises(ValueError):route_root_limit(None,False,7)

def test_crest():
    f=lambda a,b,c:{k:{'crest_error_db':v} for k,v in zip(('all','first','last'),(a,b,c))}
    assert not wants_joint(f(.1,.2,1.9))
    assert wants_joint(f(.1,.2,2.))
    with pytest.raises(ValueError):wants_joint(f(.1,.2,float('nan')))

def test_gate():
    assert list(gate_variants(neutral()))==[]
    d=neutral(True);before=copy.deepcopy(d);v=list(gate_variants(d));assert len(v)==6 and d==before
    for _,q in v:assert q['chain']==d['chain'] and q['globals']['micGateOn']
    d['globals']['micGateThreshold']=float('nan');assert list(gate_variants(d))==[]
