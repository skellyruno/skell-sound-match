import hashlib
import numpy as np
import pytest
from unified_search import Tournament,neutral,encode,decode
from skell_sound_match.wav_only.vocal_knob_search import _features,_score,Window

@pytest.fixture
def audio():
    t=np.arange(88200)/44100
    return np.column_stack((.05*np.sin(2*np.pi*220*t),.04*np.sin(2*np.pi*220*t))).astype('float32')

def test_reject_calibration_when_native_character_changes(audio):
    def render(raw):
        g=decode(raw)['globals']['outputDb']
        if abs(g)<.02:return np.roll(audio,11025,axis=0)*np.linspace(.05,2.,len(audio))[:,None]
        return audio*10**(g/20)
    p=Tournament(audio,render,_features,_score,Window,8);d=neutral();d['globals']['outputDb']=6.;q=p.offer('seed',encode(d),'root');raw,r=p.finish()
    assert raw==q.raw and not r['calibration_accepted'] and r['final_rank']==q.rank and r['train']==q.metrics['all'] and r['selected_sha256']==hashlib.sha256(raw).hexdigest()

def test_accept_linear_gain_calibration(audio):
    def render(raw):return audio*10**(decode(raw)['globals']['outputDb']/20)
    p=Tournament(audio,render,_features,_score,Window,8);d=neutral();d['globals']['outputDb']=6.;q=p.offer('seed',encode(d),'root');raw,r=p.finish()
    assert raw!=q.raw and r['calibration_accepted'] and r['final_rank']<q.rank and abs(r['train_lu'])<.02

def test_identical_package_must_repeat(audio):
    calls=iter((audio,audio*.99))
    p=Tournament(audio,lambda raw:next(calls),_features,_score,Window,8);p.offer('seed',encode(neutral()),'root')
    with pytest.raises(ValueError,match='nonrepeatable'):p.finish()
