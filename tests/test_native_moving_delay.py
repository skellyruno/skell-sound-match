import os
import subprocess
from dataclasses import astuple
import numpy as np
import pytest
from skell_sound_match.moving_delay import Recipe,render

PROBE=os.environ.get('SKELL_MOVING_PROBE')
pytestmark=pytest.mark.skipif(not PROBE,reason='set SKELL_MOVING_PROBE to built native probe')

@pytest.mark.parametrize('rate',[8000,44100,48000,96000,192000])
def test_native_agreement(rate):
    x=np.random.default_rng(12).normal(0,.02,(rate,2))
    p=Recipe(8.675,15,8,.65,np.pi,6000)
    expected,r=render(x,rate,p); assert r['max_reduction_db']==0
    data=subprocess.run([PROBE,str(rate),*map(str,astuple(p))],input=x.astype('<f8').tobytes(),capture_output=True,check=True,timeout=15).stdout
    actual=np.frombuffer(data,dtype='<f8').reshape(x.shape)
    assert np.max(abs(expected-actual))<1e-8
