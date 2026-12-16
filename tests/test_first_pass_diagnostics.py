import numpy as np
import pytest
from skell_sound_match.first_pass_diagnostics import raw_diagnostics,select_first_pass

SR=44100
@pytest.fixture
def tone():
    t=np.arange(SR)/SR; a=.1*np.sin(2*np.pi*440*t); a[:SR//4]=0
    return np.column_stack([a,a])
def test_identity(tone):
    r=raw_diagnostics(tone,tone,SR)
    assert r['gain_error_db']==r['raw_envelope_mae_db']==r['quiet_excess_db']==0
    assert r['sample_correlation']==pytest.approx(1)
def test_gain(tone):
    r=raw_diagnostics(tone,tone*.5,SR)
    assert r['gain_error_db']==pytest.approx(-6.0206,abs=.001)
    assert r['active_envelope_mae_db']==pytest.approx(6.0206,abs=.001)
def test_polarity(tone):
    r=raw_diagnostics(tone,-tone,SR)
    assert r['gain_error_db']==0 and r['sample_correlation']==pytest.approx(-1)
def test_quiet_leak(tone):
    a=tone.copy();a[:SR//4]=.001
    assert raw_diagnostics(tone,a,SR)['quiet_excess_db']>10
def test_wrong_shape(tone):
    with pytest.raises(ValueError):raw_diagnostics(tone,tone[:-1],SR)
def test_nan(tone):
    a=tone.copy();a[0,0]=np.nan
    with pytest.raises(ValueError):raw_diagnostics(tone,a,SR)
def test_silence():
    a=np.zeros((SR,2));r=raw_diagnostics(a,a,SR)
    assert r['sample_correlation'] is None and r['active_envelope_mae_db'] is None
@pytest.mark.parametrize('bad',[float('nan'),float('inf'),-1])
def test_invalid_score(bad):
    assert select_first_pass([dict(score=bad,gain_error_db=0,raw_envelope_mae_db=0,train_guard_pass=True)])['index'] is None
def test_gain_guard_priority():
    rows=[dict(score=.2,gain_error_db=8,raw_envelope_mae_db=8,train_guard_pass=True),dict(score=.45,gain_error_db=.3,raw_envelope_mae_db=1,train_guard_pass=True)]
    assert select_first_pass(rows)==dict(index=1,train_target_hit=True,promotion=False)
def test_fail_closed():
    assert select_first_pass([dict(score=.1,gain_error_db=0,raw_envelope_mae_db=0,train_guard_pass=False)])['index'] is None

def test_level_curve_gain(tone):
    from skell_sound_match.first_pass_diagnostics import estimate_level_curve
    knots,values=estimate_level_curve(tone,tone*.5,SR)
    assert values[0]==0 and max(values)==pytest.approx(6.0206,abs=.001)
    assert np.all(np.diff(np.array(knots)+values)>=0)
def test_level_curve_silence():
    from skell_sound_match.first_pass_diagnostics import estimate_level_curve
    a=np.zeros((SR,2))
    with pytest.raises(ValueError):estimate_level_curve(a,a,SR)
