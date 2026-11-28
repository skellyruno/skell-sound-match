import os
import numpy as np
import pytest
from skell_sound_match.wav_only.native_flangus import NativeFlangusRenderer, raw_state

DEFAULT = (4, 512, 768, 8, 128, -32, 96, 96)


@pytest.mark.parametrize("value", [(0,)*8, DEFAULT[:7], DEFAULT+(0,),
                                  (True,)+DEFAULT[1:], (4.0,)+DEFAULT[1:],
                                  DEFAULT[:7]+(129,)])
def test_invalid_state(value):
    with pytest.raises(ValueError):
        raw_state(value)


def test_raw_state():
    state = raw_state(DEFAULT)
    assert state.dtype == np.int32 and state.tolist() == list(DEFAULT)


def test_missing_library(tmp_path):
    with pytest.raises(FileNotFoundError):
        NativeFlangusRenderer(tmp_path / "missing.so")


@pytest.fixture
def native():
    path = os.environ.get("SKELL_MATCH_FLANGUS_LIBRARY")
    if not path:
        pytest.skip("explicit native library not supplied")
    return NativeFlangusRenderer(path)


@pytest.mark.parametrize("rate", [32000, 44100, 48000, 96000, 192000])
def test_block_parity_and_dry_identity(native, rate):
    rng = np.random.default_rng(114)
    x = rng.normal(0, .1, (3001, 2)).astype(np.float32)
    original = x.copy()
    expected = native.render(x, DEFAULT, rate, 512)
    for block in [1, 32, 64, 127, 256]:
        assert np.array_equal(expected, native.render(x, DEFAULT, rate, block))
    assert np.array_equal(x, original)
    assert np.array_equal(x, native.render(x, DEFAULT[:6]+(128, 0), rate))


@pytest.mark.parametrize("audio,rate,block", [(np.zeros(3),44100,512),
    (np.zeros((0,2)),44100,512), (np.full((10,2),np.nan),44100,512),
    (np.zeros((10,2)),22050,512), (np.zeros((10,2)),44100,513),
    (np.full((10,2),1e300),44100,512)])
def test_bad_pcm_or_contract(native, audio, rate, block):
    with pytest.raises(ValueError):
        native.render(audio, DEFAULT, rate, block)
