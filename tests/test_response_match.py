import numpy as np
import pytest

from skell_sound_match.response_match import fit_response


def example(seed):
    rng = np.random.default_rng(seed)
    env = np.tile(np.geomspace(.01, .12, 22050), 3)
    return (rng.normal(size=(len(env), 2))*env[:, None]).astype("f")


def test_learned_gain_transfers_to_unseen_take():
    x, y = example(1), example(7)
    model = fit_response([x], x*.75, paired=True)
    result = model.apply(y)
    assert np.array_equal(result, model.apply(y))
    assert np.mean((result-.75*y)**2) < .01*np.mean((y-.75*y)**2)
    assert np.array_equal(model.apply(y, dynamics=0, spectrum=0), y)


def test_style_different_lengths_and_mono():
    mono = lambda x: np.repeat(x[:, :1], 2, axis=1)
    a, b = mono(example(2)), mono(example(4))
    m = fit_response([a, b[:-100]], mono(example(3))*.8, paired=False)
    y = m.apply(b)
    assert np.array_equal(y[:, 0], y[:, 1])
    assert np.isfinite(y).all()


def test_reject_bad_evidence():
    x = example(1)
    for recordings, paired in [([x, x], False), ([x[:-1]], True),
                                ([x*np.nan], True), ([x*0], True)]:
        with pytest.raises(ValueError):
            fit_response(recordings, x, paired=paired)

def test_reference_style_and_detector_repeats():
    from skell_sound_match.response_match import PhraseStyle, GainMemory
    from skell_sound_match.oneshot import VocalStates, OneShot
    x = example(8)
    t = np.tanh(2*x)*.4
    v = example(2)
    for model in (PhraseStyle.learn(t), OneShot.learn(x, t)):
        y = model.apply(v)
        assert np.array_equal(y, model.apply(v))
        assert np.isfinite(y).all() and y.shape == v.shape
    for model in (VocalStates.learn(x, x, t), GainMemory.learn(x, x, t)):
        y = model.apply(v, v)
        assert np.isfinite(y).all() and y.shape == v.shape
        assert np.array_equal(y, model.apply(v, v))


def test_stem_mix_preserved():
    from skell_sound_match.song_stems import separate, backing_profile
    x = example(4)
    for profile in [None, backing_profile(x[:11025])]:
        result = separate(x, 44100, backing=profile)
        mix = sum(a for key, a in result.items() if key not in ("instrumental", "analysis"))
        np.testing.assert_allclose(mix, x, atol=1e-6)
        assert all(v.shape == x.shape and np.isfinite(v).all() for v in result.values())

def test_fast_style_repeatability_and_peak():
    from skell_sound_match.fast_style import FastStyle
    from scipy.signal import resample_poly
    a = example(17)
    b = example(24)
    m = FastStyle.learn(a)
    y = m.apply(b)
    assert np.array_equal(y, m.apply(b))
    assert y.shape == b.shape
    assert np.max(abs(resample_poly(y, 4, 1, axis=0))) < .86
