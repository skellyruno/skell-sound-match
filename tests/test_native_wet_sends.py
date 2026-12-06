import os
import numpy as np
import pytest
from skell_sound_match.wav_only.native_wet_sends import NativeWetSends


@pytest.fixture
def engine():
    delay, room = os.getenv('SKELL_WET_DELAY_LIBRARY'), os.getenv('SKELL_WET_ROOM_LIBRARY')
    if not delay or not room:
        pytest.skip('Recovered native wet bridges not configured')
    return NativeWetSends(delay, room)


@pytest.mark.parametrize('rate', [32000, 44100, 48000, 96000, 192000])
def test_native_delay_timing_routing_blocks_and_ownership(engine, rate):
    x = np.zeros((rate, 2), 'f'); x[0] = .1
    before = x.copy()
    p = np.zeros(16); p[0] = np.log(.125/.025)/np.log(80)
    p[2] = .3  # stereo, no modulation, offset or feedback
    y = engine.delay(x, p, route=1, rate=rate)
    z = engine.delay(x, p, route=1, rate=rate, block=127)
    assert np.array_equal(y, z)
    assert np.array_equal(x, before)
    assert np.max(abs(y[:, 0])) == 0
    assert abs(np.argmax(abs(y[:, 1]))-round(.125*rate)) <= 1
    assert np.max(abs(engine.delay(np.zeros_like(x), p, rate=rate))) == 0


def test_native_room_and_ducking(engine):
    rng = np.random.default_rng(3)
    x = rng.normal(0, .07, (44100, 2)).astype('f')
    p = [200, 80, 8, 45, 90, 8, 80, 100, 500, -30, 0, 70, 100, 400, 20]
    before = x.copy()
    a = engine.room(x, p)
    b = engine.room(x, p, block=127)
    assert np.max(abs(a-b)) < 2e-6
    assert np.isfinite(a).all() and np.max(abs(a)) > 0
    assert np.array_equal(before, x)
    assert np.min(engine.duck(x)) < .99
    assert np.array_equal(engine.duck(x, depth=0), np.ones(len(x), 'f'))


def test_rejects_unsafe_controls_and_complex_audio(engine):
    x = np.zeros((44100, 2), 'f')
    with pytest.raises(ValueError):
        engine.delay(x.astype(complex), np.zeros(16))
    with pytest.raises(ValueError):
        engine.delay(x, np.ones(16)*2)
    with pytest.raises(ValueError):
        engine.room(x, np.zeros(15))
