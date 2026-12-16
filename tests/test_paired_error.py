import numpy as np
import pytest
from skell_sound_match.wav_only.paired_error import measure


def test_headroom_cannot_improve_waveform_evidence():
    x = np.random.default_rng(125).normal(0, .1, (44100,2)).astype("f")
    shifted = np.roll(x,5,axis=0)
    first = measure(shifted,x)
    quieter = measure(shifted*.05,x)
    assert first["gain_matched_relative_rms"] > 1.3
    assert abs(first["gain_matched_relative_rms"]-quieter["gain_matched_relative_rms"]) < 1e-6
    assert abs(first["score"]-quieter["score"]) < 1e-4
    assert measure(x*.05,x)["gain_matched_relative_rms"] < 1e-6


def test_polarity_is_visible_even_when_descriptors_match():
    x = np.random.default_rng(126).normal(0,.1,(44100,2)).astype("f")
    result = measure(-x,x)
    assert result["score"] < 1e-6
    assert abs(result["waveform_cosine"]+1) < 1e-6
    assert abs(result["gain_matched_relative_rms"]-2) < 1e-6


def test_missing_or_mismatched_recording_is_rejected():
    x = np.ones((44100,2),dtype="f")*.1
    with pytest.raises(ValueError):
        measure(x[:-1],x)
    with pytest.raises(ValueError):
        measure(np.zeros_like(x),x)
