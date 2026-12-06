import numpy as np
import pytest
from skell_sound_match.moving_delay import Recipe, render, descriptors, distance
from skell_sound_match.spectral_stereo import _peak
from dataclasses import replace

P=Recipe(8.675,15,8,.65,np.pi,6000)

@pytest.mark.parametrize('rate',[8000,44100,48000,96000,192000])
def test_causal_and_safe(rate):
    x=np.zeros((rate//2,2)); x[rate//10]=1
    y,r=render(x,rate,P,input_gain_db=6)
    assert not np.any(y[:rate//10]) and np.isfinite(y).all() and _peak(y)<=-1
    assert not np.array_equal(y[:,0],y[:,1])


def test_fixed_delay_impulse():
    x=np.zeros((8000,2));x[100]=.2
    y,_=render(x,8000,replace(P,delay_ms=20,depth_ms=0,wet=1))
    assert not np.any(y[:260]) and np.any(y[260:])


def test_repeatable_and_nominal_unity():
    x=np.random.default_rng(2).normal(0,.02,(16000,2))
    y,_=render(x,8000,replace(P,wet=0)); assert np.array_equal(x,y)
    a,_=render(x,8000,P);b,_=render(x,8000,P);assert np.array_equal(a,b)


def test_style_not_alignment():
    x=np.random.default_rng(3).normal(0,.02,(24000,2)); y,_=render(x,8000,P)
    d=descriptors(y,8000); assert distance(d,d)['score']==0
    assert distance(d,descriptors(y*.5,8000))['level']>5.9


@pytest.mark.parametrize('p',[replace(P,depth_ms=15),replace(P,delay_ms=40,depth_ms=30),replace(P,rate_hz=float('nan')),replace(P,wet=1.1),replace(P,gain_db=13)])
def test_invalid(p):
    with pytest.raises(ValueError):render(np.zeros((8000,2)),8000,p)


def test_silence():
    with pytest.raises(ValueError): descriptors(np.zeros((16000,2)),8000)
