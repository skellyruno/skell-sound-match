"""Regression: the full legal delay must not alias into a shorter history."""
import os
import subprocess
import numpy as np
import pytest
from scipy.signal import butter, sosfilt

PROBE=os.environ.get('SKELL_MOVING_PROBE')
pytestmark=pytest.mark.skipif(not PROBE,reason='set SKELL_MOVING_PROBE to built native probe')


@pytest.mark.parametrize('rate',[8000,44100,48000,96000,192000])
@pytest.mark.parametrize('p',[(8.675,15,8,.65,np.pi,6000,0,0),(.5,100,99,1,np.pi,6000,0,np.pi/2)])
def test_full_delay_history(rate,p):
    x=np.random.default_rng(1).normal(0,.02,(rate,2))
    z=sosfilt(butter(2,min(p[5],rate*.45),fs=rate,output='sos'),x,axis=0)
    t=np.arange(len(x)); expected=x.copy()
    for ch in range(2):
        q=t-(p[1]+p[2]*np.sin(2*np.pi*p[0]*t/rate+p[7]+ch*p[4]))*rate/1000
        i=np.floor(q).astype(int); f=q-i; v=np.zeros(len(t))
        for off,w in zip((-1,0,1,2),(-f*(f-1)*(f-2)/6,(f+1)*(f-1)*(f-2)/2,-(f+1)*f*(f-2)/2,(f+1)*f*(f-1)/6)):
            j=i+off; m=(j>=0)&(j<len(t)); v[m]+=w[m]*z[j[m],ch]
        expected[:,ch]=(1-p[3])*x[:,ch]+p[3]*v
    data=subprocess.run([PROBE,str(rate),*map(str,p)],input=x.astype('<f8').tobytes(),capture_output=True,check=True,timeout=15).stdout
    actual=np.frombuffer(data,dtype='<f8').reshape(x.shape)
    assert np.max(abs(actual-expected))<1e-8
