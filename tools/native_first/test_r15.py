import copy
import numpy as np
import pytest
from spatial_roles import spatial_roles
from reference_preparation import RATE,ROLES,prepare_song
from formant_evidence import variants,formant_evidence
from pitch_evidence import pitch_start
from one_shot_pipeline import neutral
from unified_workflow import match


def test_spatial_geometry_and_reconstruction():
    t=np.arange(3*RATE)/RATE
    a=(.05*np.sin(2*np.pi*223*t)[:,None]*np.array([[1.,.3]])).astype('f')
    b=(.05*np.sin(2*np.pi*391*t)[:,None]*np.array([[.3,1.]])).astype('f')
    x=a+b;refs={'lead':a[:RATE],'doubles':b[:RATE]}
    r=spatial_roles(x,RATE,refs)
    assert set(r)==set(ROLES) and all(v.shape==x.shape and np.isfinite(v).all() for v in r.values())
    assert not np.any(r['adlibs']) and not np.any(r['harmonies'])
    assert np.mean((r['lead']-a)**2)<np.mean((x-a)**2)
    _,s,m=prepare_song(x,RATE,vocal_backend=lambda *_:x,role_references=refs,spatial_guidance=True)
    np.testing.assert_allclose(sum(s[k] for k in ROLES)+s['unassigned_vocals']+s['instrumental'],x,atol=1e-7)
    assert m['spatial_guidance'] and not m['ground_truth_verified']
    with pytest.raises(ValueError):prepare_song(x,RATE,spatial_guidance=True)


def test_formant_coordinates_preserve_rack():
    d=pitch_start(neutral(True),-12,-6);old=copy.deepcopy(d)
    rows=list(variants(d,{'semitones':-2.}));assert len(rows)==3 and d==old
    for _,q in rows:
        assert q['globals']==d['globals'] and q['chain'][1:]==d['chain'][1:]
        assert q['chain'][0]['params'][0]==d['chain'][0]['params'][0]
        assert q['chain'][0]['params'][2:]==d['chain'][0]['params'][2:]
    assert not list(variants(d,None))
    with pytest.raises(ValueError):list(variants(d,{'semitones':99}))
    with pytest.raises(ValueError):formant_evidence(np.zeros((10,2)),np.zeros((10,2)))


def test_new_flags_are_explicit(monkeypatch):
    from test_r11 import fixture_audio
    import unified_search
    x=fixture_audio();calls=[]
    def fake(*args,**kw):calls.append(kw);return b'fake',{}
    monkeypatch.setattr(unified_search,'search',fake)
    match(x,x,lambda *_:x,kind='paired',same_take=True,formant_evidence=True)
    assert calls[0]['r1_formant_evidence']
    with pytest.raises(ValueError):match(x,x,lambda *_:x,kind='style',formant_evidence=True)
