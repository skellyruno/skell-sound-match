import numpy as np
import pytest
from scipy import signal
from spectral_balance import proposal
@pytest.fixture
def audio():return np.random.default_rng(97).normal(0,.03,(88200,2))
def test_identity(audio):
    h=proposal(audio,audio*.4);z=np.zeros_like(h);z[0]=[1,1,1,-1];assert np.allclose(h,z,atol=1e-6)
def test_tone(audio):
    y=signal.sosfilt(signal.butter(2,2500,fs=44100,output='sos'),audio,axis=0)
    h=proposal(audio,y);assert np.isfinite(h).all() and np.linalg.norm(h[1:])>.1;assert np.array_equal(h,proposal(audio,y))
def test_mono(audio):
    x=np.repeat(audio[:,:1],2,axis=1);h=proposal(x,x*.2);assert np.allclose(h[:,0],h[:,2],atol=1e-7)
@pytest.mark.parametrize('bad',['nan','silent','complex','shape','short','strength','bounds'])
def test_invalid(audio,bad):
    y=audio.copy();s=1.;b=6.
    if bad=='nan':y[0,0]=np.nan
    if bad=='silent':y[:]=0
    if bad=='complex':y=y.astype(complex)
    if bad=='shape':y=y[:,0]
    if bad=='short':y=y[:100]
    if bad=='strength':s=2.
    if bad=='bounds':b=20.
    with pytest.raises(ValueError):proposal(audio,y,s,b)
