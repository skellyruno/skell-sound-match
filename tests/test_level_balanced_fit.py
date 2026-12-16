import numpy as np
import pytest
from skell_sound_match.level_balanced_fit import basis, fit


def pair():
    rng=np.random.default_rng(83)
    x=rng.normal(0,.02,(16384,2)).astype('float32')
    x[8192:]*=3
    y=x*.7
    return x,y


@pytest.mark.parametrize('kind',[0,2,4])
def test_finite_bounded(kind):
    x,y=pair();before=x.copy();h,g=fit(x,y,kind,512,.008)
    assert h.shape==(512,2 if kind==0 else 6,2)
    assert h.dtype==np.dtype('<f4') and np.isfinite(h).all() and np.isfinite(g)
    assert np.max(np.abs(h))<=15 and np.max(np.abs(h).sum(axis=(0,1)))<=118.001
    assert np.array_equal(before,x)


def test_linear_identity():
    x,y=pair();h,g=fit(x,y,0,512,.001)
    assert abs(h[128,0,0]-.7)<.04 and abs(h[128,0,1]-.7)<.04
    assert abs(h[128,1,0]-.7)<.04 and abs(h[128,1,1]+.7)<.04
    assert g==0


def test_determinism():
    x,y=pair();a,g=fit(x,y,2,512,.008);b,z=fit(x,y,2,512,.008)
    assert a.tobytes()==b.tobytes() and g==z


def test_basis_geometry():
    x,y=pair();b=basis(x,0);assert np.allclose(b[:,0]+b[:,1],x[:,0])
    b=basis(x,2);assert b.shape==(len(x),6) and np.isfinite(b).all()
    b=basis(x,4);assert b.shape==(len(x),6) and np.isfinite(b).all()


@pytest.mark.parametrize('kind,n,ridge',[(1,512,.008),(True,512,.008),(2,4,.008),(2,99999,.008),(2,512,0),(2,512,float('nan')),(2,512,True)])
def test_invalid_config(kind,n,ridge):
    with pytest.raises(ValueError):fit(*pair(),kind,n,ridge)


@pytest.mark.parametrize('case',['silent','nan','short','shape','mono'])
def test_invalid_training_audio(case):
    x,y=pair()
    if case=='silent':x*=0
    elif case=='nan':x[0,0]=float('nan')
    elif case=='short':x,y=x[:2000],y[:2000]
    elif case=='shape':y=y[:-1]
    else:x,y=x[:,0],y[:,0]
    with pytest.raises(ValueError):fit(x,y,2,512,.008)


def test_sparse_training_avoids_infinite_weights():
    x,y=pair()
    x=np.concatenate([np.zeros((65536,2),dtype=x.dtype),x])
    y=np.concatenate([np.zeros((65536,2),dtype=y.dtype),y])
    with np.errstate(divide='raise',invalid='raise'):
        h,g=fit(x,y,2,512,.008)
    assert np.isfinite(h).all() and np.isfinite(g)
