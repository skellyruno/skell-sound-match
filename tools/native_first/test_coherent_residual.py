import numpy as np
import pytest
from coherent_residual import propose_residual
@pytest.fixture
def audio():return np.random.default_rng(10).normal(0,.03,(88200,2))
@pytest.mark.parametrize('taps',[257,513,1025])
def test_identity(audio,taps):
    z=propose_residual(audio,audio*.3,1.,taps);target=np.zeros((taps,4));target[128]=[1,1,1,-1]
    assert np.allclose(z,target,atol=1e-7)
def test_coherent(audio):
    y=audio.copy();y[20:]+=.3*audio[:-20];z=propose_residual(audio,y,1.,513)
    assert np.isfinite(z).all() and np.linalg.norm(z[148])>.25
    assert np.array_equal(z,propose_residual(audio,y,1.,513))
@pytest.mark.parametrize('bad',['nan','shape','silent','short','complex','taps','strength'])
def test_bad(audio,bad):
    y=audio.copy();s=.7;n=513
    if bad=='nan':y[0,0]=np.nan
    if bad=='shape':y=y[:,0]
    if bad=='silent':y[:]=0
    if bad=='short':y=y[:10]
    if bad=='complex':y=y.astype(complex)
    if bad=='taps':n=5
    if bad=='strength':s=2
    with pytest.raises(ValueError):propose_residual(audio,y,s,n)
