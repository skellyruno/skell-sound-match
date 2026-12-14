import numpy as np
import pytest
from phase_tone import phase_response

def test_identical_is_identity_and_no_side_synthesis():
    rng=np.random.default_rng(8);a=rng.normal(0,.03,44100*3);x=np.column_stack((a,a));m=phase_response(x,x,x)
    assert m.shape==(1025,4) and np.allclose(m[0],[1,1,1,-1]) and np.max(abs(m[1:]))<1e-8

def test_side_gain_proposal_and_bounded():
    rng=np.random.default_rng(9);a=rng.normal(0,.05,44100*3);b=rng.normal(0,.01,len(a));x=np.column_stack((a,a));y=np.column_stack((a+b,a-b));t=np.column_stack((a+2*b,a-2*b));m=phase_response(x,y,t,1.)
    assert np.all(np.isfinite(m)) and m[:,2].sum()>m[:,0].sum()*1.4 and np.allclose(m[:,2],-m[:,3])

def test_sparse_dry_abstains():
    a=np.zeros(44100*3);a[-3000:]=.1;x=np.column_stack((a,a));
    with pytest.raises(ValueError,match='insufficient'):phase_response(x,x,x)
