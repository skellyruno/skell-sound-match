import numpy as np
import pytest
from architecture_search import search
from native_package_io import decode
from skell_sound_match.wav_only.vocal_knob_search import _features,_score,Window

@pytest.fixture
def audio():
    rng=np.random.default_rng(91);t=np.arange(88200)/44100
    a=(.05*np.sin(2*np.pi*220*t)+.01*rng.normal(size=len(t)))*np.repeat(np.linspace(.3,1.,20),4410)
    return np.column_stack((a,a)).astype('float32')

def test_budget_and_native_package_contract(audio):
    rendered=[]
    def render(raw):
        d=decode(raw);rendered.append(raw);assert len(d['chain'])==16 and [s['slotId'] for s in d['chain']]==list(range(16))
        return audio*10**(d['globals']['outputDb']/20)
    raw,r=search(audio,audio,render,_features,_score,Window,max_renders=16)
    assert raw in rendered and len(rendered)==r['native_training_renders']<=16
    assert any(row['label'].startswith('coherent-root') for row in r['rows']) and not r['promotion'] and not r['independent']

def test_sparse_source_rejected_before_render(audio):
    x=audio.copy();x[:-3000]=0
    def render(raw):raise AssertionError('must abstain before native render')
    with pytest.raises(ValueError,match='insufficient active'):search(x,audio,render,_features,_score,Window,max_renders=16)

def test_invalid_budget(audio):
    with pytest.raises(ValueError):search(audio,audio,None,None,None,None,max_renders=15)
