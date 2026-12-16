import numpy as np
import pytest
from style_consensus import common_curve,common_spectrum

def test_common_identity():
    x=np.random.default_rng(11).normal(0,.03,(88200,2))
    k,v=common_curve(x,x,x,0,.8);assert len(k)==8 and max(abs(np.asarray(v)))<1e-8
    h=common_spectrum(x,x,x,.8);z=np.zeros_like(h);z[0]=[1,1,1,-1];assert np.allclose(h,z,atol=1e-6)

def test_common_bound_and_no_width():
    x=np.random.default_rng(3).normal(0,.04,(88200,2));y=x*np.repeat(np.geomspace(.4,1,20),4410)[:,None]
    k,v=common_curve(x,y,y,0,.5);assert max(abs(np.asarray(v)))<=4 and np.isfinite(v).all()
    h=common_spectrum(x,y,y,.5);assert np.array_equal(h[:,0],h[:,2]) and np.array_equal(h[:,0],-h[:,3])
    with pytest.raises(ValueError):common_spectrum(x,y,y,2)
