import numpy as np
import pytest
from skell_sound_match.spectral_stereo import apply, compare, diagnose, fit, _edges


def pair(rate=8000):
    rng=np.random.default_rng(19)
    x=rng.normal(0,.025,(rate*15,2))
    g=np.zeros((len(_edges(rate))-1,2)); g[:,0]=np.linspace(-2,2,len(g)); g[:,1]=-g[:,0]
    return x,apply(x,rate,g)


@pytest.mark.parametrize('rate',[8000,32000,48000,96000,192000])
def test_unity(rate):
    x=np.random.default_rng(5).normal(0,.02,(rate,2))
    y=apply(x,rate,np.zeros((len(_edges(rate))-1,2)))
    assert np.max(abs(x-y))<1e-12


def test_frequency_recovery():
    a,b=pair(); r=diagnose(a,b,8000)
    assert r['mean_improvement_db']>.25 and r['eligible']
    assert not r['approved'] and not r['independent_holdout']


def test_no_change():
    a,_=pair(); assert not diagnose(a,a,8000)['eligible']


def test_later_reversal():
    a,b=pair(); b[72000:]=a[72000:]
    assert not diagnose(a,b,8000)['eligible']


def test_peak():
    a,b=pair(); y=a.copy(); y[0]=1.2
    assert not compare(a,b,y,8000)['eligible']


def test_invalid():
    a,b=pair(); b[0,0]=np.nan
    with pytest.raises(ValueError): fit(a,b,8000)
    with pytest.raises(ValueError): apply(a,8000,[[4,0]])
