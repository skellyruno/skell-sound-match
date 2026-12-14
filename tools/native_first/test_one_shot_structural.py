import numpy as np
import pytest
from one_shot_structural import search,structures
from architecture_evidence import seeds
from native_package_io import decode
from skell_sound_match.wav_only.vocal_knob_search import _features,_score,Window


def ev(pitch=None,wet=True):
    return dict(compression_slope=.7,active_input_db=-24.,pitch=pitch,wet_evidence=wet,wide_evidence=wet,high_mid_delta_db=-5.)


def test_structure_order_and_frozen_gate_policy():
    e=ev({'semitones':-12.})
    original=dict(seeds(e));menu=dict(structures(e));assert len(menu)==9
    assert list(menu)[:3]==['pitch-room-0.0','pitch-room--6.0','pitch-room--12.0']
    for k,v in original.items():assert menu[k]==v
    for k,v in menu.items():
        if k.endswith('-long'):
            base=original[k[:-5]];assert base['globals']==v['globals']
            assert base['chain'][:2]==v['chain'][:2] and v['chain'][2]['type']==18
            assert v['chain'][2]['wet']==.85 and base['chain'][2]['wet']==.65


def test_non_pitch_candidates_retain_drive_and_dark():
    e=ev(None,False);assert dict(structures(e))==dict(seeds(e))
    e=ev();a=dict(structures(e));assert list(a)[:4]==['room','chorus','chorus-room','room-chorus']
    assert all(k in a for k in ('room-long','chorus-room-long','drive-0.65','drive-dark-0.35'))


def test_cold_start_budget_and_exact_package():
    rng=np.random.default_rng(31);t=np.arange(88200)/44100
    a=((.04*np.sin(2*np.pi*220*t)+.008*rng.normal(size=len(t)))*np.repeat(np.linspace(.3,1,20),4410)).astype('float32')
    x=np.column_stack((a,a));rendered=[]
    def render(raw):
        d=decode(raw);rendered.append(raw)
        assert [s['slotId'] for s in d['chain']]==list(range(16))
        return x*10**(d['globals']['outputDb']/20)
    raw,r=search(x,x,render,_features,_score,Window,max_renders=24)
    assert raw in rendered and len(rendered)==r['native_training_renders']<=24
    assert r['root_families']>=1 and r['structural_candidates']>=1
    assert not r['independent'] and not r['promotion']
    assert any(row['label'].startswith('root-') for row in r['rows'])


def test_invalid_and_sparse_rejected_before_render():
    a=np.zeros((88200,2));a[-2000:]=.1
    def render(raw):raise AssertionError('unexpected native render')
    with pytest.raises(ValueError,match='insufficient'):search(a,a,render,None,None,None,max_renders=24)
    with pytest.raises(ValueError,match='budget'):search(a,a,render,None,None,None,max_renders=23)
