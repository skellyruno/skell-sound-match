import numpy as np
import pytest
from skell_sound_match.phase_transfer import fit, render, assess, select
from scipy.signal import lfilter


def pair(seed, rate=8000):
    x=np.random.default_rng(seed).normal(0,.035,(rate*6,2))
    # Same stable short phase distortion applied to different signals.
    return x,lfilter([.85,.15],[1],x,axis=0)


def test_distinct_recordings():
    pairs=[(str(i),*pair(i)) for i in (1,2)]
    h,s,_=select(pairs,8000)
    assert s>0
    a,b=pair(3); y,_=render(b,8000,h,strength=s)
    r=assess(a,b,y,8000)
    assert r['eligible'] and r['waveform_after']<r['waveform_before']


def test_group_alias():
    a,b=pair(1)
    with pytest.raises(ValueError):fit([('A',a,b),(' a ',a,b)],8000)


def test_unrelated():
    a,b=pair(1); _,c=pair(2)
    _,s,_=select([('a',a,c)],8000)
    assert s==0


@pytest.mark.parametrize('rate',[8000,44100,48000,96000,192000])
def test_unity(rate):
    x=np.random.default_rng(1).normal(0,.025,(rate//4,2)); h=np.zeros((2*int(rate*.005)+1,2)); h[len(h)//2]=1
    y,_=render(x,rate,h)
    assert np.max(abs(x-y))<1e-12


def test_kernel_bound():
    a,b=pair(1); h=fit([('a',a,b)],8000); h[0]+=1
    with pytest.raises(ValueError):render(b,8000,h)
