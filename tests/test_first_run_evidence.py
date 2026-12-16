import numpy as np
import pytest
from skell_sound_match.first_run_evidence import direct_dynamics_evidence

SR=44100

def pair(kind):
    rng=np.random.default_rng(42)
    n=882
    levels=np.tile(np.linspace(-65,-6,80),3)
    x=rng.normal(size=(len(levels),n,2))
    x*=10**(levels[:,None,None]/20)/np.sqrt(np.mean(x*x,axis=(1,2)))[:,None,None]
    g=np.full(len(levels),3.)
    if kind in ('compression','combined'):g-=.6*np.maximum(levels+25,0)
    if kind in ('expansion','combined'):g-=1.2*np.maximum(-45-levels,0)
    y=x*10**(g[:,None,None]/20)
    return x.reshape(-1,2),y.reshape(-1,2)

@pytest.mark.parametrize('kind',['gain','compression','expansion','combined'])
def test_models(kind):
    x,y=pair(kind);r=direct_dynamics_evidence(x,y,SR)
    assert r['model']==kind
    assert r['validation_gain_mae_db']<1.5
    assert r['promotion'] is False
    if kind!='gain':assert r['validation_gain_mae_db']<r['baseline_gain_mae_db']

def test_uncorrelated():
    x,y=pair('gain');y=np.roll(y,300,axis=0)
    r=direct_dynamics_evidence(x,y,SR)
    assert r['status']=='insufficient_direct_evidence'
    assert r['parameters'] is None
    assert 'investigate_tone_nonlinear_or_wet_residual' in r['routing_hints']

def test_tail_not_gate():
    x,y=pair('gain');x[-SR:]=0
    r=direct_dynamics_evidence(x,y,SR)
    assert 'investigate_tail_or_noise_before_gate' in r['routing_hints']
    assert 'test_native_expander' not in r['routing_hints']

@pytest.mark.parametrize('invalid',['shape','nan','short','rate'])
def test_invalid(invalid):
    x,y=pair('gain');sr=SR
    if invalid=='shape':y=y[:-1]
    if invalid=='nan':y[0,0]=np.nan
    if invalid=='short':x,y=x[:100],y[:100]
    if invalid=='rate':sr=0
    with pytest.raises(ValueError):direct_dynamics_evidence(x,y,sr)
