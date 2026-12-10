import math
import numpy as np
import pytest
from skell_sound_match.fir_tail import trim_fir_tail

@pytest.mark.parametrize('budget', [0, 1e-7, 1e-5, 1e-4])
def test_causal_bound(budget):
    h = [0.25, -0.5, 0.1, 0, 2e-6, -3e-7, 0, 0]
    hh, bound = trim_fir_tail(h, budget, guard_taps=0)
    assert hh == h[:len(hh)] and len(hh) >= 1
    assert math.fsum(abs(v) for v in h[len(hh):]) <= bound <= budget
    rng = np.random.default_rng(17)
    x = rng.uniform(-2, 2, 2000)
    y = np.convolve(x, h)[:len(x)]
    z = np.convolve(x, hh)[:len(x)]
    assert max(abs(y-z)) <= 2 * bound + 1e-14

@pytest.mark.parametrize('h,expected', [([], []), ([0, 0], [0]), ([1, 0, 0], [1]), ([0, 1, 0], [0, 1])])
def test_zero_budget(h, expected):
    r, bound = trim_fir_tail(h, 0, guard_taps=0)
    assert r == expected and bound == 0
    assert r is not h

@pytest.mark.parametrize('bad', [-1, .1, True, float('nan'), float('inf'), '0.1'])
def test_invalid_budget(bad):
    with pytest.raises(ValueError):
        trim_fir_tail([1,0], bad)

@pytest.mark.parametrize('bad', [[1, float('nan')], [float('inf')], [True], ['1'], [1]*16513, (1,0)])
def test_invalid_taps(bad):
    with pytest.raises(ValueError):
        trim_fir_tail(bad)

def test_retained_identity():
    h = [1, 0, 1e-4, 1e-9]
    r, _ = trim_fir_tail(h, 1e-5, guard_taps=0)
    assert r == h[:-1]


def test_native_regrid_collar():
    h = [1.] + [0.]*512
    kept, bound = trim_fir_tail(h)
    assert len(kept) == 17 and bound == 0
    for ratio in (32000/44100, 96000/44100, 192000/44100):
        # Model the finite 16-tap sinc support at the right edge: retaining
        # its complete support is required before pruning zero padding.
        assert math.ceil(len(kept)*ratio) >= math.ceil(16*ratio)

@pytest.mark.parametrize('bad', [-1, 129, True, 1.5])
def test_invalid_collar(bad):
    with pytest.raises(ValueError):
        trim_fir_tail([1,0], guard_taps=bad)

@pytest.mark.parametrize('rate', [32000, 44100, 48000, 88200, 96000, 192000])
def test_windowed_sinc_padding_geometry(rate):
    # The native kernel's finite-support regrid truncates to ceil(length*ratio).
    # A near-identity IR must retain enough of its zero tail for the sinc lobe.
    ratio = rate / 44100
    original = [1.] + [0.]*512
    collared, _ = trim_fir_tail(original)
    def impulse_regrid(n):
        if ratio == 1:
            return np.r_[1., np.zeros(n-1)].astype(np.float32)
        x = np.arange(math.ceil(n*ratio))/ratio
        cutoff = min(1., ratio)
        return np.where(x<16, cutoff*np.sinc(cutoff*x)*(.5+.5*np.cos(np.pi*x/16))/ratio, 0).astype(np.float32)
    baseline = impulse_regrid(len(original))
    compact = impulse_regrid(len(collared))
    assert np.array_equal(baseline[:len(compact)], compact)
    assert np.count_nonzero(baseline[len(compact):]) == 0
