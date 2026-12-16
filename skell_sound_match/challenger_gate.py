"""Evaluate already-rendered, private challenger audio; never auto-promote.

The caller must establish recording identity, alignment and render provenance.
Hashes prevent accidental file substitution, not fraudulent provenance. A new
render at +6 dB input is required; scaling the nominal output is not equivalent.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from .spectral_stereo import compare, _peak, _ms


def _digest(value):
    if not isinstance(value,str) or len(value)!=64 or any(c not in '0123456789abcdef' for c in value):
        raise ValueError('invalid SHA256')
    return value


def _load(spec, root):
    p=(root/spec['path']).resolve(strict=True)
    if not p.is_relative_to(root) or p.suffix.lower() not in ('.wav','.flac'):
        raise ValueError('audio path must remain inside private root')
    with p.open('rb') as f:
        h=hashlib.sha256()
        for chunk in iter(lambda:f.read(1048576),b''):
            h.update(chunk)
        digest=h.hexdigest()
    if digest!=_digest(spec['sha256']):
        raise ValueError('audio hash mismatch')
    x,rate=sf.read(p,always_2d=True,dtype='float64')
    if not len(x) or not np.isfinite(x).all():
        raise ValueError('empty or nonfinite render')
    pcm=hashlib.sha256(np.asarray([rate,*x.shape],dtype='<i8').tobytes()+x.astype('<f8').tobytes()).hexdigest()
    return x,rate,pcm


def _errors(ref,x,rate):
    # Fixed alignment, no gain matching or hidden time shifting.
    residual=float(np.linalg.norm(ref-x)/max(1e-12,np.linalg.norm(ref)))
    n=rate//10
    def env(y):
        y=_ms(y[:len(y)//n*n]).reshape(-1,n,2)
        return 10*np.log10(np.maximum(np.mean(y*y,axis=1),1e-12))
    a,b=env(ref),env(x)
    mask=a>-65
    return residual,float(np.mean(abs(a-b)[mask])) if mask.any() else float('inf')


def _active_levels(x, rate):
    # Channel-linked RMS; mono and stereo dry recordings are permitted.
    n=rate//10
    return 10*np.log10(np.maximum(np.mean(x[:len(x)//n*n].reshape(-1,n,x.shape[1])**2,axis=(1,2)),1e-12))


def _stress_dropout(nominal, stress, rate):
    a,b=_active_levels(nominal,rate),_active_levels(stress,rate)
    active=a>-65
    # Conservative abstention, not a guarantee of identical rendering.
    if not active.any():
        return 1.0
    return float(np.mean(b[active] < a[active]-12))


def evaluate(manifest, root):
    """Strict per-recording gate on an explicitly declared untouched validation set.

    Development group IDs AND decoded dry PCM digests must be supplied. Validation
    identities must not overlap them, and at least two distinct groups are needed.
    This catches exact reuse; alternate crops/encodes still need provenance review.
    """
    root=Path(root).resolve(strict=True)
    if manifest.get('schema')!='skell.challenger-validation.v1':
        raise ValueError('invalid manifest schema')
    recipe=_digest(manifest['recipe_sha256'])
    development=manifest['development']
    raw_groups=development['groups']; raw_digests=development['dry_pcm_sha256']
    if not isinstance(raw_groups,list) or not isinstance(raw_digests,list) or any(not isinstance(g,str) or not g.strip() for g in raw_groups):
        raise ValueError('development provenance lists required')
    groups={g.strip().casefold() for g in raw_groups}; seen=set(map(_digest,raw_digests))
    if not groups or not seen:
        raise ValueError('development provenance required')
    rows=manifest['validation']
    if not isinstance(rows,list) or not 2<=len(rows)<=64:
        raise ValueError('two to 64 validation recordings required')
    results=[]
    for row in rows:
        group=row['group']
        if not isinstance(group,str) or not group.strip() or group.strip().casefold() in groups:
            raise ValueError('recording group overlap')
        groups.add(group.strip().casefold())
        if row['recipe_sha256']!=recipe or row['stress_input_db']!=6 or row.get('aligned_pair_verified') is not True:
            raise ValueError('frozen recipe, +6 dB stress and declared verified pairing required')
        files={k:_load(row[k],root) for k in ('dry','reference','baseline','challenger','stress')}
        dry,rate,pcm=files['dry']
        if pcm in seen:
            raise ValueError('decoded dry recording reuse')
        seen.add(pcm)
        if any(v[1]!=rate for v in files.values()):
            raise ValueError('sample-rate mismatch')
        ref,base,trial,stress=(files[k][0] for k in ('reference','baseline','challenger','stress'))
        if not 8000<=rate<=192000 or dry.shape[1] not in (1,2) or len(dry)<5*rate or len(dry)>len(ref) or np.count_nonzero(_active_levels(dry,rate)>-65)<10:
            raise ValueError('insufficient or incompatible dry recording')
        if stress.shape!=trial.shape or ref.shape!=base.shape or ref.shape!=trial.shape:
            raise ValueError('render shape mismatch')
        if files['stress'][2]==files['challenger'][2]:
            raise ValueError('stress render duplicates nominal output')
        result=compare(ref,base,trial,rate)
        old,new=_errors(ref,base,rate),_errors(ref,trial,rate)
        stress_peak=_peak(stress)
        stress_dropout=_stress_dropout(trial,stress,rate)
        # Independent gates on waveform and envelope, not a weighted average.
        passed=bool(result['eligible'] and stress_peak<=-1 and stress_dropout<=.10 and new[0]<=old[0]+.005 and new[1]<=old[1]+.10)
        results.append(dict(group=group,passed=passed,spectral=result,stress_peak_dbtp=stress_peak,stress_dropout_fraction=stress_dropout,
                            waveform_before=old[0],waveform_after=new[0],envelope_before=old[1],envelope_after=new[1]))
    return dict(recipe_sha256=recipe,eligible=all(r['passed'] for r in results),
                provenance='caller-declared; hashes checked, independence not independently established',
                approved=False,recordings=results)


def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path); p.add_argument('--root',type=Path,required=True)
    args=p.parse_args()
    if args.manifest.stat().st_size>1_000_000:
        p.error('manifest too large')
    print(json.dumps(evaluate(json.loads(args.manifest.read_text()),args.root),allow_nan=False,indent=2))


if __name__=='__main__':
    main()
