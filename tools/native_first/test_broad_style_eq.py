import numpy as np
import pytest
from scipy import signal
from broad_style_eq import broad_eq

def source():return np.random.default_rng(7).normal(0,.04,(88200,2)).astype('float32')

def test_identity():
    x=source();m=broad_eq(x,x,1.)
    target=np.zeros((1025,4));target[0]=[1,1,1,-1]
    assert np.allclose(m,target,atol=1e-9)

def test_mono_stays_mono():
    x=source();x[:,1]=x[:,0];y=signal.lfilter([.5,.5],[1],x,axis=0);m=broad_eq(x,y,.9)
    assert np.array_equal(m[:,0],m[:,1]) and np.array_equal(m[:,2],-m[:,3])
    assert np.allclose(m[0,2:], [1,-1],atol=1e-8) and np.allclose(m[1:,2:],0,atol=1e-8)

def test_tone_gain():
    x=source();y=signal.lfilter([.5,.5],[1],x,axis=0);m=broad_eq(x,y,.9)
    assert np.isfinite(m).all() and np.linalg.norm(m[1:,0])>.01

@pytest.mark.parametrize('bad',['silent','nan','complex','short','shape'])
def test_bad(bad):
    x=source();y=x.copy()
    if bad=='silent':y[:]=0
    if bad=='nan':y[0,0]=np.nan
    if bad=='complex':y=y+1j
    if bad=='short':y=y[:10]
    if bad=='shape':y=y[:,0]
    with pytest.raises(ValueError):broad_eq(x,y,1.)
