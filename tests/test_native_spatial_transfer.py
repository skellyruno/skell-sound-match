import numpy as np
import pytest
from skell_sound_match.native_spatial_transfer import relative_side_transfer, right_band_polarity


def model():
    a = np.zeros((256,2,2));a[128,0] = [1.,1.];a[170,0]=[.2,-.2];a[128,1]=[1.,-1.]
    return a


@pytest.mark.parametrize('amount',[0.,.5,1.])
def test_mid_invariant(amount):
    h=model();before=h.copy();m,l=relative_side_transfer(h,amount)
    impulse=np.zeros(1024);impulse[l]=1.
    assert np.allclose((m[:,0]+m[:,1])*.5,impulse,atol=1e-15)
    assert np.allclose((m[:,2]-m[:,3])*.5,impulse*(1-amount),atol=1e-15)
    assert np.array_equal(h,before) and np.isfinite(m).all()
    assert np.max(np.abs(m).sum(axis=0))<=64


def test_mono_model_no_fake_side():
    h=model();h[170,0]=0
    m,l=relative_side_transfer(h)
    assert np.array_equal(m[:,0],m[:,1]) and not np.any(m[:,2:])


def test_identity_and_zero_model():
    m,l=relative_side_transfer(np.zeros((1,2,2)),0)
    assert np.count_nonzero(m)==4 and m[l].tolist()==[1.,1.,1.,-1.]
    m,l=relative_side_transfer(np.zeros((1,2,2)),1)
    assert np.isfinite(m).all() and np.count_nonzero(m)==2


@pytest.mark.parametrize('h',[np.zeros((2,4)),np.zeros((0,2,2)),np.ones((1,2,2))*17,np.ones((16513,2,2)),np.full((1,2,2),np.nan)])
def test_invalid_models(h):
    with pytest.raises(ValueError):relative_side_transfer(h)


@pytest.mark.parametrize('amount',[-1,2,float('nan'),True])
def test_invalid_amount(amount):
    with pytest.raises(ValueError):relative_side_transfer(model(),amount)


@pytest.mark.parametrize('fc',[250,750])
def test_band_polarity(fc):
    m,l=right_band_polarity(fc);imp=np.zeros(257);imp[l]=1
    assert np.array_equal(m[:,0],imp) and np.array_equal(m[:,2],imp)
    assert np.array_equal(m[:,1],-m[:,3])
    assert abs(m[:,1].sum()-1)<1e-12
    high=np.sum(m[:,1]*(-1.)**np.arange(257))
    assert abs(high+1)<.01


@pytest.mark.parametrize('fc',[0,90_000,float('inf'),True])
def test_invalid_crossover(fc):
    with pytest.raises(ValueError):right_band_polarity(fc)
