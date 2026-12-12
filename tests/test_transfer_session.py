import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from skell_sound_match import transfer_session as ts
from skell_sound_match.frozen_main import pcm, read, sha


@pytest.fixture
def setup(tmp_path, monkeypatch):
    m=tmp_path/'profiles.json'; r=tmp_path/'renderer'; d=tmp_path/'dry.wav'; s=tmp_path/'session'
    r.write_bytes(b'fake renderer')
    t=np.arange(13230,dtype=np.float32)/44100
    a=np.column_stack([.1*np.sin(2*np.pi*211*t)]*2).astype(np.float32)
    sf.write(d,a,44100,subtype='FLOAT')
    profiles={n:{'preset_sha256':c*64} for n,c in [('one','a'),('two','b')]}
    m.write_text(json.dumps({'schema':'skell.frozen-main-profiles.v1','renderer_sha256':sha(r),'profiles':profiles}))
    target=tmp_path/'main.wav';sf.write(target,a*.5,44100,subtype='FLOAT')
    calls=[]
    def apply(manifest,name,renderer,dry,output,bpm,main=None,confirmed_pair=False,fresh_take=False):
        calls.append((name,main,bpm,confirmed_pair,fresh_take))
        x=read(dry);y=x*(.9 if name=='one' else .8)
        sf.write(output,y,44100,subtype='FLOAT')
        report=dict(assessment={'status':'apply_only','score':None},dry_pcm_sha256=pcm(x),preset_sha256=profiles[name]['preset_sha256'],frames=len(y),nominal_peak=-20.)
        if main is not None:
            report.update(main_pcm_sha256=pcm(read(main)),assessment={'status':'archived_replay','score':.5,'independent':False})
        return report
    monkeypatch.setattr(ts,'apply',apply)
    return (m,r,d,s),target,calls


def test_batch_reference_free(setup):
    args,target,calls=setup; p=ts.prepare(*args,120)
    assert p['rendered']==2 and p['reference_files_read']==0
    assert all(c[1] is None for c in calls)
    assert p['receipt_sha256']==sha(args[-1]/'receipt.json')
    assert len(list(args[-1].glob('*.wav')))==2


def test_evaluate_subset_preserves_output(setup):
    args,target,calls=setup;p=ts.prepare(*args,123)
    before=sha(args[-1]/'000.wav')
    report=ts.evaluate(*args,p['receipt_sha256'],{'one':target},confirmed_pair=True,fresh_take=True)
    assert report['frozen_replay_exact'] and not report['refit'] and not report['promotion_approved']
    assert report['results']['one']['assessment']['status']=='archived_replay'
    assert calls[-1]==('one',target,123,True,True)
    assert sha(args[-1]/'000.wav')==before


@pytest.mark.parametrize('profiles',[[],['one','one'],['unknown']])
def test_invalid_profiles(setup,profiles):
    args,_,calls=setup
    with pytest.raises(ValueError):ts.prepare(*args,120,profiles)
    assert not calls and not args[-1].exists()


def test_no_overwrite(setup):
    args,_,_=setup;ts.prepare(*args,120)
    with pytest.raises(FileExistsError):ts.prepare(*args,120)


@pytest.mark.parametrize('changed',['manifest','renderer','dry','output','receipt'])
def test_changed_input_refused_before_main(setup,changed):
    args,target,calls=setup;p=ts.prepare(*args,120);m,r,d,s=args
    if changed=='manifest':m.write_text(m.read_text()+' ')
    elif changed=='renderer':r.write_bytes(b'different')
    elif changed=='dry':sf.write(d,read(d)*.5,44100,subtype='FLOAT')
    elif changed=='output':(s/'000.wav').write_bytes(b'wrong')
    else:(s/'receipt.json').write_text('{}')
    with pytest.raises(ValueError):ts.evaluate(*args,p['receipt_sha256'],{'one':target},confirmed_pair=True)
    assert len(calls)==2


def test_unconfirmed_pair(setup):
    args,target,calls=setup;p=ts.prepare(*args,120)
    with pytest.raises(ValueError):ts.evaluate(*args,p['receipt_sha256'],{'one':target})
    assert len(calls)==2


def test_unprepared_profile(setup):
    args,target,calls=setup;p=ts.prepare(*args,120,['one'])
    with pytest.raises(ValueError):ts.evaluate(*args,p['receipt_sha256'],{'two':target},confirmed_pair=True)
    assert len(calls)==1


def test_mistaken_generated_main(setup):
    args,_,_=setup;p=ts.prepare(*args,120)
    with pytest.raises(ValueError,match='identical to a prepared candidate'):
        ts.evaluate(*args,p['receipt_sha256'],{'one':args[-1]/'001.wav'},confirmed_pair=True)


def test_replay_not_exact(setup,monkeypatch):
    args,target,_=setup;p=ts.prepare(*args,120);original=ts.apply
    def bad(*a,**kw):
        result=original(*a,**kw);out=a[4];sf.write(out,read(out)*.9,44100,subtype='FLOAT');return result
    monkeypatch.setattr(ts,'apply',bad)
    with pytest.raises(ValueError,match='does not reproduce'):
        ts.evaluate(*args,p['receipt_sha256'],{'one':target},confirmed_pair=True)
