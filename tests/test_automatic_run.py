import itertools
import pytest
from skell_sound_match.automatic_run import automatic_run, digest

R = 'a'*64

def receipt(p, phase='training', **changes):
    return dict(dict(preset_sha256=digest(p), renderer_sha256=R, phase=phase,
                     score=.4, gain_error_db=.2, loudness_delta_lu=.3, raw_envelope_mae_db=.5,
                     nominal_peak_dbtp=-2., stress_peak_dbtp=-1.2,
                     component_guard=True, stereo_guard=True, geometry_pass=True,
                     repeat_exact=True, chronological_guard=True), **changes)


def run(ps, train=receipt, final=lambda p: receipt(p,'whole_main'), **kwargs):
    return automatic_run(ps, train, final, renderer_sha256=R, **kwargs)


def test_one_validation_and_no_duplicate_render():
    calls=[]
    def train(p):
        calls.append(p)
        return receipt(p,score=.3 if p==b'b' else .4)
    def final(p):
        calls.append(p)
        return receipt(p,'whole_main')
    r=run([b'a',b'a',b'b'],train,final)
    assert calls==[b'a',b'b',b'b']
    assert r['status']=='qualified_research' and r['preset_bytes']==b'b'
    assert r['validation_calls']==1 and not r['promotion_approved']


@pytest.mark.parametrize('change',[dict(score=.5),dict(gain_error_db=1.01),dict(loudness_delta_lu=-1.01),dict(stress_peak_dbtp=-.99),dict(component_guard=False),dict(stereo_guard=False),dict(geometry_pass=False),dict(score=float('nan')),dict(renderer_sha256='b'*64),dict(phase='whole_main')])
def test_reject_train(change):
    r=run([b'a'],lambda p:receipt(p,**change))
    assert r['status']=='no_training_match' and r['validation_calls']==0


def test_no_retry_after_validation_veto():
    calls=[]
    def final(p):
        calls.append(p)
        return receipt(p,'whole_main',repeat_exact=False)
    r=run([b'a',b'b'],final=final)
    assert r['status']=='validation_failed' and len(calls)==1 and 'preset_bytes' not in r


def test_duplicate_stream_is_bounded():
    r=run(itertools.repeat(b'a'),max_proposals=2,max_attempts=5)
    assert r['attempts']==5 and r['unique']==1


def test_error_is_recorded():
    def fail(p):
        raise RuntimeError('private path')
    r=run([b'a'],train=fail)
    assert r['rows'][0]['error']=='RuntimeError' and r['validation_calls']==0


def test_mismatched_frozen_receipt():
    r=run([b'a'],final=lambda p:receipt(b'b','whole_main'))
    assert r['status']=='validation_failed' and r['whole_main_score'] is None


def test_bad_bounds():
    with pytest.raises(ValueError):run([b'a'],max_proposals=10,max_attempts=3)
