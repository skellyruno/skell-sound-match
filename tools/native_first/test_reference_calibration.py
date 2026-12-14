import numpy as np
import pytest
from native_package_io import encode,decode
from reference_calibration import level_evidence,final_trim,toggle_gate,gate_improves

def package():
    return encode(dict(schemaVersion=2,activeSlotCount=10,globals=dict(outputDb=0.,micGateOn=False,mix=1.,inputDb=0.),chain=[dict(slotId=i,type=0,enabled=False) for i in range(16)]))

def test_level_and_trim_preserve_state():
    t=np.random.default_rng(1).normal(0,.04,(88200,2));y=t*.5
    e=level_evidence(t,y);assert abs(e['lu']+6.0206)<.001 and abs(e['rms']+6.0206)<.001
    raw=package();a,b=decode(raw),decode(final_trim(raw,e));assert abs(b['globals'].pop('outputDb')-6.0206)<.001;a['globals'].pop('outputDb');assert a==b

def test_gate_preserves_state():
    raw=package();a,b=decode(raw),decode(toggle_gate(raw));assert b['globals'].pop('micGateOn') is True;a['globals'].pop('micGateOn');assert a==b

def test_gate_requires_quiet_and_active():
    a=dict(leak_frames=5,quiet_mae=4.,active_mae=1.,dropout_frames=0);b=dict(a,leak_frames=2,quiet_mae=2.)
    assert gate_improves(a,b,.8,.7)
    assert not gate_improves(a,dict(b,dropout_frames=1),.8,.7)
    assert not gate_improves(a,b,.8,.81)

def test_quiet_leakage():
    x=np.random.default_rng(2).normal(0,.03,(88200,2));x[:44100]=0;y=x.copy();y[:44100]=.003
    assert level_evidence(x,y)['leak_frames']>0

@pytest.mark.parametrize('change',['short','nan','shape','silence'])
def test_invalid(change):
    t=np.ones((88200,2))*.02;y=t.copy()
    if change=='short':t,y=t[:100],y[:100]
    if change=='nan':y[0,0]=np.nan
    if change=='shape':y=y[:,0]
    if change=='silence':y[:]=0
    with pytest.raises(ValueError):level_evidence(t,y)
