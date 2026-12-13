import json
import pytest
from native_package_io import decode, encode
from projection_candidates import projected_variants


def sample():
    return dict(schemaVersion=2,activeSlotCount=10,globals=dict(outputDb=-3.,mix=1.,stereoSeparation=0),chain=[dict(slotId=i,type=0,enabled=False,wet=1.,params=[.5]*16) for i in range(16)])


def test_projection_keeps_original_and_appends():
    d=sample();d['chain'][1].update(type=2,enabled=True)
    raw=encode(d);out=projected_variants(raw,3.)
    assert len(out)==3 and decode(raw)==d
    for p,limit in zip(out,[-1.5,-2.,-2.5]):
        a=decode(p);s=json.loads(a['chain'][2]['nativeMatchState'])
        assert a['chain'][:2]==d['chain'][:2] and a['chain'][3:]==d['chain'][3:]
        assert a['globals']['outputDb']==0 and s['recipe']['peak_projection_db']==limit
        assert s['schema']=='skell.native-vocal-cascade.v6'


def test_refuses_occupied_or_downstream_mix():
    d=sample();d['chain'][0].update(type=2,enabled=False)
    assert projected_variants(encode(d),0)==[]
    d=sample();d['globals']['mix']=.5
    assert projected_variants(encode(d),0)==[]
    d=sample();d['chain'][15].update(type=2,enabled=True)
    assert projected_variants(encode(d),0)==[]


@pytest.mark.parametrize('v',[True,float('nan'),float('inf')])
def test_bad_correction(v):
    with pytest.raises(ValueError):projected_variants(encode(sample()),v)
