import numpy as np,pytest
from style_transient import common_transient

def test_common():
 x=np.random.default_rng(3).normal(0,.04,(88200,2));x[::1000]*=5;y=x*.8;t=np.clip(x,-.1,.1)
 n=common_transient(x,y,t,0);assert n and -.7<=n['slope']<0 and n['weights']==[0.]*12
 assert n==common_transient(x,y,t,0)
 assert common_transient(x,y,x,0) is None
 assert common_transient(x,t,np.clip(x,-.2,.2),0) is None

def test_bad():
 x=np.ones((88200,2))*.1
 with pytest.raises(ValueError):common_transient(x,x,x.astype(complex),0)
