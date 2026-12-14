import numpy as np
import pytest
from robust_fit import balanced_fit

@pytest.fixture
def audio():
    rng=np.random.default_rng(42)
    return (rng.normal(0,.04,(88200,2))*np.repeat(np.geomspace(.15,1,20),4410)[:,None]).astype('float32')

@pytest.mark.parametrize('kind,taps,basis',[(0,513,2),(1,1025,3),(2,8193,6),(3,1025,3),(4,4097,6)])
def test_model(audio,kind,taps,basis):
    mat=balanced_fit(audio,audio,kind,taps,.02)
    assert mat.shape==(taps,2*basis) and np.isfinite(mat).all()
    assert np.max(np.sum(abs(mat.reshape(taps,basis,2)),axis=(0,1)))<=120.00001
    assert np.array_equal(mat,balanced_fit(audio,audio,kind,taps,.02))

@pytest.mark.parametrize('bad',['silent','nan','shape','short','complex'])
def test_bad(audio,bad):
    x=audio.copy()
    if bad=='silent':x[:]=0
    if bad=='nan':x[0,0]=np.nan
    if bad=='shape':x=x[:,0]
    if bad=='short':x=x[:100]
    if bad=='complex':x=x+1j
    with pytest.raises(ValueError):balanced_fit(audio,x,4,1025,.02)

@pytest.mark.parametrize('kind,taps,reg,weight',[(True,1025,.02,.5),(4,0,.02,.5),(4,1025,0,.5),(4,1025,.02,float('nan'))])
def test_options(audio,kind,taps,reg,weight):
    with pytest.raises(ValueError):balanced_fit(audio,audio,kind,taps,reg,weight)

def test_weight_effect(audio):
    y=audio*np.repeat(np.geomspace(2,.5,20),4410)[:,None]
    a=balanced_fit(audio,y,4,1025,.02,0)
    b=balanced_fit(audio,y,4,1025,.02,.7)
    assert not np.allclose(a,b)
