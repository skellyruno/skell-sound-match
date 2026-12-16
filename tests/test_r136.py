import hashlib
import numpy as np
import pytest
import soundfile as sf
from skell_sound_match.spectral_stereo import compare, apply, _edges, _peak
from skell_sound_match.spectral_refinement import protect, render, select
from skell_sound_match.challenger_gate import evaluate
from test_challenger_gate import manifest


@pytest.mark.parametrize('rate',[8000,44100,48000,96000,192000])
def test_linked_protector(rate):
    x=.8*np.sin(2*np.pi*997*np.arange(rate//5)/rate)
    x=np.c_[x,x*.3]
    y,r=protect(x,rate)
    assert np.array_equal(x,y) and r['max_reduction_db']==0
    y,r=render(x,rate,np.zeros((len(_edges(rate))-1,2)),input_gain_db=6)
    assert _peak(y)<=-1 and np.isfinite(y).all()
    assert np.allclose(y[:,1],y[:,0]*.3,atol=1e-12)
    assert r['max_reduction_db']>0


def test_new_leakage():
    rng=np.random.default_rng(9); a=rng.normal(0,.03,(48000,2)); a[:8000]=0
    b=a*.75; c=a.copy(); c[400:800]=.05
    r=compare(a,b,c,8000)
    assert r['new_leakage_cells']>0 and not r['eligible']


def test_mono_target_abstains():
    rng=np.random.default_rng(9); x=rng.normal(0,.03,48000); a=np.c_[x,x]
    b=a+rng.normal(0,.01,a.shape)
    r=compare(a,b,a,8000)
    assert not r['eligible'] and not any(row[1] for row in r['shared_active'])


def test_training_selection():
    x=np.random.default_rng(5).normal(0,.02,(48000,2))
    b=x*.8; g,h=select(x,b,8000); y,_=render(b,8000,g)
    assert len(h)==9 and np.max(abs(g))<=3
    assert compare(x,b,y,8000)['eligible']


@pytest.mark.parametrize('mode',['silent_stress','partial_stress','silent_dry','short_dry','long_dry','group_case'])
def test_manifest_guard(manifest,tmp_path,mode):
    row=manifest['validation'][1]
    if mode=='group_case':
        row['group']=' DEV '
        with pytest.raises(ValueError): evaluate(manifest,tmp_path)
        return
    kind='stress' if 'stress' in mode else 'dry'; p=tmp_path/row[kind]['path']
    x,rate=sf.read(p,always_2d=True)
    if mode.startswith('silent'): x[:]=0
    elif mode=='partial_stress': x[:rate*2]=0
    elif mode=='short_dry': x=x[:rate]
    elif mode=='long_dry': x=np.tile(x,(2,1))
    sf.write(p,x,rate,subtype='FLOAT'); row[kind]['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    if kind=='dry':
        with pytest.raises(ValueError): evaluate(manifest,tmp_path)
    else:
        result=evaluate(manifest,tmp_path)
        assert not result['eligible'] and result['recordings'][1]['stress_dropout_fraction']>.1
