import hashlib
import numpy as np
import pytest
from scipy import signal
from test_r11 import fixture_audio
from unified_workflow import style_native,match,_consensus
from temporal_fit import fit_temporal
from guided_vocal import estimate_vocals_adaptive
from reference_preparation import RATE,profile,role_quality
from separator_backend import estimate_native


def test_multitake_geometry_and_budget():
    x=fixture_audio(3);z=fixture_audio(4)*.8;t=fixture_audio(5);calls=[]
    def render(raw,v):
        calls.append(len(v));return v.copy()
    _,r=style_native(x,t,render,extra_sources=(z,),max_renders=8)
    assert r['reference_frames']==5*RATE and r['training_takes']==2
    assert r['frames_per_take']==3*RATE and r['processor_invocations']==len(calls)==2*r['native_training_renders']
    assert all(n==3*RATE for n in calls) and not r['promotion']
    np.testing.assert_array_equal(_consensus([[1,-2,1,0],[2,-1,-1,2]]),[1,-1,0,0])
    with pytest.raises(ValueError):match(x,x,render,kind='paired',same_take=True,extra_sources=(z,))


def test_phrase_balance_bounded():
    x=fixture_audio(3);t=x*np.clip((abs(x)+.01)**.15,.3,1.)
    a=fit_temporal(x,t,smooth_ms=12,state_balanced=True,phrase_balanced=True)
    np.testing.assert_array_equal(a,fit_temporal(x,t,smooth_ms=12,state_balanced=True,phrase_balanced=True))
    assert len(a)==6 and np.max(abs(np.asarray(a)))<=6


def test_pitch_and_roles():
    n=3*RATE;t=np.arange(n)/RATE
    x=np.repeat((.05*np.sin(2*np.pi*200*t))[:,None],2,axis=1).astype('f')
    y=np.repeat((.04*np.sin(2*np.pi*330*t))[:,None],2,axis=1).astype('f')
    b=np.repeat((.04*np.sin(2*np.pi*80*t))[:,None],2,axis=1).astype('f')
    pr=profile(x);assert 190<pr['pitch_estimate_hz_p10_p50_p90'][1]<210
    q=role_quality({'lead':x+.1*y,'adlibs':y+.1*x},{'lead':x,'adlibs':y},b)
    assert q['lead']['si_sdr_db']>15 and q['adlibs']['si_sdr_db']>15
    with pytest.raises(ValueError):role_quality({'lead':x},{'adlibs':y},b)


def test_adaptive_deterministic_and_input_checks():
    x=fixture_audio(3);t=np.arange(len(x))/RATE;narrow=np.repeat((.04*np.sin(2*np.pi*80*t))[:,None],2,axis=1).astype('f')
    b=narrow+np.repeat((.02*np.sin(2*np.pi*113*t)+.012*np.sin(2*np.pi*7000*t))[:,None],2,axis=1).astype('f')
    with pytest.raises(ValueError):estimate_vocals_adaptive(x+narrow,RATE,narrow)
    y=estimate_vocals_adaptive(x+b,RATE,b)
    assert y.shape==x.shape and np.isfinite(y).all()
    np.testing.assert_array_equal(y,estimate_vocals_adaptive(x+b,RATE,b))
    with pytest.raises(ValueError):estimate_vocals_adaptive(x,48000,b)
    with pytest.raises(ValueError):estimate_vocals_adaptive(x,RATE,np.zeros_like(b))


@pytest.mark.parametrize('mode,latency',[('classical',1024),('tiny',2880)])
def test_pinned_separator_adapter_mock(tmp_path,monkeypatch,mode,latency):
    from types import SimpleNamespace
    import separator_backend as sb
    exe=tmp_path/'fixture';exe.write_bytes(b'test-only');sha=hashlib.sha256(exe.read_bytes()).hexdigest()
    def run(args,**kw):
        from pathlib import Path
        x=np.fromfile(args[1],dtype='<f4').reshape(-1,2)
        if mode=='classical':x=x[:-latency]
        x=np.pad(x,((latency,0),(0,0)))
        for i,v in enumerate((.6,.3,.1)):np.asarray(x*v,dtype='<f4').tofile(args[2+i])
        return SimpleNamespace(returncode=0,stdout='',stderr='')
    monkeypatch.setattr(sb.subprocess,'run',run)
    x=fixture_audio(3);y=estimate_native(x,RATE,exe,sha,mode=mode)
    assert y.shape==x.shape
    expected=signal.resample_poly(signal.resample_poly(x,160,147,axis=0)*.7,147,160,axis=0)[:len(x)]
    np.testing.assert_allclose(y,expected,atol=1e-6)
    with pytest.raises(ValueError):estimate_native(x,RATE,exe,'wrong',mode=mode)
