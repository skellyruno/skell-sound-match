import numpy as np
import pytest
from multiview_tone import multiview_response

def test_identity():
    rng=np.random.default_rng(14);a=rng.normal(0,.05,(88200,2));h=multiview_response(a,a)
    assert h.shape==(1025,4) and np.allclose(h[0],[1,1,1,-1]) and np.max(abs(h[1:]))<1e-8

def test_side_independent_gain():
    rng=np.random.default_rng(15);a=rng.normal(0,.04,132300);b=rng.normal(0,.02,len(a));x=np.column_stack((a+b,a-b));y=np.column_stack((a+3*b,a-3*b));h=multiview_response(x,y)
    assert h[:,2].sum()/h[:,0].sum()>2 and np.allclose(h[:,2],-h[:,3])

def test_no_synthetic_side():
    a=np.random.default_rng(2).normal(0,.05,88200);x=np.column_stack((a,a));y=np.column_stack((a,a*.3));h=multiview_response(x,y);assert np.all(np.isfinite(h)) and np.allclose(h[:,2],-h[:,3])

def test_invalid():
    x=np.ones((88200,2));
    with pytest.raises(ValueError):multiview_response(x,x[:-1])
    with pytest.raises(ValueError):multiview_response(x,x,max_db=float('nan'))

def test_opt_in_tournament():
    from one_shot_structural import search
    from native_package_io import decode
    from skell_sound_match.wav_only.vocal_knob_search import _features,_score,Window
    rng=np.random.default_rng(31);t=np.arange(88200)/44100
    a=((.04*np.sin(2*np.pi*220*t)+.008*rng.normal(size=len(t)))*np.repeat(np.linspace(.3,1,20),4410)).astype('float32');x=np.column_stack((a,a));rendered=[]
    def render(raw):
        d=decode(raw);rendered.append(raw);return x*10**(d['globals']['outputDb']/20)
    raw,r=search(x,x,render,_features,_score,Window,max_renders=24,experimental_multiview=True)
    assert raw in rendered and len(rendered)==r['native_training_renders']<=24 and r['experimental_multiview']
    assert any('+multiview' in row['label'] for row in r['rows']) and not r['promotion']
