import copy, json, base64
import numpy as np
import pytest
from covariance_roles import covariance_roles,_nnls
from reference_preparation import RATE,ROLES,prepare_song
from one_shot_pipeline import neutral,append_native
from structural_ablation import variants
from unified_workflow import match


def test_nnls_signed_features():
    a=np.array([[1.,.2],[-.3,.8],[.1,-.5]])
    want=np.array([[.6,.1],[.3,1.]])
    got=_nnls(a,a@want,np.ones_like(want))
    np.testing.assert_allclose(got,want,atol=1e-5)


def test_covariance_role_geometry():
    t=np.arange(3*RATE)/RATE
    a=(.05*np.sin(2*np.pi*223*t)[:,None]*np.array([[1.,.3]])).astype('f')
    b=(.05*np.sin(2*np.pi*391*t)[:,None]*np.array([[.3,1.]])).astype('f')
    x=a+b;refs={'lead':a[:RATE],'doubles':b[:RATE]}
    r=covariance_roles(x,RATE,refs)
    assert set(r)==set(ROLES) and all(v.shape==x.shape and np.isfinite(v).all() for v in r.values())
    assert not np.any(r['adlibs']) and not np.any(r['harmonies'])
    assert np.mean((r['lead']-a)**2)<np.mean((x-a)**2)
    _,s,m=prepare_song(x,RATE,vocal_backend=lambda *_:x,role_references=refs,covariance_guidance=True)
    np.testing.assert_allclose(sum(s[k] for k in ROLES)+s['unassigned_vocals']+s['instrumental'],x,atol=1e-7)
    assert m['covariance_guidance'] and not m['ground_truth_verified']
    with pytest.raises(ValueError):prepare_song(x,RATE,covariance_guidance=True)
    with pytest.raises(ValueError):prepare_song(x,RATE,vocal_backend=lambda *_:x,role_references=refs,covariance_guidance=True,spatial_guidance=True)
    with pytest.raises(ValueError):covariance_roles(x,RATE,{'unknown':a})


def test_structural_ablation_preserves_bank_and_other_slots():
    mat=np.full((4,12),.01,np.float32);d=append_native(neutral(True),mat,kind=4);old=copy.deepcopy(d)
    rows=list(variants(d));assert len(rows)==4 and d==old
    for label,v in rows:
        assert v['globals']==d['globals'] and v['chain'][1:]==d['chain'][1:]
        st=json.loads(v['chain'][0]['nativeMatchState']);a=np.frombuffer(base64.b64decode(st['recipe']['root']['coefficients_f32le']),dtype='<f4').reshape(4,12)
        np.testing.assert_array_equal(a[:,:2],mat[:,:2]);assert np.all(np.abs(a)<=np.abs(mat))
    assert not list(variants(neutral(True)))


def test_pitch_room_swap_only_known_stages():
    d=neutral(True)
    for i,k in enumerate((19,30,18)):
        d['chain'][i].update(enabled=True,type=k,wet=1.)
    old=copy.deepcopy(d);rows=list(variants(d));assert len(rows)==1 and d==old
    v=rows[0][1];assert [s['type'] for s in v['chain'][:3]]==[19,18,30];assert [s['slotId'] for s in v['chain']]==list(range(16));assert v['globals']==d['globals']


def test_new_flags_restricted():
    x=np.ones((3*RATE,2),np.float32)*.01
    with pytest.raises(ValueError):match(x,x,lambda *_:x,kind='style',structural_evidence=True)
    with pytest.raises(ValueError):match(x,x,lambda *_:x,kind='style',covariance_guidance=True)


def test_shared_metric_is_legacy_reexport():
    from skell_sound_match._shared_match import paired_metric as a
    from skell_sound_match.wav_only import vocal_knob_search as b
    assert a._features is b._features and a._score is b._score and a.Window is b.Window
    x=np.random.default_rng(14).normal(0,.03,(3*RATE,2)).astype('f')
    r=a._features(x,RATE,a.Window(0,3));assert a._score(r,r)['score']==0
