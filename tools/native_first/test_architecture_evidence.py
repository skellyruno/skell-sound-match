import numpy as np
import pytest
from architecture_evidence import evidence,seeds,add
from one_shot_pipeline import neutral
from native_package_io import encode,decode

def base():
    return dict(compression_slope=.6,active_input_db=-24.,pitch=None,wet_evidence=False,wide_evidence=False,high_mid_delta_db=0.)

def test_native_compression_direct_path():
    d=dict(seeds(base()))
    assert d['direct']['chain'][0]['type']==19
    assert d['drive-0.35']['chain'][1]['type']==5
    assert all(s['type']!=18 for v in d.values() for s in v['chain'])

def test_pitch_formant_menu():
    e=base();e.update(pitch={'semitones':-12.},wet_evidence=True)
    d=dict(seeds(e));assert len(d)==6
    for v in d.values():
        s=v['chain'][1];assert s['type']==30 and s['params'][0]==0.
        assert 0<=s['params'][1]<=.5
    assert d['pitch-room--6.0']['chain'][2]['type']==18

def test_room_order_and_dark_character():
    e=base();e.update(wide_evidence=True,high_mid_delta_db=-8.)
    d=dict(seeds(e));assert [s['type'] for s in d['chorus-room']['chain'] if s['enabled']]==[19,20,18]
    assert [s['type'] for s in d['room-chorus']['chain'] if s['enabled']]==[19,18,20]
    assert d['drive-dark-0.35']['chain'][2]['type']==13
    for v in d.values():assert decode(encode(v))['chain']==v['chain']

def test_invalid_input_and_immutable_slots():
    d=neutral();v=add(d,5,[.1,.2,.3,.4]);assert d['chain'][0]['type']==0 and v['chain'][0]['slotId']==0
    with pytest.raises(ValueError):add(d,12,[.5]*4)
    with pytest.raises(ValueError):add(d,5,[float('nan')]*4)
    with pytest.raises(ValueError):evidence(np.zeros((88200,2)),np.zeros((88200,2)))

def test_tail_evidence_vs_identical_pair():
    t=np.arange(44100*4)/44100
    dry=(.1*np.sin(2*np.pi*180*t)*((t%1)<.45))
    x=np.column_stack((dry,dry));y=x.copy();lag=4410;y[lag:,0]+=.35*dry[:-lag];y[lag:,1]-=.35*dry[:-lag]
    # Longer quiet tail, active in a subset of dry silence.
    y[lag*3:,0]+=.2*dry[:-lag*3];y[lag*3:,1]+=.2*dry[:-lag*3]
    e=evidence(x,x);w=evidence(x,y)
    assert not e['wet_evidence'] and not e['wide_evidence'] and e['pitch'] is None
    assert w['wet_evidence'] and w['wide_evidence'] and w['tail_excess_db']>8

def test_sparse_training_abstains_instead_of_fitting_silence():
    t=np.arange(44100*4)/44100
    x=.1*np.sin(2*np.pi*180*t)*(t>3.7)
    x=np.column_stack((x,x))
    with pytest.raises(ValueError,match='insufficient active'):evidence(x,x)
