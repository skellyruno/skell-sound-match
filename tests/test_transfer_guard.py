import pytest
from skell_sound_match.transfer_guard import classify

H=lambda c:c*64
P={'preset_sha256':H('a'),'known_dry_pcm_sha256':[H('b')],'known_main_pcm_sha256':[H('c')],'whole_main_error':.65}
Q={'preset_sha256':H('a'),'dry_pcm_sha256':H('d'),'main_pcm_sha256':H('e'),'same_take':True,'same_main_preset':True,'aligned':True,'fresh_take_confirmed':True}
M={'score':.68,'nominal_peak':-3.,'stress_peak':-1.2,'repeat_exact':True}

def test_transfer():
    r=classify(P,Q,M);assert r['independent'] and r['within_archived_error_plus_0_05'] and r['peak_and_repeat_pass'] and not r['promotion_approved']

@pytest.mark.parametrize('k,v',[('dry_pcm_sha256',H('b')),('main_pcm_sha256',H('c'))])
def test_old_pcm(k,v):
    assert classify(P,dict(Q,**{k:v}),M)['status']=='archived_replay'

@pytest.mark.parametrize('k',['same_take','same_main_preset','aligned'])
def test_attestation(k):
    assert classify(P,dict(Q,**{k:False}),M)['status']=='pairing_unverified'

def test_no_reference():
    assert classify(P,dict(Q,main_pcm_sha256=None))['score'] is None
    with pytest.raises(ValueError):classify(P,dict(Q,main_pcm_sha256=None),M)

def test_freshness():
    assert classify(P,dict(Q,fresh_take_confirmed=False),M)['status']=='freshness_unverified'

def test_frozen():
    with pytest.raises(ValueError):classify(P,dict(Q,preset_sha256=H('f')),M)

def test_registry():
    with pytest.raises(ValueError):classify(dict(P,known_dry_pcm_sha256=[]),Q,M)

@pytest.mark.parametrize('m',[{'score':float('nan')},{'score':-1.},{'nominal_peak':float('inf')}])
def test_bad_metric(m):
    with pytest.raises(ValueError):classify(P,Q,dict(M,**m))

def test_regression():
    assert not classify(P,Q,dict(M,score=.9))['within_archived_error_plus_0_05']
    assert not classify(P,Q,dict(M,stress_peak=-.5))['peak_and_repeat_pass']


def test_unknown_baseline():
    r=classify(dict(P,whole_main_error=None),Q,M)
    assert r['independent'] and r['delta'] is None and r['within_archived_error_plus_0_05'] is None

def test_cross_role_old_pcm():
    assert classify(P,dict(Q,dry_pcm_sha256=H('c')),M)['status']=='archived_replay'

@pytest.mark.parametrize('identity',[H('b'),H('d')])
def test_same_pcm_is_not_a_processed_main(identity):
    with pytest.raises(ValueError,match='identical PCM'):
        classify(P,dict(Q,dry_pcm_sha256=identity,main_pcm_sha256=identity),M)
