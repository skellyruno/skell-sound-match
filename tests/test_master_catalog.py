import copy
import pytest
from skell_sound_match.wav_only.master_catalog import validate,coverage

def sample():
    a,b,c=['%064x'%i for i in (1,2,3)]
    return dict(schema='skell.master-catalog.v1',artifacts={k:dict(sha256=k,locations=['private/'+k])for k in (a,b,c)},presets={'p':dict(family='family',status='approved',approved=[c])},stages={'s':dict(preset_id='p',source=a,reference=b,candidates=[c],status='active')})

@pytest.mark.parametrize('kind',['artifacts','presets','stages'])
def test_identity_cannot_disappear(kind):
    old=sample();new=copy.deepcopy(old);new[kind].pop(next(iter(new[kind])))
    with pytest.raises(ValueError):validate(new,old)

def test_winner_and_original_pair_cannot_be_replaced():
    old=sample();new=copy.deepcopy(old);new['presets']['p']['approved']=[]
    with pytest.raises(ValueError):validate(new,old)
    new=copy.deepcopy(old);new['stages']['s']['source']=new['stages']['s']['reference']
    with pytest.raises(ValueError):validate(new,old)

def test_complete_lab_pairing_and_protection():
    c=sample();s=c['stages']['s'];g=dict(catalog_stage_ids=['s'],pairing=dict(source=s['source'],reference=s['reference']),tracks=[dict(role='A',sha256=s['candidates'][0])])
    assert coverage(c,[g])['covered']==1
    with pytest.raises(ValueError):coverage(c,[])
    with pytest.raises(ValueError):coverage(c,[{**g,'pairing':dict(source=s['reference'],reference=s['source'])}])
    s['status']='protected'
    with pytest.raises(ValueError):coverage(c,[g])
    assert coverage(c,[{**g,'reviewable':False}])['covered']==1

def test_history_candidates_survive_and_new_evidence_is_additive():
    old=sample();new=copy.deepcopy(old);new['stages']['s']['candidates']=[]
    with pytest.raises(ValueError):validate(new,old)
    new=copy.deepcopy(old);new['presets']['p']['notes']='new evidence';validate(new,old)

def test_rejected_candidate_cannot_return_to_lab():
    c=sample();h=c['presets']['p']['approved'].pop();c['presets']['p']['rejected']=[h];s=c['stages']['s']
    g=dict(catalog_stage_ids=['s'],pairing=dict(source=s['source'],reference=s['reference']),tracks=[dict(role='A',sha256=h)])
    with pytest.raises(ValueError,match='Rejected'):coverage(c,[g])

def test_actual_crop_and_offset_verification(tmp_path):
    import hashlib
    import numpy as np
    import soundfile as sf
    from skell_sound_match.wav_only.master_catalog import verify_listening_audio
    x=np.random.default_rng(130).normal(0,.02,(12000,2)).astype('f');original=tmp_path/'original.wav';clip=tmp_path/'clip.flac'
    sf.write(original,x,44100,subtype='PCM_24');decoded,_=sf.read(original,always_2d=True,dtype='float32');sf.write(clip,decoded[100:4100],44100,subtype='PCM_24')
    h=hashlib.sha256(original.read_bytes()).hexdigest();ch=hashlib.sha256(clip.read_bytes()).hexdigest()
    c=dict(artifacts={h:dict(locations=[dict(path=str(original))])},stages={'s':dict(source=h,reference=h)})
    g=dict(catalog_stage_ids=['s'],pairing=dict(start_frame=100,end_frame=4100),tracks=[dict(role=r,path=str(clip),sha256=ch)for r in ('Dry','Reference')])
    assert verify_listening_audio(c,[g])
    g['pairing']['start_frame']=101;g['pairing']['end_frame']=4101
    with pytest.raises(ValueError,match='offset'):verify_listening_audio(c,[g])

def test_persistent_guard_rejects_missing_stage_on_load(tmp_path):
    import json,hashlib
    from skell_sound_match.wav_only.master_catalog import load
    c=sample();raw=json.dumps(c).encode();(tmp_path/'snapshot.json').write_bytes(raw)
    (tmp_path/'coverage_guard.json').write_text(json.dumps(dict(snapshot='snapshot.json',sha256=hashlib.sha256(raw).hexdigest())))
    p=tmp_path/'catalog.json';p.write_bytes(raw);load(p)
    c['stages'].clear();p.write_text(json.dumps(c))
    with pytest.raises(ValueError,match='disappeared'):load(p)

def test_cropped_rejected_audio_cannot_evade_history():
    c=sample();h=c['presets']['p']['approved'].pop();c['presets']['p']['rejected']=[h];alias='%064x'%4
    c['artifacts'][alias]=dict(sha256=alias,locations=['clip'],parent_sha256=h)
    c['stages']['s']['candidates'].append(alias);s=c['stages']['s'];g=dict(catalog_stage_ids=['s'],pairing=dict(source=s['source'],reference=s['reference']),tracks=[dict(role='A',sha256=alias)])
    with pytest.raises(ValueError,match='Rejected'):coverage(c,[g])

def test_unregistered_candidate_is_rejected():
    c=sample();s=c['stages']['s'];g=dict(catalog_stage_ids=['s'],pairing=dict(source=s['source'],reference=s['reference']),tracks=[dict(role='A',sha256=s['source'])])
    with pytest.raises(ValueError,match='registered'):coverage(c,[g])

def test_approved_anchor_cannot_be_hidden_by_coverage_count():
    c=sample();s=c['stages']['s'];g=dict(catalog_stage_ids=['s'],pairing=dict(source=s['source'],reference=s['reference']),tracks=[])
    with pytest.raises(ValueError,match='approved anchor'):coverage(c,[g])
