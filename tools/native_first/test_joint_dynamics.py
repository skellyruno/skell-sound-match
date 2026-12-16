import numpy as np
import pytest
from joint_dynamics import joint_proposals

@pytest.fixture
def audio():
    t=np.arange(88200)/44100
    x=(.05*np.sin(2*np.pi*220*t)+.02*np.sin(2*np.pi*1500*t))*np.repeat(np.geomspace(.12,1,20),4410)
    return np.column_stack((x,x*.8))

def test_identity(audio):
    assert joint_proposals(audio,audio*.5,0)==[]

def test_joint(audio):
    t=np.clip(audio*np.repeat(np.geomspace(2,.55,20),4410)[:,None],-.05,.05)
    p=joint_proposals(audio,t,0);assert p
    for _,n in p:
        assert n['kind']=='envelope' and n['weights'][:6]==[0.]*6
        assert np.isfinite(n['weights']).all() and np.max(abs(np.array(n['weights'])))<=6
        assert -.7<=n['slope']<=.5 and 1e-7<=n['threshold']<=8
    assert p==joint_proposals(audio,t,0)

@pytest.mark.parametrize('bad',['nan','shape','complex','silence','gain','short'])
def test_invalid(audio,bad):
    t=audio.copy();g=0
    if bad=='nan':t[0,0]=np.nan
    if bad=='shape':t=t[:,0]
    if bad=='complex':t=t.astype(complex)
    if bad=='silence':t[:]=0
    if bad=='gain':g=25
    if bad=='short':t=t[:100]
    with pytest.raises(ValueError):joint_proposals(audio,t,g)
