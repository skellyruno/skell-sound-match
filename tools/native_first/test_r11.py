import numpy as np
import pytest
from reference_preparation import audio, profile, prepare_song, separation_quality, RATE, ROLES
from temporal_fit import fit_temporal, envelope_node
from unified_workflow import style_features, style_score, Window, match


def fixture_audio(seconds=3):
    rng=np.random.default_rng(128); t=np.arange(RATE*seconds)/RATE
    x=(.05*np.sin(2*np.pi*193*t)+.01*rng.normal(size=len(t)))*(.5+.4*np.sin(2*np.pi*2.3*t))
    return np.column_stack([x,.85*x]).astype('f')


def test_identity_descriptor_and_invalid_geometry():
    x=fixture_audio();d=style_features(x,RATE,Window(0,3));assert style_score(d,d)['score']==0
    assert 0 < profile(x)['active_fraction']<=1
    with pytest.raises(ValueError): audio(x[:,0])
    with pytest.raises(ValueError): match(x,x,lambda *_:x,kind='paired')


def test_stem_residual_preserves_vocal_estimate():
    v=fixture_audio();b=.04*np.roll(v,53,axis=0);mix=v+b
    def split(x,sr):return {k:x*(.5 if k=='lead' else .1) for k in ROLES}
    y,stems,m=prepare_song(mix,RATE,separator=split,vocal_backend=lambda x,r:v)
    np.testing.assert_array_equal(y,v)
    np.testing.assert_allclose(sum(stems[k] for k in ROLES)+stems['unassigned_vocals']+stems['instrumental'],mix,atol=1e-7)
    assert m['ground_truth_verified'] is False and m['paired'] is False
    assert np.max(abs(stems['unassigned_vocals']))>0
    with pytest.raises(ValueError):prepare_song(mix,RATE,separator=split,vocal_backend=lambda x,r:v[:-1])


def test_quality_rejects_bad_estimate():
    v=fixture_audio();t=np.arange(len(v))/RATE;b=np.repeat((.1*np.sin(2*np.pi*89*t))[:,None],2,axis=1)
    better=separation_quality(v+.1*b,v,b);worse=separation_quality(v+b,v,b)
    assert better['improvement_db']>19 and better['projected_leakage_db']<worse['projected_leakage_db']
    with pytest.raises(ValueError):separation_quality(v[:-1],v,b)


def test_state_balance_bounded_and_deterministic():
    x=fixture_audio();y=x*np.clip((.02/(np.abs(x)+.01))**.15,.5,1.5)
    a=fit_temporal(x,y,smooth_ms=12,state_balanced=True)
    np.testing.assert_array_equal(a,fit_temporal(x,y,smooth_ms=12,state_balanced=True))
    assert len(a)==6 and np.max(np.abs(a))<=6
    assert len(envelope_node(a,12)['weights'])==12
