import numpy as np
import pytest
from skell_sound_match.catalog_refit import fit, render, Refit


def signal(seed, rate=8000):
    return np.random.default_rng(seed).normal(0,.04,(rate*2,2))


def test_transfer():
    x=signal(1); y=x@np.array([[.75,.12],[-.08,.6]])
    m=fit(x,y,8000,half=8)
    a=signal(2); b=a@np.array([[.75,.12],[-.08,.6]])
    assert np.linalg.norm(render(a,m)-b)/np.linalg.norm(b)<.02
    assert not m.kernel.flags.writeable


def test_repeat_and_input_ownership():
    x=signal(1); original=x.copy(); m=fit(x,.7*x,8000)
    assert np.array_equal(x,original)
    assert np.array_equal(render(x,m),render(x,m))
    assert np.array_equal(x,original)
    assert np.max(abs(render(np.zeros_like(x),m)))==0


@pytest.mark.parametrize('bad',['mono','nan','rate','shape','silent','half','ridge'])
def test_invalid(bad):
    x=signal(1); y=x.copy(); r=8000; h=8; ridge=.003
    if bad=='mono': x=x[:,:1]
    if bad=='nan': x[0,0]=np.nan
    if bad=='rate': r=1
    if bad=='shape': y=y[:-1]
    if bad=='silent': x[:]=0
    if bad=='half': h=65
    if bad=='ridge': ridge=0
    with pytest.raises(ValueError):fit(x,y,r,half=h,ridge=ridge)


def test_replay_bounds():
    x=signal(1); m=fit(x,.7*x,8000)
    with pytest.raises(ValueError):render(x,m,input_db=7)
    with pytest.raises(ValueError):render(x,Refit(8000,1,np.ones((129,4,2))))
