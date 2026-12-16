import numpy as np
import pytest
from test_r11 import fixture_audio
from reference_preparation import RATE,ROLES,prepare_song
from role_guidance import estimate_roles
from unified_workflow import style_native, match
from unified_search import Tournament


def test_every_take_contributes_to_every_fold(monkeypatch):
    x=fixture_audio(3);y=x*.7;t=fixture_audio(5);original=Tournament.__init__;seen=[]
    def capture(self,target,render,features,score,window,max_renders):
        original(self,target,render,features,score,window,max_renders)
        for a,b in self.windows.values():seen.append(len(features(np.concatenate((x,y)),RATE,window(a/RATE,b/RATE))))
    monkeypatch.setattr(Tournament,'__init__',capture)
    _,r=style_native(x,t,lambda _,a:a.copy(),extra_sources=(y,),max_renders=8)
    assert seen==[2,2,2] and r['selection_metric']=='style-multitake-mean-worst-v2'


def test_guidance_role_geometry_and_unassigned():
    t=np.arange(3*RATE)/RATE
    def wave(f):return np.column_stack([.04*np.sin(2*np.pi*f*t),.03*np.sin(2*np.pi*f*t)]).astype('f')
    a,b=wave(225),wave(390);x=a+b;mix=x+wave(90)
    refs={'lead':a[:RATE], 'adlibs':b[:RATE]}
    r=estimate_roles(x,RATE,refs);assert set(r)==set(ROLES)
    assert np.max(abs(r['harmonies']))==0 and np.max(abs(r['doubles']))==0
    y,s,meta=prepare_song(mix,RATE,separator=lambda *_:None,vocal_backend=lambda *_:x,role_references=refs)
    np.testing.assert_array_equal(y,x)
    np.testing.assert_allclose(sum(s[k] for k in ROLES)+s['unassigned_vocals']+s['instrumental'],mix,atol=1e-7)
    assert not meta['ground_truth_verified'] and meta['role_reference_keys']==['adlibs','lead']
    with pytest.raises(ValueError):estimate_roles(x,RATE,{'unknown':a})
    with pytest.raises(ValueError):prepare_song(mix,RATE,separator=lambda *_:None,role_references=refs)
    with pytest.raises(ValueError):match(a,b,lambda *_:a,kind='style',role_references=refs)


def test_native_cli_dispatch(tmp_path,monkeypatch):
    import importlib.util,sys,types
    from pathlib import Path
    root=tmp_path/'checkout';p=root/'skell_sound_match';p.mkdir(parents=True)
    src=Path(__file__).parent/'public/skell_sound_match/__main__.py'
    if not src.exists():
        src=Path(__file__).resolve().parents[2]/'skell_sound_match/__main__.py'
    (p/'__main__.py').write_bytes(src.read_bytes());entry=root/'tools/native_first/run_unified_match.py';entry.parent.mkdir(parents=True);entry.touch()
    package=types.ModuleType('cli_fixture');package.__path__=[str(p)];core=types.ModuleType('cli_fixture.core')
    for name in ('Audio','compare','gain_audio','load_wav','split_audio','optimize_gain'):setattr(core,name,None)
    monkeypatch.setitem(sys.modules,'cli_fixture',package);monkeypatch.setitem(sys.modules,'cli_fixture.core',core)
    spec=importlib.util.spec_from_file_location('cli_fixture.__main__',p/'__main__.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    calls=[];monkeypatch.setattr(m.subprocess,'call',lambda args,**kw:(calls.append((args,kw)) or 0));monkeypatch.setattr(sys,'argv',['skell_sound_match','match','--help'])
    with pytest.raises(SystemExit) as e:m.main()
    assert e.value.code==0 and calls[0][0]==[sys.executable,str(entry),'--help'] and calls[0][1]['env']['PYTHONPATH'].split(__import__('os').pathsep)[0]==str(root)
