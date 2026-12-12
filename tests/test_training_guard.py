import copy
import pytest
from skell_sound_match.training_guard import eligible, select_training_candidate


def metrics(score=1.):
    return dict(score=score, band_mae_db=1., envelope_mae_db=1.,
                width_error_db=.3, crest_error_db=.7,
                lr_correlation_error=.02, gain_to_match_db=-1.)


def baseline():
    return {k: metrics() for k in ('train', 'first', 'second')}


def candidate(score=.8, key='a'):
    return dict(scores={k: metrics(score) for k in ('train', 'first', 'second')},
                sha256=key*64, latency=64, stereo=True)


def test_select_worst_half_not_best_aggregate():
    a, b = candidate(.7), candidate(.8, 'b')
    a['scores']['second']['score'] = 1.04
    assert eligible(baseline(), a)
    assert select_training_candidate(baseline(), [a, b]) is b


@pytest.mark.parametrize('rate,samples', [(32000,48),(44100,66),(48000,72),
                                         (88200,132),(96000,144),(192000,288)])
def test_exact_latency_boundary(rate, samples):
    r = candidate(); r['latency'] = samples
    assert eligible(baseline(), r, rate)
    r['latency'] += 1
    assert not eligible(baseline(), r, rate)


@pytest.mark.parametrize('window,field,value', [('train','score',.999),
    ('first','score',1.051), ('second','crest_error_db',.801),
    ('train','band_mae_db',1.101), ('train','envelope_mae_db',1.101),
    ('train','width_error_db',.401), ('train','crest_error_db',.801),
    ('train','lr_correlation_error',.041), ('train','gain_to_match_db',-1.201),
    ('train','score',float('nan')), ('first','score',float('inf')),
    ('second','score',-1.), ('train','gain_to_match_db',True)])
def test_component_or_fold_veto(window, field, value):
    r = candidate(); r['scores'][window][field] = value
    assert not eligible(baseline(), r)


@pytest.mark.parametrize('field,value', [('stereo',False), ('stereo',1),
    ('latency',True), ('latency',-1), ('latency',64.), ('sha256','not-a-hash')])
def test_malformed_receipt(field, value):
    r = candidate(); r[field] = value
    assert not eligible(baseline(), r)


def test_no_development_or_late_in_selection():
    for window in ('development', 'late'):
        r = candidate(); r['scores'][window] = metrics(.01)
        assert not eligible(baseline(), r)
    assert select_training_candidate(baseline(), []) is None


def test_missing_or_bad_baseline():
    b = baseline(); del b['first']['crest_error_db']
    assert not eligible(b, candidate())
    assert not eligible(baseline(), candidate(), True)


def test_stable_tie_and_no_mutation():
    a, b = candidate(key='a'), candidate(key='b')
    old = copy.deepcopy([a,b])
    assert select_training_candidate(baseline(), [b,a]) is a
    assert [a,b] == old
