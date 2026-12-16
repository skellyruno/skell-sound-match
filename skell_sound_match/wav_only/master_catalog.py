"""Persistent private catalog contracts and fail-closed listening coverage.

Audio, states, fitted parameters and owner decisions stay in the private JSON.
Stable IDs describe recording/stage identities, not interchangeable filenames.
"""
import hashlib
import json
from pathlib import Path


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def validate(catalog, previous=None):
    if catalog.get('schema') != 'skell.master-catalog.v1':
        raise ValueError('Unsupported master catalog')
    artifacts,presets,stages = [catalog[k] for k in ('artifacts','presets','stages')]
    for key,a in artifacts.items():
        if key != a['sha256'] or len(key)!=64 or any(c not in '0123456789abcdef'for c in key) or not a['locations']:
            raise ValueError('Invalid artifact identity')
        parent=a.get('parent_sha256')
        if parent is not None and (parent not in artifacts or parent==key):raise ValueError('Invalid excerpt parent')
    for key,p in presets.items():
        if not p['family'] or p['status'] not in ('protected','approved','unresolved','missing','experimental','deprioritized'):
            raise ValueError('Invalid preset identity/status')
        for a in p.get('approved',[]):
            if a not in artifacts:raise ValueError('Missing approved audio')
        if set(p.get('approved',[])) & (set(p.get('rejected',[]))|set(p.get('research_rejected',[]))):
            raise ValueError('Approved audio marked rejected')
    for key,s in stages.items():
        if s['preset_id'] not in presets or s['status'] not in ('active','protected','missing','deprioritized'):
            raise ValueError('Invalid stage')
        for role in ('source','reference'):
            if s.get(role) not in artifacts and s['status']!='missing':raise ValueError('Missing original stage audio')
        for a in s.get('candidates',[]):
            if a not in artifacts:raise ValueError('Missing historical candidate')
    if previous is not None:
        validate(previous)
        for kind in ('artifacts','presets','stages'):
            if set(previous[kind])-set(catalog[kind]):raise ValueError('Catalog identity disappeared')
        for key,p in previous['presets'].items():
            q=presets[key]
            if p['family']!=q['family'] or set(p.get('approved',[]))-set(q.get('approved',[])):
                raise ValueError('Preset family or listening winner disappeared')
            if p['status']=='protected' and q['status']!='protected':raise ValueError('Protected preset changed status')
        for key,s in previous['stages'].items():
            q=stages[key]
            if any(s.get(k)!=q.get(k)for k in ('preset_id','source','reference')):
                raise ValueError('Original stage pairing changed')
            if set(s.get('candidates',[]))-set(q.get('candidates',[])):
                raise ValueError('Historical candidate disappeared')
            if s['status']=='protected' and q['status']!='protected':raise ValueError('Protected stage changed status')
            if s['status']=='active' and q['status']not in ('active','protected') and not q.get('status_change_reason'):raise ValueError('Stage excluded without an explicit reason')
    return catalog


def coverage(catalog, groups):
    validate(catalog)
    covered=set();visible={k:set()for k in catalog['presets']}
    for g in groups:
        for key in g.get('catalog_stage_ids',[]):
            if key not in catalog['stages']:raise ValueError('Unknown listening stage')
            s=catalog['stages'][key]
            pairing=g.get('pairing',{})
            if any(pairing.get(k)!=s.get(k)for k in ('source','reference')):
                raise ValueError('Listening source/reference differs from catalog')
            if s['status']=='protected' and g.get('reviewable',True):raise ValueError('Protected stage requires another vote')
            p=catalog['presets'][s['preset_id']];rejected=set(p.get('rejected',[]))|set(p.get('research_rejected',[]))
            for t in g.get('tracks',[]):
                if t['role']in ('Dry','Reference'):continue
                h=t['sha256'];seen=set()
                while h is not None:
                    if h in seen:raise ValueError('Cyclic audio provenance')
                    seen.add(h)
                    if h in rejected:raise ValueError('Rejected audio returned to active listening')
                    if h not in catalog['artifacts']:raise ValueError('Unregistered listening candidate')
                    visible[s['preset_id']].add(h)
                    h=catalog['artifacts'][h].get('parent_sha256')
                if t['sha256']not in s.get('candidates',[]):raise ValueError('Candidate is not registered for this stage')
            covered.add(key)
    required={k for k,s in catalog['stages'].items()if s['status']in ('active','protected')}
    missing=sorted(required-covered)
    if missing:raise ValueError('Listening catalog omissions: '+', '.join(missing))
    for key,p in catalog['presets'].items():
        if set(p.get('current_approved',p.get('approved',[])))-visible[key]:raise ValueError('Current approved anchor omitted from listening: '+key)
    return dict(required=len(required),covered=len(covered & required),missing_assets=[k for k,s in catalog['stages'].items()if s['status']=='missing'],missing_checkpoints=catalog.get('missing_assets',[]),approved_presets=[k for k,p in catalog['presets'].items()if p.get('approved')],catalog_sha256=fingerprint(catalog))


def load(path):
    path=Path(path);catalog=json.loads(path.read_text(encoding='utf-8-sig'));guard=path.with_name('coverage_guard.json')
    if path.name=='catalog.json'and guard.exists():
        proof=json.loads(guard.read_text(encoding='utf-8-sig'));baseline=path.parent/proof['snapshot']
        if baseline.parent.resolve()!=path.parent.resolve():raise ValueError('Invalid coverage guard path')
        raw=baseline.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=proof['sha256']:raise ValueError('Coverage guard snapshot changed')
        return validate(catalog,json.loads(raw))
    return validate(catalog)


def verify_listening_audio(catalog,groups):
    """Verify original bytes and exact shared crop, allowing PCM24 rounding."""
    import numpy as np
    import soundfile as sf
    checked={}
    for g in groups:
        for key in g.get('catalog_stage_ids',[]):
            s=catalog['stages'][key]
            for role,label in (('source','Dry'),('reference','Reference')):
                clip=next((t for t in g['tracks']if t['role']==label),None)
                if clip is None:
                    if role=='source'and s.get('reference_only')and s['source']==s['reference']and all(t['role']=='Reference'for t in g['tracks']):continue
                    raise ValueError('Catalog comparison lacks '+label)
                original=s[role]
                if clip['sha256']==original:continue
                pair=g['pairing'];a,b=pair.get('start_frame'),pair.get('end_frame')
                if type(a)is not int or type(b)is not int or not 0<=a<b:raise ValueError('Missing exact original crop')
                if original not in checked:
                    paths=[Path(v['path'])for v in catalog['artifacts'][original]['locations']if isinstance(v,dict)and 'member'not in v]
                    p=next((p for p in paths if p.is_file()),None)
                    if p is None or hashlib.sha256(p.read_bytes()).hexdigest()!=original:raise ValueError('Original recording identity differs')
                    checked[original]=sf.read(p,always_2d=True,dtype='float32')
                x,rate=checked[original];y,sr=sf.read(clip['path'],always_2d=True,dtype='float32')
                if b>len(x)or rate!=sr or x[a:b].shape!=y.shape or not np.allclose(x[a:b],y,atol=1.3e-7,rtol=0):raise ValueError('Listening crop is not the original stage at the declared offset')
    return True
