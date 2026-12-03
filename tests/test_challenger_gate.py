import copy
import hashlib
import numpy as np
import pytest
import soundfile as sf
from skell_sound_match.challenger_gate import evaluate, _load


@pytest.fixture
def manifest(tmp_path):
    rng=np.random.default_rng(11); rate=8000; recipe='b'*64
    def save(name,x):
        p=tmp_path/(name+'.wav'); sf.write(p,x,rate,subtype='FLOAT')
        return dict(path=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    dev=save('dev',rng.normal(0,.03,(rate*6,2)))
    rows=[]
    for i in range(2):
        x=rng.normal(0,.03,(rate*6,2)); row={k:save(k+str(i),y) for k,y in
            dict(dry=x*.8,reference=x,baseline=x*.75,challenger=x*.99,stress=x*1.3).items()}
        rows.append(dict(row,group=str(i),recipe_sha256=recipe,stress_input_db=6,aligned_pair_verified=True))
    return dict(schema='skell.challenger-validation.v1',recipe_sha256=recipe,development=dict(groups=['dev'],dry_pcm_sha256=[_load(dev,tmp_path)[2]]),validation=rows)


def test_pass(manifest,tmp_path):
    result=evaluate(manifest,tmp_path)
    assert result['eligible'] and not result['approved'] and len(result['recordings'])==2


@pytest.mark.parametrize('mode',['group','dry','hash','recipe','stress','alignment','count','development'])
def test_reject(manifest,tmp_path,mode):
    a,b=manifest['validation']
    if mode=='group': b['group']=a['group']
    if mode=='dry': b['dry']=a['dry']
    if mode=='hash': b['reference']['sha256']='0'*64
    if mode=='recipe': b['recipe_sha256']='0'*64
    if mode=='stress': b['stress']=b['challenger']
    if mode=='alignment': b['aligned_pair_verified']=False
    if mode=='count': manifest['validation']=[a]
    if mode=='development': manifest['development']['groups']=[a['group']]
    with pytest.raises(ValueError): evaluate(manifest,tmp_path)


def test_unsafe_stress(manifest,tmp_path):
    b=manifest['validation'][1]; p=tmp_path/'unsafe.wav'
    x=np.random.default_rng(14).normal(0,.03,(48000,2)); x[100]=1.1
    sf.write(p,x,8000,subtype='FLOAT')
    b['stress']=dict(path=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    result=evaluate(manifest,tmp_path)
    assert not result['eligible'] and result['recordings'][0]['passed']
