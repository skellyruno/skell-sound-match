import numpy as np
import pytest
from temporal_fit import fit_temporal, envelope_node
from guarded_search import FoldResult, eligible, COMPONENTS

@pytest.fixture
def audio():
    t=np.arange(88200)/44100
    v=(.09*np.sin(2*np.pi*220*t)+.023*np.sin(2*np.pi*1500*t))*np.repeat(np.geomspace(.15,1,20),4410)
    return np.column_stack((v,v*.8))

@pytest.mark.parametrize('ms',[3.,12.,50.])
def test_identity(audio,ms):
    c=fit_temporal(audio,audio,0,ms)
    assert np.max(abs(np.asarray(c)))<.02
    assert np.allclose(c,fit_temporal(audio,audio*.25,0,ms),atol=1e-7)

def test_dynamic(audio):
    target=audio*np.repeat(np.geomspace(2,.5,20),4410)[:,None]
    c=fit_temporal(audio,target,0,12.)
    assert np.isfinite(c).all() and np.linalg.norm(c)>.1 and np.max(abs(np.asarray(c)))<=6
    assert np.array_equal(c,fit_temporal(audio,target,0,12.))
    assert envelope_node(c,12.)['weights'][:6]==[0.]*6

@pytest.mark.parametrize('bad',['shape','complex','nan','silent','short','gain','smooth','reg'])
def test_bad(audio,bad):
    y=audio.copy();g=0;ms=12.;reg=2.
    if bad=='shape':y=y[:,0]
    if bad=='complex':y=y.astype(complex)
    if bad=='nan':y[0,0]=np.nan
    if bad=='silent':y[:]=0
    if bad=='short':y=y[:100]
    if bad=='gain':g=25.
    if bad=='smooth':ms=0.
    if bad=='reg':reg=0.
    with pytest.raises(ValueError):fit_temporal(audio,y,g,ms,reg)

def row(score,component=.2):return dict(score=score,**{k:component for k in COMPONENTS})
def test_fold_veto():
    base=FoldResult(row(1),row(1),row(1),0.)
    assert eligible(FoldResult(row(.8),row(.9),row(.85),.1),base)
    assert not eligible(FoldResult(row(.2),row(1.2),row(.7),0.),base)
    assert not eligible(FoldResult(row(.2),row(.9,.4),row(.7),0.),base)
    assert not eligible(FoldResult(row(.2),row(.9),row(.7),.5),base)
    with pytest.raises(ValueError):FoldResult(row(float('nan')),row(1),row(1),0.).rank()
