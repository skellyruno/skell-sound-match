import copy
import numpy as np
import pytest
from training_guard import GuardedRefinement,training_regressions,TOLERANCES
from one_shot_pipeline import neutral
from native_package_io import encode,decode
from skell_sound_match.wav_only.vocal_knob_search import _features,_score,Window

def test_relative_component_guard():
    base={k:{m:1. for m in TOLERANCES} for k in ('all','first','last')}
    q=copy.deepcopy(base);q['all']['score']=.1;q['last']['envelope_mae_db']=1.11;q['first']['gain_to_match_db']=-1.21
    assert training_regressions(base,q)==['first/gain_to_match_db','last/envelope_mae_db']
    q['first']['gain_to_match_db']=float('nan')
    with pytest.raises(ValueError):training_regressions(base,q)

def test_exploration_not_final_selection():
    t=np.arange(88200)/44100
    a=np.column_stack((.05*np.sin(2*np.pi*220*t),.04*np.sin(2*np.pi*220*t))).astype('float32')
    def render(raw):return a*10**(decode(raw)['globals']['outputDb']/20)
    p=GuardedRefinement(a,render,_features,_score,Window,8)
    d=neutral();d['globals']['outputDb']=6.;locked=p.offer('locked',encode(d),'root');d['globals']['outputDb']=0.;q=p.offer('unity',encode(d),'root');f,r=p.freeze();assert f.raw==q.raw and r['eligible_rank']<locked.rank and p.calls==3

def test_anchor_required():
    t=np.arange(88200)/44100;a=np.column_stack((np.sin(2*np.pi*220*t),np.sin(2*np.pi*220*t))).astype('float32')*.03
    p=GuardedRefinement(a,lambda raw:a,_features,_score,Window,8)
    with pytest.raises(ValueError,match='anchor'):p.offer('not-locked',encode(neutral()),'root')
    with pytest.raises(RuntimeError):p.freeze()

def test_reject_lucky_score_with_component_regression():
    # Synthetic metric callback isolates tournament decision from DSP behaviour.
    t=np.arange(88200)/44100;a=np.column_stack((np.sin(2*np.pi*220*t),np.sin(2*np.pi*220*t))).astype('float32')*.03
    def render(raw):return a*(1+decode(raw)['globals']['outputDb']/10)
    def features(y,sr,w):return float(np.max(np.abs(y)))
    def score(ref,cand):
        d={m:0. for m in TOLERANCES};ratio=cand/ref
        if ratio<1.15:d.update(score=1.,envelope_mae_db=.1)
        else:d.update(score=.1,envelope_mae_db=1.)
        return d
    p=GuardedRefinement(a,render,features,score,Window,8);d=neutral();locked=p.offer('locked',encode(d),'root');d['globals']['outputDb']=3.;q=p.offer('lucky',encode(d),'root');assert p.survivors[0].raw==q.raw and p.eligible.raw==locked.raw
    f,r=p.freeze();assert f.raw==locked.raw and r['eligible_rank']>r['exploration_rank']

def test_finish_preserves_eligible_bytes():
    t=np.arange(88200)/44100;a=np.column_stack((np.sin(2*np.pi*220*t),np.sin(2*np.pi*220*t))).astype('float32')*.03
    p=GuardedRefinement(a,lambda raw:a,_features,_score,Window,8)
    q=p.offer('locked',encode(neutral()),'root');raw,r=p.finish()
    assert raw==q.raw and r['calibration_skipped'] and r['selected_sha256']==r['eligible_sha256'] and p.calls==2

def test_bad_metrics_do_not_corrupt_survivor():
    t=np.arange(88200)/44100;a=np.column_stack((np.sin(2*np.pi*220*t),np.sin(2*np.pi*220*t))).astype('float32')*.03
    def render(raw):return a*(1+decode(raw)['globals']['outputDb']/10)
    def features(y,sr,w):return float(np.max(np.abs(y)))
    def score(ref,cand):
        d={m:0. for m in TOLERANCES};d['score']=1. if cand/ref<1.15 else .1
        if cand/ref>=1.15:d['width_error_db']=float('nan')
        return d
    p=GuardedRefinement(a,render,features,score,Window,8);d=neutral();q=p.offer('locked',encode(d),'root');d['globals']['outputDb']=3.
    with pytest.raises(ValueError,match='invalid training metrics'):p.offer('invalid',encode(d),'root')
    assert p.survivors[0].raw==q.raw and p.eligible.raw==q.raw and not p.rows[-1]['training_eligible']
