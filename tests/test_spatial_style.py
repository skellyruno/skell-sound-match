import numpy as np
import pytest
from skell_sound_match.wav_only.spatial_style import describe, distance, echo_evidence


def test_recurring_delay_is_detected_without_a_dry_reference():
    rate = 44100
    rng = np.random.default_rng(5)
    mid = rng.normal(0, .08, rate*6)
    lag = round(rate*.173)
    side = np.r_[np.zeros(lag), mid[:-lag]]*.3
    x = np.column_stack([mid+side, mid-side])
    evidence = echo_evidence(x, rate)
    assert any(p['recurring'] and abs(p['milliseconds']-173) < 1
               for p in evidence['peaks'])
    mono = echo_evidence(np.column_stack([mid, mid]), rate)
    assert not any(p['recurring'] for p in mono['peaks'])


def test_gain_invariance_and_stereo_movement():
    rate = 44100
    t = np.arange(rate*2)/rate
    v = np.sin(2*np.pi*371*t)*.1
    mono = np.column_stack([v, v])
    pan = .5*np.sin(2*np.pi*2*t)
    moving = np.column_stack([v*(1+pan), v*(1-pan)])
    a, b = describe(moving), describe(moving*.1)
    assert max(distance(a, b).values()) < 1e-8
    assert a['movement_db'][1] > describe(mono)['movement_db'][1]+.1


@pytest.mark.parametrize('x', [np.zeros((44100, 2)), np.ones((44100, 1)),
                             np.ones((44100, 2))*np.nan,
                             np.ones((44100, 2), complex)])
def test_invalid_or_silent_evidence(x):
    with pytest.raises(ValueError):
        describe(x)
