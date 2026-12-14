import numpy as np
import pytest
from window_dynamics import fit_window_curve
@pytest.fixture
def audio():
 t=np.arange(88200)/44100
 x=(.06*np.sin(2*np.pi*220*t)+.025*np.sin(2*np.pi*2100*t))*np.repeat(np.geomspace(.1,1,20),4410)
 return np.stack([x,x*.8],axis=1)
@pytest.mark.parametrize('ms',[5.,25.,100.])
def test_identity(audio,ms):
 k,v=fit_window_curve(audio,audio,0.,ms)
 assert len(k)==len(v)==8 and max(abs(np.array(v)))<.02
 assert np.allclose(v,fit_window_curve(audio,audio*.25,0.,ms)[1],atol=1e-7)
def test_varying_envelope(audio):
 y=audio*np.repeat(np.geomspace(2,.5,20),4410)[:,None]
 k,v=fit_window_curve(audio,y,0.,25.)
 assert np.isfinite(v).all() and np.max(abs(np.array(v)))<=10 and np.linalg.norm(v)>.1
 assert np.array_equal(v,fit_window_curve(audio,y,0.,25.)[1])
@pytest.mark.parametrize('bad',['shape','complex','nan','silence','gain','timing','short'])
def test_bad(audio,bad):
 y=audio.copy();g=0;ms=25
 if bad=='shape':y=y[:,0]
 if bad=='complex':y=y.astype(complex)
 if bad=='nan':y[0,0]=np.nan
 if bad=='silence':y[:]=0
 if bad=='gain':g=25
 if bad=='timing':ms=0
 if bad=='short':y=y[:100]
 with pytest.raises(ValueError):fit_window_curve(audio,y,g,ms)
