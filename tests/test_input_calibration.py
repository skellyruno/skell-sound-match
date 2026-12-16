import numpy as np
import pytest
from skell_sound_match.wav_only.input_calibration import fit_gain,apply_gain


def vocal():
    t=np.arange(44100*3)/44100
    a=(.08+.1*(.5+.5*np.sin(2*np.pi*2*t))**2)
    x=a*(np.sin(2*np.pi*175*t)+.3*np.sin(2*np.pi*910*t))
    return np.column_stack([x,x*.95]).astype("f")


def test_calibrates_different_recording_gains_consistently():
    x=vocal()
    a=apply_gain(x,fit_gain(x))
    b=apply_gain(x*2,fit_gain(x*2))
    np.testing.assert_allclose(a,b,atol=2e-7,rtol=1e-6)
    quantized=(np.round(x*32768)/32768).astype("f")
    c=apply_gain(quantized,fit_gain(quantized))
    assert np.sqrt(np.mean((a-c)**2)) < 2e-5


def test_frozen_replay_is_causal_and_preserves_silence():
    x=vocal();recipe=fit_gain(x[:44100])
    np.testing.assert_array_equal(apply_gain(x,recipe)[:44100],apply_gain(x[:44100],recipe))
    assert not np.any(apply_gain(np.zeros_like(x),recipe))
    with pytest.raises(ValueError):fit_gain(np.zeros_like(x))
    with pytest.raises(ValueError):fit_gain(x[:1000])
