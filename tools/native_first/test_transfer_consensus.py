import numpy as np
import pytest
from transfer_consensus import transfer_candidates

def test_known_delayed_response():
    rng=np.random.default_rng(7);a=rng.normal(0,.04,44100*4);x=np.column_stack((a,a));y=np.column_stack((a*.6,a*.6));y[1800:,0]+=.3*a[:-1800];y[1800:,1]-=.25*a[:-1800]
    d=dict(transfer_candidates(x,y,0,4097))
    for m in d.values():
        assert m.shape==(4097,4) and np.isfinite(m).all()
        assert abs(m[128,0]-.6)<.08 and abs(m[1928,0]-.3)<.1 and abs(m[1928,1]+.25)<.1

def test_sparse_folds_abstain():
    a=np.zeros(44100*4);a[:10000]=.1;x=np.column_stack((a,a))
    with pytest.raises(ValueError,match='insufficient'):list(transfer_candidates(x,x))

def test_invalid_args():
    x=np.ones((88200,2))
    for kw in ({'taps':0},{'kind':2},{'reg':float('nan')}):
        with pytest.raises(ValueError):list(transfer_candidates(x,x,**kw))
