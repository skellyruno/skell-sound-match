import numpy as np
import pytest
from band_fit17 import propose_band, _split

@pytest.fixture
def audio():
    t=np.arange(88200)/44100
    x=(.08*np.sin(2*np.pi*180*t)+.04*np.sin(2*np.pi*1300*t)+.02*np.sin(2*np.pi*6500*t))*np.repeat(np.linspace(.1,1,20),4410)
    return np.stack([x,x*.8],axis=1)

def test_complementary(audio):
    assert np.allclose(sum(_split(audio)),audio,atol=1e-14)

@pytest.mark.parametrize('ms',[10.,35.])
def test_identity(audio,ms):
    c=propose_band(audio,audio,0,ms)
    assert np.asarray(c).shape==(4,6) and np.max(np.abs(c))<1e-8
    assert np.allclose(c,propose_band(audio,audio*.25,0,ms),atol=1e-8)

def test_nontrivial(audio):
    t=audio+_split(audio)[-1]*.5
    c=propose_band(audio,t,0,10)
    assert np.isfinite(c).all() and np.max(np.abs(c))<=5 and np.linalg.norm(c)>.05
    assert np.array_equal(c,propose_band(audio,t,0,10))

@pytest.mark.parametrize('bad',['shape','complex','nan','silence','gain','timing','short'])
def test_invalid(audio,bad):
    y=audio.copy();gain=0;ms=10
    if bad=='shape':y=y[:,0]
    if bad=='complex':y=y.astype(complex)
    if bad=='nan':y[0,0]=np.nan
    if bad=='silence':y[:]=0
    if bad=='gain':gain=25
    if bad=='timing':ms=0
    if bad=='short':y=y[:100]
    with pytest.raises(ValueError):propose_band(audio,y,gain,ms)
