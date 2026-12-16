import numpy as np
import pytest
from sound_shape import propose_shape, propose_envelope

@pytest.fixture
def stereo():
    rng=np.random.default_rng(52); x=rng.normal(0,.03,(88200,2));return x

def test_identity(stereo):
    h=propose_shape(stereo,stereo);expected=np.zeros((257,4));expected[128]=[1,1,1,-1];assert np.allclose(h,expected,atol=1e-8)
    assert np.allclose(propose_envelope(stereo,stereo,0),0,atol=1e-9)

def test_global_gain_not_shape(stereo):
    assert np.allclose(propose_shape(stereo,stereo*.5),propose_shape(stereo,stereo),atol=1e-8)
    assert np.allclose(propose_envelope(stereo,stereo*.5,0),0,atol=1e-7)

def test_side_shape(stereo):
    m=stereo.mean(1);s=(stereo[:,0]-stereo[:,1])*.5;target=np.column_stack((m+s*.5,m-s*.5));h=propose_shape(stereo,target)
    assert np.linalg.norm(h[:,2])<np.linalg.norm(h[:,0])*.75

def test_dynamics_nonzero(stereo):
    x=stereo*np.repeat(np.geomspace(.1,1,20),4410)[:,None];y=x*np.repeat(np.geomspace(2,.5,20),4410)[:,None];v=propose_envelope(x,y,0);assert len(v)==6 and np.max(np.abs(v))<=4 and np.linalg.norm(v)>.1

@pytest.mark.parametrize('bad',['silent','short','shape','nan'])
def test_bad(stereo,bad):
    y=stereo.copy()
    if bad=='silent':y[:]=0
    if bad=='short':y=y[:10]
    if bad=='shape':y=y[:,0]
    if bad=='nan':y[0,0]=np.nan
    with pytest.raises(ValueError):propose_shape(stereo,y)
    with pytest.raises(ValueError):propose_envelope(stereo,y,0)
