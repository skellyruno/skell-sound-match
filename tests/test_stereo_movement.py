import numpy as np
import pytest
from skell_sound_match.wav_only.stereo_movement import track,fit_gain,envelope

def test_known_delay_and_pan():
    a=np.random.default_rng(91).normal(0,.1,12000)
    x=np.column_stack((np.r_[np.zeros(11),a[:-11]],a*.5))
    r=track(x)
    assert abs(np.median(r['apparent_lag_ms'])-11000/44100)<.005
    assert abs(np.median(r['ild_db'])-20*np.log10(2))<.15
    assert np.median(r['confidence'])>.98

def test_silence_has_no_confidence():
    r=track(np.zeros((4000,2)))
    assert not r['confidence'].any()
    assert all(np.isfinite(v).all()for v in r.values())

def test_periodic_prediction_on_later_time():
    t=np.arange(0,5,.01);db=2+4*np.sin(2*np.pi*2.1*t)
    m=fit_gain(t,db,np.ones(len(t)))[0]
    assert abs(m['hz']-2.1)<1e-10
    predicted=20*np.log10(envelope(441000,m))[220500::441]
    truth=2+4*np.sin(2*np.pi*2.1*np.arange(5,10,.01))
    assert np.sqrt(np.mean((predicted-truth)**2))<.15

@pytest.mark.parametrize('kwargs',[dict(rate=0),dict(window=1),dict(hop=0),dict(hop=3000)])
def test_invalid_geometry(kwargs):
    with pytest.raises(ValueError):track(np.zeros((5000,2)),**kwargs)

@pytest.mark.parametrize('kind',['nan','negative','unordered'])
def test_invalid_evidence(kind):
    t=np.arange(100,dtype=float);v=np.zeros(100);w=np.ones(100)
    if kind=='nan':v[0]=np.nan
    if kind=='negative':w[0]=-1
    if kind=='unordered':t[0]=100
    with pytest.raises(ValueError):fit_gain(t,v,w)

def test_invalid_model_and_empty_replay():
    m=dict(hz=1.,coefficients=[0.]*9)
    assert envelope(0,m).size==0
    with pytest.raises(ValueError):envelope(100,{**m,'coefficients':[0.]})
    with pytest.raises(ValueError):envelope(100,{**m,'hz':float('nan')})
