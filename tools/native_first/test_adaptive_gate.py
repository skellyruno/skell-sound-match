import json
import numpy as np
import pytest
from adaptive_gate import gate_proposals, staged_root_gain

def test_evidence():
    x=np.full((88200,2),10**(-50/20));t=np.full_like(x,1e-6);x[44100:]=.1;t[44100:]=.1
    p=gate_proposals(x,t);assert len(p)==2 and abs(p[0]['micGateThreshold']+47)<1e-8 and p[1]['micGateDepth']==1
    assert gate_proposals(x,x)==[]
def test_bad():
    x=np.ones((44100,2))*.01;y=x.copy();y[0,0]=np.nan
    with pytest.raises(ValueError):gate_proposals(x,y)
def test_root_gain():
    s=dict(type=59,enabled=True,nativeMatchState=json.dumps(dict(schema='skell.native-vocal-cascade.v1',recipe=dict(root=dict(output_db=0.,taps=1),nodes=[]))))
    d=dict(chain=[s],globals={'outputDb':2.});q=staged_root_gain(d,30.)
    assert json.loads(q['chain'][0]['nativeMatchState'])['recipe']['root']['output_db']==18.
    assert json.loads(d['chain'][0]['nativeMatchState'])['recipe']['root']['output_db']==0. and q['globals']==d['globals']
    with pytest.raises(ValueError):staged_root_gain(d,float('nan'))
