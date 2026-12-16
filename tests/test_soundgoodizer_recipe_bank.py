import copy
import struct
import pytest
from skell_sound_match.soundgoodizer_recipe_bank import reconstruct_recipe_bank, RANGES, V4_FIXED

RAW=[lo for lo,hi in RANGES]
CURVES=[[(0.,0.,0.),(.4,.4,.125),(.6,.6,0.)] for _ in range(4)]


def test_layout_roundtrip():
    b=reconstruct_recipe_bank(RAW,CURVES)
    assert struct.unpack_from('<i',b,0)==(4,)
    assert list(struct.unpack_from('<59i',b,4))==RAW
    assert not any(b[240:V4_FIXED])
    at=V4_FIXED
    for i in range(8):
        pts=CURVES[i//2] if i%2==0 else [(0.,0.,0.),(1.,1.,0.)]
        assert struct.unpack_from('<3i',b,at)==(0,0,len(pts))
        for j,p in enumerate(pts):
            assert struct.unpack_from('<ddfB',b,at+12+24*j)==(*p,0)
        assert b[at+12+24*len(pts):at+32+24*len(pts)]==bytes(20)
        at+=32+24*len(pts)
    assert at==len(b)


def test_deterministic_and_no_mutation():
    r=RAW.copy();c=copy.deepcopy(CURVES)
    assert reconstruct_recipe_bank(r,c)==reconstruct_recipe_bank(r,c)
    assert r==RAW and c==CURVES


@pytest.mark.parametrize('index,value', [(0,65537),(4,-1),(6,-2),(7,4),(15,0),(0,True),(0,1.0)])
def test_control_bounds(index,value):
    raw=RAW.copy();raw[index]=value
    with pytest.raises(ValueError):reconstruct_recipe_bank(raw,CURVES)


@pytest.mark.parametrize('curve', [[],[(0.,0.,0.)],[(.1,0.,0.),(.9,1.,0.)],
    [(0.,0.,0.),(0.,.5,0.),(1.,1.,0.)],[(0.,0.,0.),(.5,1.,0.)],
    [(0.,0.,0.),(1.,1.01,0.)],[(0.,0.,0.),(1.,1.,1.01)],
    [(0.,0.,0.),(1.,float('nan'),0.)],[(0.,0.,0.),(1.,1.,True)],
    [(0.,0.,0.),(1.,1.)]])
def test_invalid_curve(curve):
    c=copy.deepcopy(CURVES);c[0]=curve
    with pytest.raises(ValueError):reconstruct_recipe_bank(RAW,c)


def test_bad_counts():
    with pytest.raises(ValueError):reconstruct_recipe_bank(RAW[:-1],CURVES)
    with pytest.raises(ValueError):reconstruct_recipe_bank(RAW,CURVES[:-1])
