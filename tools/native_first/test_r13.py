import copy,json,inspect
import numpy as np
import pytest
from one_shot_pipeline import neutral,append_native
from temporal_fit import envelope_node
from physical_coordinates import variants
from unified_search import Tournament,search,refine,_physical
from native_package_io import encode,decode
from test_r11 import fixture_audio
from unified_workflow import match,style_features,style_score,Window,RATE


def fixture_doc():
    d=neutral(True);d['chain'][0]=dict(slotId=0,type=49,enabled=True,wet=.7,params=[.5]*16)
    n=envelope_node([0.]*6,12.,.8);n.update(slope=-.3,threshold=.1)
    return append_native(d,np.array([[1.,1.,1.,-1.]]),node=n)


def test_physical_coordinates_preserve_unrelated_state():
    d=fixture_doc();baseline=copy.deepcopy(d);rows=list(variants(d));assert len(rows)==10
    assert d==baseline
    for label,new in rows:
        assert new['globals']==baseline['globals'] and new['activeSlotCount']==baseline['activeSlotCount']
        assert decode(encode(new))==new
        changed=[i for i,(a,b) in enumerate(zip(d['chain'],new['chain'])) if a!=b];assert len(changed)==1
        i=changed[0];s=d['chain'][i];q=new['chain'][i]
        assert {k:v for k,v in s.items() if k not in ('params','nativeMatchState')}=={k:v for k,v in q.items() if k not in ('params','nativeMatchState')}
        if s['type']==59:
            a=json.loads(s['nativeMatchState']);b=json.loads(q['nativeMatchState']);assert a['recipe']['root']==b['recipe']['root']
            n=a['recipe']['nodes'][0];m=b['recipe']['nodes'][0];assert {k:v for k,v in n.items() if k not in ('slope','threshold')}=={k:v for k,v in m.items() if k not in ('slope','threshold')}
    assert not list(variants(neutral()))


def test_shared_budget_and_flags():
    x=fixture_audio();p=Tournament(x,lambda raw:x.copy(),style_features,style_score,Window,8)
    raw=encode(fixture_doc());p.offer('retained',raw,'retained');_physical(p,limit=4);out,r=p.finish()
    assert r['native_training_renders']==6 and not r['promotion']
    assert r['rounds'][0]['name']=='native-physical-coordinates'
    for fn in (search,refine):assert {'r1_phrase_balanced','r1_physical_coordinates'}<=set(inspect.signature(fn).parameters)
    with pytest.raises(ValueError):match(x,x,lambda *_:x,kind='style',physical_coordinates=True)


def test_paired_options_reach_actual_tournament(monkeypatch):
    import unified_search
    x=fixture_audio();called=[]
    def fake(dry,target,render,features,score,window,**kw):
        called.append(kw);assert dry.shape==target.shape
        return encode(neutral()),dict(promotion=False)
    monkeypatch.setattr(unified_search,'search',fake)
    _,r=match(x,x,lambda _,v:v.copy(),kind='paired',same_take=True,phrase_balanced=True,physical_coordinates=True)
    assert called[0]['r1_phrase_balanced'] and called[0]['r1_physical_coordinates'] and r['paired']
