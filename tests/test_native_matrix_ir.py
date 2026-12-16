"""Optional native bridge checks. Portable DSP cases also run in C++ CI."""
import os
import numpy as np
import pytest
from scipy import signal
from skell_sound_match.wav_only.native_matrix_ir import NativeMatrixIR


@pytest.fixture
def renderer():
    path = os.environ.get("SKELL_MATRIX_IR_LIBRARY")
    if not path:
        pytest.skip("Set SKELL_MATRIX_IR_LIBRARY to the built native bridge")
    return NativeMatrixIR(path)


def test_four_routes_match_independent_convolution(renderer):
    rng = np.random.default_rng(1927)
    source = rng.normal(0, .1, (5001, 2)).astype("f")
    h = rng.normal(0, .003, (2, 2, 779)).astype("f")
    expected = np.zeros_like(source)
    for output in range(2):
        for input_ in range(2):
            expected[:, output] += signal.convolve(source[:, input_], h[output, input_])[:len(source)]
    actual = renderer.render(source, h)
    np.testing.assert_allclose(actual, expected, atol=2e-7, rtol=2e-5)


def test_cross_routes_and_zero_added_latency(renderer):
    x = np.zeros((1000, 2), dtype="f")
    x[0, 1] = 1
    h = np.zeros((2, 2, 517), dtype="f")
    h[0, 1, 0] = .5
    h[1, 1, 513] = -.25
    y = renderer.render(x, h)
    assert y[0, 0] == .5
    assert y[513, 1] == -.25
    assert np.count_nonzero(abs(y) > 1e-7) == 2


def test_preserves_fortran_source_and_coefficients(renderer):
    x = np.asfortranarray(np.full((2000, 2), .1, dtype="f"))
    h = np.array([[[.5], [.1]], [[-.1], [.7]]], dtype="f")
    original = x.copy()
    coefficients = h.copy()
    renderer.render(x, h)
    np.testing.assert_array_equal(x, original)
    np.testing.assert_array_equal(h, coefficients)


def test_block_replay_reset_silence_and_gain_stress(renderer):
    rng = np.random.default_rng(224)
    x = rng.normal(0, .1, (4000, 2)).astype("f")
    h = rng.normal(0, .001, (2, 2, 911)).astype("f")
    y = renderer.render(x, h)
    for block in (1, 127, 8192):
        np.testing.assert_array_equal(y, renderer.render(x, h, block))
    np.testing.assert_array_equal(y, renderer.render(x, h))
    np.testing.assert_array_equal(renderer.render(x*2, h), y*2)
    assert not np.any(renderer.render(np.zeros_like(x), h))


@pytest.mark.parametrize("h", [
    np.zeros((2, 5), dtype="f"), np.zeros((2, 2, 0), dtype="f"),
    np.full((2, 2, 1), np.nan, dtype="f")
])
def test_rejects_invalid_response(renderer, h):
    with pytest.raises(ValueError):
        renderer.render(np.zeros((100, 2), dtype="f"), h)


@pytest.mark.parametrize("x", [
    np.zeros(100, dtype="f"), np.zeros((100, 1), dtype="f"),
    np.full((100, 2), np.inf, dtype="f")
])
def test_rejects_invalid_source(renderer, x):
    with pytest.raises(ValueError):
        renderer.render(x, np.zeros((2, 2, 1), dtype="f"))

