import os
import numpy as np
import pytest
from skell_sound_match.wav_only.native_limiter import NativeLimiter

@pytest.fixture
def renderer():
    p=os.getenv('SKELL_LIMITER_LIBRARY')
    if not p:pytest.skip('Built recovered limiter required')
    return NativeLimiter(p)

@pytest.mark.parametrize('rate',[32000,44100,48000,96000,192000])
def test_compensated_latency_and_fresh_block_replay(renderer,rate):
    x=np.zeros((rate//4,2),'f');x[0]=(.2,-.1);x[500]=(-.15,.1);original=x.copy();p=[0.,0.,5.,80.,10.,0.,2.,2.]
    y=renderer.render(x,p,rate=rate)
    np.testing.assert_array_equal(y,x)
    np.testing.assert_array_equal(y,renderer.render(x,p,rate=rate,block=127))
    np.testing.assert_array_equal(x,original)

def test_linked_ceiling_and_readonly_source(renderer):
    t=np.arange(12000);x=np.column_stack((2*np.sin(t*.1),1.2*np.cos(t*.07))).astype('f');x.flags.writeable=False
    y=renderer.render(x,[0.,0.,2.,80.,10.,-3.,2.,2.]);assert np.isfinite(y).all()and np.max(abs(y))<=1.000001
    np.testing.assert_array_equal(y,renderer.render(x,[0.,0.,2.,80.,10.,-3.,2.,2.],block=1))
    assert not renderer.render(np.zeros_like(x)).any()

@pytest.mark.parametrize('controls',[[0.]*7,[0.,0.,-1.,80.,10.,0.,2.,2.],[0.,0.,2.,80.,501.,0.,2.,2.],[0.,0.,2.,80.,10.,0.,2.5,2.],[0.,-6.,2.,80.,10.,-3.,2.,2.]])
def test_bad_controls(renderer,controls):
    with pytest.raises(ValueError):renderer.render(np.zeros((100,2),'f'),controls)

def test_rejects_complex_without_discarding_imaginary_audio(renderer):
    with pytest.raises(ValueError):
        renderer.render(np.ones((100,2),complex))
    with pytest.raises(ValueError):
        renderer.render(np.zeros((100,2),'f'),np.ones(8,complex))
