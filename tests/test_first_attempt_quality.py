import numpy as np
import pytest
from skell_sound_match.first_attempt_quality import absolute_stereo_diagnostics, select_qualified_training

SR=44100

@pytest.fixture
def stereo():
    t=np.arange(SR)/SR
    mid=.1*np.sin(2*np.pi*220*t)
    side=.03*np.sin(2*np.pi*3000*t)
    return np.column_stack((mid+side, mid-side))


def test_absolute_level(stereo):
    r=absolute_stereo_diagnostics(stereo, stereo*.5, SR)
    assert r['gain_error_db']==pytest.approx(-6.0206,abs=.001)
    assert r['loudness_delta_lu']==pytest.approx(-6.0206,abs=.001)
    assert all(b['side_fraction_error']<1e-8 for b in r['bands'] if b['side_fraction_error'] is not None)


def test_frequency_dependent_stereo(stereo):
    mono=np.repeat(stereo.mean(axis=1)[:,None],2,axis=1)
    r=absolute_stereo_diagnostics(stereo,mono,SR)
    low=next(b for b in r['bands'] if b['low_hz']==160)
    high=next(b for b in r['bands'] if b['low_hz']==1600)
    assert low['side_fraction_error']<.001
    assert high['reference_side_fraction']>.99 and not high['candidate_active']
    assert high['side_delta_db']<-60


def test_silent_and_short_loudness(stereo):
    assert absolute_stereo_diagnostics(stereo,np.zeros_like(stereo),SR)['loudness_delta_lu'] is None
    assert absolute_stereo_diagnostics(stereo[:14000],stereo[:14000],SR)['loudness_delta_lu'] is None


def row(**updates):
    r=dict(score=.45,gain_error_db=.1,loudness_delta_lu=.2,raw_envelope_mae_db=1.,nominal_peak_dbtp=-2.,stress_peak_dbtp=-1.2,train_guard_pass=True)
    return dict(r,**updates)


def test_select_rejects_unsafe_and_prefers_real_level():
    r=select_qualified_training([row(score=.1,stress_peak_dbtp=.1),row(score=.2,loudness_delta_lu=4.),row()])
    assert r==dict(index=2,train_target_hit=True,promotion=False)


@pytest.mark.parametrize('bad',[None,float('nan'),float('inf'),True])
def test_missing_or_invalid_loudness(bad):
    assert select_qualified_training([row(loudness_delta_lu=bad)])['index'] is None


def test_strict_score_and_peak_boundary():
    assert not select_qualified_training([row(score=.5)])['train_target_hit']
    assert select_qualified_training([row(stress_peak_dbtp=-1.)])['train_target_hit']
    assert select_qualified_training([row(train_guard_pass=False)])['index'] is None
