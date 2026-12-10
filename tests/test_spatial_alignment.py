import os
from pathlib import Path
import numpy as np
import pytest
from skell_sound_match.spatial_alignment import fine_alignment

PROBE=os.environ.get('SKELL_PAIR_PROBE')
pytestmark=pytest.mark.skipif(not PROBE,reason='set SKELL_PAIR_PROBE to built native executable')

@pytest.mark.parametrize('delay,coarse',[(17,8),(-11,-3),(42,40)])
def test_signed_delay(delay,coarse):
    rng=np.random.default_rng(91);a=rng.normal(0,.15,32768);b=np.zeros_like(a)
    if delay>0:b[delay:]=a[:-delay]
    else:b[:delay]=a[-delay:]
    b+=rng.normal(0,.012,len(b))
    result=fine_alignment(a[:,None],b[:,None],48000,coarse,executable=PROBE)
    assert result.valid and abs(result.offset_samples-delay)<.08


def test_abstains_independent_and_silent():
    rng=np.random.default_rng(1);a=rng.normal(0,.1,(32768,1));b=rng.normal(0,.1,a.shape)
    assert not fine_alignment(a,b,48000,0,executable=PROBE).valid
    assert not fine_alignment(a,np.zeros_like(a),48000,0,executable=PROBE).valid
    assert not fine_alignment(np.c_[a,-a],a,48000,0,executable=PROBE).valid


def test_reject_invalid():
    with pytest.raises(ValueError):fine_alignment(np.zeros((8192,3)),np.zeros((8192,1)),48000,0,executable=PROBE)

@pytest.mark.parametrize('delay,coarse',[(-21.35,-16),(7.63,3),(32.15,30)])
def test_refined_fractional_delay(delay,coarse):
    t=np.arange(32768,dtype=float)
    def signal(x):
        return sum(.018*np.sin(2*np.pi*(.0041*k+.000127*k*k)*x+.7*k*k)
                   for k in range(1,24))
    a=signal(t);b=.7*signal(t-delay)+np.random.default_rng(91).normal(0,.0003,len(t))
    got=fine_alignment(a[:,None],b[:,None],48000,coarse,executable=PROBE,method='refined')
    assert got.valid and abs(got.offset_samples-delay)<.1,got


def test_refined_abstains_periodic_and_invalid_method():
    t=np.arange(32768,dtype=float)
    a=np.sin(2*np.pi*t/20)[:,None]
    assert not fine_alignment(a,a,48000,0,executable=PROBE,method='refined').valid
    with pytest.raises(ValueError,match='method'):
        fine_alignment(a,a,48000,0,executable=PROBE,method='unknown')
