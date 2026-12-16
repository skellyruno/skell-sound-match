import numpy as np
import pytest
from scaled_native_fit import scaled_fit, style_curve

@pytest.fixture
def audio():
    x = np.random.default_rng(72).normal(0,.03,(88200,2)).astype('float32')
    return x*np.repeat(np.geomspace(.2,1,20),4410)[:,None].astype('float32')

@pytest.mark.parametrize('kind,taps,reg',[(0,1025,.006),(4,1025,.02),(4,4097,.02)])
def test_shape_bound_repeat(audio,kind,taps,reg):
    x=scaled_fit(audio,audio,kind,taps,reg)
    assert x.shape==(taps,4 if kind==0 else 12)
    assert np.isfinite(x).all() and np.max(np.sum(abs(x.reshape(taps,-1,2)),axis=(0,1)))<=120.000001
    assert np.array_equal(x,scaled_fit(audio,audio,kind,taps,reg))

def test_style_gain_invariance(audio):
    k,v=style_curve(audio,audio*.5,0,1.)
    assert len(k)==len(v)==8 and np.allclose(v,0,atol=1e-8)

def test_style_distribution(audio):
    y=audio*np.repeat(np.geomspace(2,.5,20),4410)[:,None]
    k,v=style_curve(audio,y,0,1.)
    assert np.max(np.abs(v))<=8 and np.linalg.norm(v)>.1
    assert style_curve(audio,y,0,0.)[1]==[0.]*8

@pytest.mark.parametrize('bad',['silent','nan','short','shape'])
def test_bad(audio,bad):
    y=audio.copy()
    if bad=='silent':y[:]=0
    if bad=='nan':y[0,0]=np.nan
    if bad=='short':y=y[:10]
    if bad=='shape':y=y[:,0]
    with pytest.raises(ValueError):scaled_fit(audio,y,0,1025,.01)
    with pytest.raises(ValueError):style_curve(audio,y,0,1.)

def test_model_settings(audio):
    for kind,taps,reg in [(1,1025,.01),(0,8193,.01),(0,1025,0.)]:
        with pytest.raises(ValueError):scaled_fit(audio,audio,kind,taps,reg)
