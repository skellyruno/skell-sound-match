import os
import numpy as np
import pytest
from skell_sound_match.wav_only.native_flangus import NativeFlangusRenderer

@pytest.fixture
def renderer():
    p=os.getenv('SKELL_MATCH_FLANGUS_LIBRARY')
    if not p:pytest.skip('Native Flangus library required')
    return NativeFlangusRenderer(p)

def test_native_clock_is_continuous_engine_history(renderer):
    x=np.random.default_rng(131).normal(0,.1,(5000,2)).astype('f');original=x.copy();state=[3,420,530,17,90,-18,76,80]
    direct=renderer.render(np.pad(x,((1733,0),(0,0))),state,block=127)[1733:]
    np.testing.assert_array_equal(direct,renderer.render_at_clock(x,state,1733,block=512))
    np.testing.assert_array_equal(renderer.render(x,state),renderer.render_at_clock(x,state,0))
    np.testing.assert_array_equal(x,original)
    assert not renderer.render_at_clock(np.zeros_like(x),state,1733).any()

@pytest.mark.parametrize('count',[-1,True,4.5,352801])
def test_invalid_clock(renderer,count):
    with pytest.raises(ValueError):renderer.render_at_clock(np.zeros((100,2),'f'),[3,420,530,17,90,-18,76,80],count)
