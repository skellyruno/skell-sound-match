import numpy as np
import pytest
from pitch_evidence import pitch_evidence,pitch_start
from one_shot_pipeline import neutral

def tone(f):
    t=np.arange(132300)/44100
    x=.05*np.sin(2*np.pi*f*t)+.02*np.sin(4*np.pi*f*t)
    return np.column_stack((x,x))

@pytest.mark.parametrize('freq,expected',[(110,-12),(330,12),(165,-5)])
def test_detect(freq,expected):
    x=tone(220 if expected==-12 else 165 if expected==12 else 220)
    y=tone(freq);r=pitch_evidence(x,y)
    assert r and abs(r['semitones']-expected)<.15

def test_abstains():
    x=tone(220);assert pitch_evidence(x,x) is None
    y=tone(110);y[len(y)//2:]=x[len(y)//2:];assert pitch_evidence(x,y) is None
    assert pitch_evidence(x,np.zeros_like(x)) is None

def test_package():
    d=neutral();p=pitch_start(d,-12,-6);assert p['chain'][0]['params'][:4]==[0,.25,1,1];assert not d['chain'][0]['enabled']
    with pytest.raises(ValueError):pitch_start(p,-12)
    with pytest.raises(ValueError):pitch_start(d,-13)

def test_invalid():
    x=tone(220);y=x.copy();y[0,0]=np.nan
    with pytest.raises(ValueError):pitch_evidence(x,y)
