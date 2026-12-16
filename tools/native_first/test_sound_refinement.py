import numpy as np
import pytest
from sound_refinement import curve, coherent, with_curve
from native_package_io import decode, encode
import json

@pytest.fixture
def audio():
    rng=np.random.default_rng(7)
    return rng.normal(0,.04,(88200,2))*np.repeat(np.geomspace(.1,1,20),4410)[:,None]

def test_identity(audio):
    k,v=curve(audio,audio,0,25,1)
    assert len(k)==len(v)==8 and np.allclose(v,0,atol=1e-8)
    h=coherent(audio,audio,1)
    expected=np.zeros((257,4));expected[128]=[1,1,1,-1]
    assert np.allclose(h,expected,atol=1e-8)

def test_gain_invariant(audio):
    assert np.allclose(curve(audio,audio*.5,0,25,1)[1],0,atol=1e-8)
    assert np.allclose(coherent(audio,audio*.5,1),coherent(audio,audio,1),atol=1e-8)

def test_dynamic_shape(audio):
    t=audio*np.repeat(np.geomspace(2,.5,20),4410)[:,None]
    k,v=curve(audio,t,0,25,1)
    assert np.all(np.diff(k)>0) and max(abs(np.array(v)))<=10 and np.linalg.norm(v)>.1

@pytest.mark.parametrize('kind',['shape','silent','nan','short'])
def test_bad(audio,kind):
    t=audio.copy()
    if kind=='shape':t=t[:,0]
    if kind=='silent':t[:]=0
    if kind=='nan':t[0,0]=np.nan
    if kind=='short':t=t[:100]
    with pytest.raises(ValueError):curve(audio,t,0,25,1)
    with pytest.raises(ValueError):coherent(audio,t,1)

def test_native_preserves_slots(audio):
    d=dict(schemaVersion=2,activeSlotCount=10,globals=dict(outputDb=0.),chain=[dict(slotId=i,type=0,enabled=False,wet=1.,params=[.5]*16) for i in range(16)])
    d['chain'][0].update(type=2,enabled=True);raw=encode(d)
    k,v=curve(audio,audio,0,25,1);out=decode(with_curve(raw,k,v,25))
    assert decode(raw)==d and out['chain'][0]==d['chain'][0] and out['chain'][2:]==d['chain'][2:]
    n=json.loads(out['chain'][1]['nativeMatchState'])['recipe']['nodes'][0]
    assert n['kind']=='curve' and n['limit_db']==0 and n['ratio']==1
