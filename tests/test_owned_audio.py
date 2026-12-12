import numpy as np
import pytest
from skell_sound_match.wav_only.owned_audio import planar_copy


@pytest.mark.parametrize("layout", ["C", "F", "strided", "readonly"])
def test_inplace_dsp_cannot_mutate_any_source_layout(layout):
    x = np.arange(400, dtype="f").reshape(200, 2)/400
    if layout == "F":
        x = np.asfortranarray(x)
    elif layout == "strided":
        x = x[::2]
    elif layout == "readonly":
        x.flags.writeable = False
    before = x.copy()
    p = planar_copy(x)
    assert p.flags.c_contiguous and p.flags.owndata
    assert not np.shares_memory(x, p)
    p *= .1
    np.testing.assert_array_equal(x, before)
    np.testing.assert_array_equal(planar_copy(x), before.T)


def test_cached_native_stage_is_not_compressed_repeatedly():
    cached = np.asfortranarray(np.full((100, 2), .4, dtype="f"))
    def native_trial():
        p = planar_copy(cached)
        p *= .5
        return p.T
    np.testing.assert_array_equal(native_trial(), native_trial())
    np.testing.assert_array_equal(cached, np.full_like(cached, .4))

