import numpy as np
import pytest
from skell_sound_match.wav_only import dynamic_band
from skell_sound_match.wav_only import cross_take_features98 as features
from skell_sound_match.wav_only.distribution_dynamics import fit_level_tone


def tone_error(a, b):
    values = [features.descriptors(features.power(features.spec(x)))["tone"] for x in (a, b)]
    return float(np.mean(abs(values[0]-values[1])))


def recording(seed):
    rng = np.random.default_rng(seed)
    count = 44100*2
    time = np.arange(count)/44100
    level = .07 + .14*(.5+.5*np.sin(2*np.pi*1.8*time))**2
    return (rng.normal(size=(count, 2))*level[:, None]).astype("f")


def test_quantized_replay_fit_moves_from_zero_and_transfers():
    x = recording(125)
    weights = np.zeros((4, 7))
    weights[:, 0] = [3., -2., 1., -2.]
    weights[:, 1] = [.4, -.4, .2, -.2]
    target_recipe = dict(edges=[240,1500,6000], scale=-18., weights=weights.tolist())
    target = dynamic_band.replay(x, target_recipe, 1.)
    result = fit_level_tone(x, target, max_nfev=10)
    assert np.max(abs(np.array(result["recipe"]["weights"]))) > .2
    unseen = recording(126)
    reference = dynamic_band.replay(unseen, target_recipe, 1.)
    matched = dynamic_band.replay(unseen, result["recipe"], 1.)
    assert tone_error(matched, reference) < tone_error(unseen, reference)*.75
    # Fitting freezes the weights, and later input cannot affect earlier output.
    np.testing.assert_array_equal(matched[:44100], dynamic_band.replay(unseen[:44100], result["recipe"], 1.))


def test_identity_preserves_the_fixed_replay_route():
    x = recording(127)
    result = fit_level_tone(x, x, max_nfev=2)
    np.testing.assert_array_equal(dynamic_band.replay(x, result["recipe"], 1.), x)


@pytest.mark.parametrize("budget", [True, 0, 101])
def test_invalid_search_budget(budget):
    x = recording(128)
    with pytest.raises(ValueError, match="budget"):
        fit_level_tone(x, x, max_nfev=budget)


def test_eight_band_colour_fit_transfers_without_changing_input():
    x = recording(812)
    original = x.copy()
    edges = [120,240,480,960,1920,3840,7680]
    weights = np.zeros((8,7))
    weights[:,0] = [2.,-2.,1.,-1.,2.,-2.,1.,-1.]
    target_recipe = dict(edges=edges,scale=-18.,weights=weights.tolist())
    target = dynamic_band.replay(x,target_recipe,1.)
    fitted = fit_level_tone(x,target,max_nfev=5,edges=edges)
    unseen = recording(813)
    expected = dynamic_band.replay(unseen,target_recipe,1.)
    actual = dynamic_band.replay(unseen,fitted['recipe'],1.)
    assert tone_error(actual,expected) < tone_error(unseen,expected)*.8
    np.testing.assert_array_equal(x,original)
    assert edges == [120,240,480,960,1920,3840,7680]


@pytest.mark.parametrize('edges',[[],[240,120],[120.,240],[0,240],list(range(100,110))])
def test_invalid_band_geometry(edges):
    x = recording(814)
    with pytest.raises(ValueError,match='edges'):
        fit_level_tone(x,x,max_nfev=1,edges=edges)
