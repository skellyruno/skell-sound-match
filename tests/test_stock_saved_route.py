import copy
import json
import struct
import pytest
from skell_sound_match.stock_saved_route import build_saved_route, juce_memory_block

MOD = struct.pack('<8i', 2, 100, 234, 12, 17, -8, 27, 91)
DELAY = bytes(range(32))

def main():
    slots = [dict(slotId=i, type=0, enabled=False, wet=1) for i in range(16)]
    slots[0].update(type=59, enabled=True, nativeMatchState=json.dumps({'schema':'skell.native-vocal-cascade.v1','recipe':{'root':{'lead':64},'nodes':[{'kind':'gain'}]}}))
    return {'schemaVersion':2,'globals':{'mix':1,'outputDb':0},'chain':slots}

def build(m, **kw):
    args = {'mod_raw':MOD,'mod_wet':6400,'preroll':123}
    args.update(kw)
    return build_saved_route(m, **args)

def test_exact_main_preserved():
    m=main(); before=copy.deepcopy(m); r=build(m,delay_raw=DELAY,delay_wet=9600)
    assert m==before and r['globals']==m['globals']
    old=json.loads(m['chain'][0]['nativeMatchState']); q=json.loads(r['chain'][0]['nativeMatchState'])
    assert q['schema']=='skell.native-vocal-cascade.v4'
    assert q['recipe']['root']==old['recipe']['root'] and q['recipe']['nodes']==old['recipe']['nodes']
    assert q['recipe']['post_wet']['modulation']['preroll_frames']==123
    assert q['recipe']['post_wet']['modulation']['wet']==.5
    assert r['chain'][1]['type']==50 and r['chain'][1]['wet']==.75
    assert r['chain'][2:]==m['chain'][2:]

def test_mod_only():
    m=main();r=build(m);assert r['chain'][1:]==m['chain'][1:]

def test_juce_bit_order_roundtrip():
    alphabet='.ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+'
    for raw in (DELAY,bytes(32),bytes([255])*32):
        encoded=juce_memory_block(raw);assert encoded[:3]=='32.' and len(encoded)==46
        x=sum(alphabet.index(v)<<(6*i) for i,v in enumerate(encoded[3:]))
        assert x.to_bytes(32,'little')==raw

@pytest.mark.parametrize('kw',[{'mod_raw':b'x'},{'mod_wet':-1},{'mod_wet':True},{'mod_wet':12801},{'preroll':-1},{'preroll':1.5},{'preroll':352801},{'delay_raw':b'x','delay_wet':1},{'delay_raw':DELAY},{'delay_wet':1}])
def test_reject_invalid(kw):
    with pytest.raises(ValueError):build(main(),**kw)

def test_protect_existing_effect():
    m=main();m['chain'][1]['type']=50
    with pytest.raises(ValueError):build(m)

def test_protect_non_neutral_globals():
    m=main();m['globals']['outputDb']=.1
    with pytest.raises(ValueError):build(m)
