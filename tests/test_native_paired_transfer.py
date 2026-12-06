import os
import numpy as np
import pytest
import json
import soundfile as sf
from skell_sound_match.wav_only.native_paired_transfer import NativePairedTransfer

@pytest.fixture
def renderer():
    a,b=os.environ.get('SKELL_MATRIX_IR_LIBRARY'),os.environ.get('SKELL_TONE_LIBRARY')
    if not a or not b:pytest.skip('Native matrix and tone libraries required')
    return NativePairedTransfer(a,b)

def test_declared_lookahead_routes_and_reset(renderer):
    x=np.random.default_rng(129).normal(0,.1,(5000,2)).astype('f')
    h=np.zeros((71,2,2),'f');h[64]=[[.5,.1],[-.2,.3]]
    original=x.copy();expected=x@h[64]
    y=renderer.render(x,h,lead=64,compressor=[1.,80.,-18.,0.,6.,1.,1.,1.])
    np.testing.assert_allclose(y,expected,atol=8e-8,rtol=0)
    np.testing.assert_array_equal(x,original)
    for block in (1,127,8192):
        np.testing.assert_array_equal(y,renderer.render(x,h,lead=64,compressor=[1.,80.,-18.,0.,6.,1.,1.,1.],block=block))
    assert not renderer.render(np.zeros_like(x),h,lead=64).any()

@pytest.mark.parametrize('kwargs',[dict(lead=-1),dict(gain=float('nan')),dict(compressor=[1.]),dict(block=0)])
def test_invalid_frozen_model(renderer,kwargs):
    with pytest.raises(ValueError):renderer.render(np.zeros((100,2),'f'),np.zeros((10,2,2),'f'),**kwargs)

def test_frozen_file_replay_and_overwrite_refusal(renderer,tmp_path):
    from tools.replay_paired_transfer import replay,digest
    source=tmp_path/'dry.wav';model=tmp_path/'model.npz';plan=tmp_path/'plan.json';output=tmp_path/'out.wav'
    x=np.random.default_rng(132).normal(0,.02,(5000,2)).astype('f')
    sf.write(source,x,44100,subtype='FLOAT')
    h=np.zeros((10,2,2),'f');h[0]=np.eye(2)*.5;np.savez(model,impulse=h)
    ml=os.environ['SKELL_MATRIX_IR_LIBRARY'];dl=os.environ['SKELL_TONE_LIBRARY']
    p=dict(schema='skell.native-paired-transfer.v1',sample_rate=44100,lead=0,gain=1.,model_sha256=digest(model),matrix_sha256=digest(ml),dynamics_sha256=digest(dl))
    plan.write_text(json.dumps(p))
    result=replay(source,plan,model,output,ml,dl)
    y,s=sf.read(output,always_2d=True,dtype='float32');assert s==44100
    np.testing.assert_allclose(y,x*.5,atol=2e-8,rtol=0)
    assert result['peak_dbtp_4x']<-1
    with pytest.raises(FileExistsError):replay(source,plan,model,output,ml,dl)
    p['model_sha256']='0'*64;plan.write_text(json.dumps(p))
    with pytest.raises(ValueError):replay(source,plan,model,tmp_path/'bad.wav',ml,dl)
    assert not (tmp_path/'bad.wav').exists()

def test_v2_pinned_limiter_file_replay(renderer,tmp_path):
    ll=os.getenv('SKELL_LIMITER_LIBRARY')
    if not ll:pytest.skip('Native limiter required')
    from tools.replay_paired_transfer import replay,digest
    source=tmp_path/'dry.wav';model=tmp_path/'model.npz';plan=tmp_path/'plan.json';output=tmp_path/'out.wav'
    x=np.random.default_rng(141).normal(0,.02,(5000,2)).astype('f');sf.write(source,x,44100,subtype='FLOAT')
    h=np.zeros((10,2,2),'f');h[0]=np.eye(2);np.savez(model,impulse=h)
    ml=os.environ['SKELL_MATRIX_IR_LIBRARY'];dl=os.environ['SKELL_TONE_LIBRARY']
    p=dict(schema='skell.native-paired-transfer.v2',sample_rate=44100,lead=0,foundation_gain=1.,final_gain=.5,limiter=dict(controls=[0.,0.,5.,80.,10.,0.,2.,2.],library_sha256=digest(ll)),model_sha256=digest(model),matrix_sha256=digest(ml),dynamics_sha256=digest(dl));plan.write_text(json.dumps(p))
    with pytest.raises(ValueError,match='limiter'):replay(source,plan,model,output,ml,dl)
    result=replay(source,plan,model,output,ml,dl,limiter_library=ll);y,sr=sf.read(output,always_2d=True,dtype='float32');assert sr==44100
    np.testing.assert_allclose(y,x*.5,atol=2e-8,rtol=0);assert result['lookahead_samples']==220
    p['limiter']['library_sha256']='0'*64;plan.write_text(json.dumps(p))
    with pytest.raises(ValueError,match='limiter'):replay(source,plan,model,tmp_path/'wrong.wav',ml,dl,limiter_library=ll)
