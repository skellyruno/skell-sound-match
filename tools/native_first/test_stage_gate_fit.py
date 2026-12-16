import numpy as np
import pytest
from stage_gate_fit import open_gain,stage_error,training_rank

def pair():
    rng=np.random.default_rng(43);a=rng.normal(0,.05,44100*3).astype('float32');a[:44100]=a[:44100]*.001;x=np.column_stack((a,a));y=x*1.2;y[:44100]=0
    return x,y

def test_open_gain_and_absolute_metric():
    x,y=pair();gain,corr=open_gain(x,y);assert abs(gain-20*np.log10(1.2))<1e-4 and corr>.99
    assert stage_error(y,y)==(0.,0.) and stage_error(y*.5,y)[0]>3
    assert training_rank(y,y)[0]==0 and training_rank(x*1.2,y)[0]>0

def test_wrong_take_abstains():
    x,y=pair()
    with pytest.raises(ValueError,match='not supported'):open_gain(x,np.roll(y,300,axis=0))

def test_invalid_or_silent_pair():
    x,y=pair()
    with pytest.raises(ValueError):open_gain(x,np.zeros_like(y))
    with pytest.raises(ValueError):stage_error(y,y[:-1])
