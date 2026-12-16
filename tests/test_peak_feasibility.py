import pytest
from skell_sound_match.peak_feasibility import trim_proposal


def proposal(**kw):
    args=dict(gain_error_db=-3.,loudness_delta_lu=-3.,nominal_peak_dbtp=-8.,stress_peak_dbtp=-6.,current_trim_db=-5.)
    return trim_proposal(**dict(args,**kw))


def test_feasible_gain():
    r=proposal();assert r['feasible'] and r['delta_db']==3. and r['proposed_trim_db']==-2.
    assert r['predicted_only'] and not r['promotion']


def test_peak_conflict():
    r=proposal(stress_peak_dbtp=2.)
    assert not r['feasible'] and r['status']=='requires_dynamic_peak_control'
    assert r['delta_db']==-3.25 and r['peak_loudness_gap_db']==5.25


def test_control_limit():
    r=proposal(current_trim_db=-24.,stress_peak_dbtp=2.)
    assert r['delta_db'] is None and r['status']=='trim_range_exhausted'


def test_conflicting_loudness():
    r=proposal(gain_error_db=-3.,loudness_delta_lu=3.)
    assert not r['feasible'] and r['gain_loudness_conflict']


def test_nominal_can_be_worse():
    r=proposal(nominal_peak_dbtp=0.,stress_peak_dbtp=-4.)
    assert r['delta_db']==-1.25


@pytest.mark.parametrize('v',[float('nan'),float('inf'),True,None])
def test_invalid(v):
    with pytest.raises(ValueError):proposal(stress_peak_dbtp=v)


def test_bad_bounds():
    with pytest.raises(ValueError):proposal(trim_min_db=2.)
