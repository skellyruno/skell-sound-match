import copy,base64,json
import numpy as np
import pytest
from reference_preparation import RATE,ROLES,prepare_song
from nonlinear_sensitivity import scaled_groups,fit_tangent
from one_shot_pipeline import neutral,append_native
from unified_workflow import match


def test_group_calibration_is_bounded_and_immutable():
    m=np.full((8,12),.01,np.float32);d=append_native(neutral(True),m,kind=4);old=copy.deepcopy(d)
    x=scaled_groups(d,0,[.8,1.2,1.]);assert d==old and x['globals']==d['globals'] and x['chain'][1:]==d['chain'][1:]
    r=json.loads(x['chain'][0]['nativeMatchState'])['recipe']['root'];q=np.frombuffer(base64.b64decode(r['coefficients_f32le']),dtype='<f4').reshape(8,12)
    np.testing.assert_allclose(q[:,2:6],m[:,2:6]*.8,rtol=2e-7);np.testing.assert_allclose(q[:,6:10],m[:,6:10]*1.2,rtol=2e-7);np.testing.assert_array_equal(q[:,:2],m[:,:2])
    with pytest.raises(ValueError):scaled_groups(d,0,[0.,1.,1.])
    with pytest.raises(ValueError):scaled_groups(d,0,[np.nan,1.,1.])


def test_probe_fit_recovers_synthetic_direction():
    t=np.arange(2*RATE)/RATE; rng=np.random.default_rng(17)
    x=np.column_stack([.05*np.sin(2*np.pi*220*t)]*2)
    g=[np.column_stack([.04*np.sin(2*np.pi*f*t)]*2) for f in (480,1750,5900)]
    y=x+sum(g);target=y-.3*g[0]+.2*g[1]-.2*g[2]
    c=fit_tangent(y,target,[y-.2*v for v in g]);assert c is not None and c[0]<1 and c[1]>1 and c[2]<1
    assert np.max(abs(c-1))<=.4+1e-8
    with pytest.raises(ValueError):fit_tangent(y,target,[y]*2)


def test_nuisance_reference_improves_separation_and_preserves_residual():
    t=np.arange(3*RATE)/RATE
    def tone(f,pan):return (.05*np.sin(2*np.pi*f*t)[:,None]*np.asarray(pan)).astype('f')
    a,b,n=tone(223,[1.,.3]),tone(391,[.3,1.]),tone(880,[.8,.8]);x=a+b+n;refs={'lead':a[:RATE],'doubles':b[:RATE]}
    _,s0,_=prepare_song(x,RATE,vocal_backend=lambda x,r:x,role_references=refs,covariance_guidance=True)
    _,s,m=prepare_song(x,RATE,vocal_backend=lambda x,r:x,role_references=refs,covariance_guidance=True,role_noise_context=n[:RATE])
    np.testing.assert_allclose(sum(s[k] for k in ROLES)+s['unassigned_vocals']+s['instrumental'],x,atol=1e-7)
    assert m['role_noise_dictionary_used'] and m['role_noise_context_supplied'] and not m['ground_truth_verified']
    assert np.mean((s['lead']-a)**2)<=np.mean((s0['lead']-a)**2)+1e-6
    with pytest.raises(ValueError):prepare_song(x,RATE,role_noise_context=n)
    with pytest.raises(ValueError):match(x,x,lambda *_:x,kind='style',role_noise_context=n)


def test_silent_context_is_not_forced_into_dictionary():
    t=np.arange(3*RATE)/RATE;x=(.05*np.sin(2*np.pi*220*t)[:,None]*np.ones((1,2))).astype('f')
    _,_,m=prepare_song(x,RATE,vocal_backend=lambda x,r:x,role_references={'lead':x[:RATE]},covariance_guidance=True,role_noise_context=np.zeros((RATE,2),dtype='f'))
    assert m['role_noise_context_supplied'] and not m['role_noise_dictionary_used']
