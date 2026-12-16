import numpy as np
import pytest
from scipy import signal
from fast_spectral_proposal import proposal, RATE


def test_identity_and_bounds():
    rng = np.random.default_rng(128)
    x = rng.normal(0, .05, (RATE, 2))
    m = proposal(x, x)
    assert m.shape == (1025, 4)
    np.testing.assert_allclose(m[0], [1, 1, 1, -1], atol=1e-6)
    assert np.max(abs(m[1:])) < 1e-6
    np.testing.assert_array_equal(m, proposal(x, x))


def test_tone_correction_improves_synthetic_spectrum():
    rng = np.random.default_rng(42)
    x = rng.normal(0, .05, (RATE*2, 2))
    t = signal.sosfilt(signal.butter(1, 2600, fs=RATE, output='sos'), x, axis=0)
    m = proposal(x, t, strength=1., max_db=12.)
    mid = x.mean(1)
    side = (x[:,0]-x[:,1])*.5
    y = np.column_stack([signal.lfilter(m[:,i], [1.], mid)+signal.lfilter(m[:,i+2], [1.], side) for i in range(2)])
    def shape(a):
        f,p=signal.welch(a.mean(1), RATE, nperseg=2048)
        p=10*np.log10(np.maximum(p,1e-20)); p=p[(f>=70)&(f<=16000)]
        return p-p.mean()
    assert np.mean(abs(shape(y)-shape(t))) < np.mean(abs(shape(x)-shape(t)))


def test_no_synthetic_side_and_invalid_audio():
    x=np.random.default_rng(3).normal(0,.05,(RATE,1)); x=np.repeat(x,2,axis=1)
    m=proposal(x,x)
    np.testing.assert_array_equal(m[:,0],m[:,1])
    with pytest.raises(ValueError): proposal(x[:100],x)
    with pytest.raises(ValueError): proposal(x,x,max_db=99)
    with pytest.raises(ValueError): proposal(np.zeros_like(x),x)
