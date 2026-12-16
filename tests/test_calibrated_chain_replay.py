import hashlib
import json
import os
import numpy as np
import pytest
import soundfile as sf
from tools.replay_calibrated_chain import replay


@pytest.mark.skipif(not all(os.getenv(k) for k in ("SKELL_MATCH_TONE_LIBRARY","SKELL_MATCH_FLANGUS_LIBRARY")),
                    reason="requires actual native libraries")
def test_new_take_replay_binds_plan_engines_and_gain(tmp_path, monkeypatch):
    tone, flangus = (os.environ[k] for k in ("SKELL_MATCH_TONE_LIBRARY","SKELL_MATCH_FLANGUS_LIBRARY"))
    sha = lambda p: hashlib.sha256(open(p,"rb").read()).hexdigest()
    t = np.arange(44100*2)/44100
    x = np.column_stack([.1*np.sin(2*np.pi*180*t),.08*np.sin(2*np.pi*180*t)]).astype("f")
    source = tmp_path/"dry.wav"
    sf.write(source,x,44100,subtype="FLOAT")
    plan = dict(schema="skell.calibrated-chain.v1",sample_rate=44100,
                tone_library_sha256=sha(tone),flangus_library_sha256=sha(flangus),
                input_calibration=dict(fraction=.5,max_seconds=8,target_db=-24.),
                chain=dict(input_db=0.,bells=[],compressor=[3.,90.,-24.,.3],
                           deess=0.,drive=0.,output_db=-6.))
    state = tmp_path/"plan.json"
    state.write_text(json.dumps(plan))
    first, second = tmp_path/"a.wav", tmp_path/"b.wav"
    a = replay(source,state,first,tone,flangus,block=127)
    b = replay(source,state,second,tone,flangus,block=512)
    assert a["pcm_sha256"] == b["pcm_sha256"]
    np.testing.assert_array_equal(sf.read(first,dtype="float32")[0],sf.read(second,dtype="float32")[0])
    assert a["output_sha256"] == sha(first)
    assert b["output_sha256"] == sha(second)
    assert a["source_sha256"] == sha(source)
    with pytest.raises(FileExistsError):
        replay(source,state,first,tone,flangus)
    import tools.replay_calibrated_chain as tool
    def failed_write(*args, **kwargs):
        raise OSError("simulated audio export failure")
    with monkeypatch.context() as context:
        context.setattr(tool.sf,"write",failed_write)
        with pytest.raises(OSError,match="export failure"):
            replay(source,state,tmp_path/"incomplete.wav",tone,flangus)
    assert not (tmp_path/"incomplete.wav").exists()
    assert set(tmp_path.glob("*.wav")) == {source,first,second}
    plan["tone_library_sha256"]="0"*64
    state.write_text(json.dumps(plan))
    with pytest.raises(ValueError,match="identity"):
        replay(source,state,tmp_path/"bad.wav",tone,flangus)
