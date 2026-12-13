"""Run one bounded native research campaign against an aligned dry/Main pair.

Start packages are explicit native proposals, not automatically discovered
vendor chains. Only a training prefix is rendered during search. Full Main
and chronological regions are measured once for the frozen selection.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile

import numpy as np
import pyloudnorm as ln
import soundfile as sf
from scipy import signal

from native_package_io import decode
from native_stereo_guard import compare
from projection_candidates import projected_variants
from skell_sound_match.automatic_run import automatic_run, digest
from skell_sound_match.first_pass_diagnostics import raw_diagnostics


def pinned(path, expected):
    p = Path(path).resolve(strict=True)
    with p.open('rb') as f:
        actual = hashlib.file_digest(f,'sha256').hexdigest()
    if actual != expected:
        raise ValueError('input checksum mismatch')
    return p


def read(p):
    info = sf.info(p)
    if info.samplerate != 44100 or info.channels != 2 or not 13230 <= info.frames <= 44100*600:
        raise ValueError('expected bounded 44.1 kHz stereo')
    x, _ = sf.read(p,dtype='float32',always_2d=True)
    if not np.isfinite(x).all():
        raise ValueError('nonfinite audio')
    return x


def run(manifest, *, metric=None):
    if metric is None:
        from skell_sound_match.wav_only.vocal_knob_search import Window, _features, _score
        metric = lambda t,y: _score(_features(t,44100,Window(0,len(t)/44100)),_features(y,44100,Window(0,len(y)/44100)))
    if manifest.get('same_take') is not True or manifest.get('aligned') is not True or manifest.get('target_stage') != 'main':
        raise ValueError('explicit aligned same-take complete Main required')
    renderer_hash = manifest['renderer_sha256']
    renderer = pinned(manifest['renderer'],renderer_hash)
    src = pinned(manifest['dry'],manifest['dry_sha256'])
    ref = pinned(manifest['main'],manifest['main_sha256'])
    if manifest['dry_sha256'] == manifest['main_sha256']:
        raise ValueError('distinct original dry and Main required')
    x,t = read(src),read(ref)
    if x.shape != t.shape:
        raise ValueError('pair geometry differs')
    bpm = manifest['bpm']; split = manifest['split_frames']
    if (type(bpm) not in (int,float) or not math.isfinite(bpm) or not 20 <= bpm <= 400
            or len(split)!=2 or any(type(v) is not int for v in split)
            or not 88200 <= split[0] < split[1] < len(x)-13230 or split[1]-split[0]<13230):
        raise ValueError('invalid tempo or chronological split')
    cut, late = split
    def package(item):
        raw = pinned(item['path'],item['sha256']).read_bytes()
        if digest(raw)!=item['sha256']:
            raise ValueError('package changed during read')
        decode(raw)
        return raw
    baseline = package(manifest['baseline'])
    items = manifest['starts']
    if not isinstance(items,list) or not 1 <= len(items) <= 6:
        raise ValueError('one to six explicit start packages required')
    starts = [package(item) for item in items]
    meter = ln.Meter(44100)
    def level(y):
        v = float(meter.integrated_loudness(y))
        if not math.isfinite(v):
            raise ValueError('undefined integrated loudness')
        return v
    def peak(y):
        return float(20*np.log10(max(1e-12,np.max(np.abs(signal.resample_poly(y,16,1,axis=0))))))
    def improved(a,b):
        return (a['score']<b['score']-.001 and all(a[k]<=b[k]+tol for k,tol in [('band_mae_db',.1),('envelope_mae_db',.1),('width_error_db',.1),('crest_error_db',.1),('lr_correlation_error',.02)]) and abs(a['gain_to_match_db'])<=abs(b['gain_to_match_db'])+.2)
    with tempfile.TemporaryDirectory(prefix='skell-one-run-') as work:
        w=Path(work)
        # Include native filter lead allowance, but no reference after training.
        prefix=x[:min(len(x),cut+4096)]
        for name,a in [('prefix',prefix),('prefix-hot',prefix*np.float32(10**.3)),('full',x),('full-hot',x*np.float32(10**.3))]:
            sf.write(w/(name+'.wav'),a,44100,subtype='FLOAT')
        def render(raw,name):
            p=w/'candidate.skellpreset';p.write_bytes(raw);o=w/'render.wav';o.unlink(missing_ok=True)
            inp=w/(name+'.wav');n=sf.info(inp).frames;ih=digest(inp.read_bytes())
            pinned(renderer,renderer_hash)
            result=subprocess.run([str(renderer),'--preview-preset',str(p),str(inp),str(o),'0',str(bpm)],capture_output=True,text=True,timeout=90,check=True)
            m=re.search(r'removed latency (\d+) samples \| frames (\d+)',result.stdout)
            if not m or int(m[2])!=n or int(m[1])>65536 or sf.info(o).subtype!='FLOAT':
                raise ValueError('native alignment or format mismatch')
            y=read(o)
            pinned(renderer,renderer_hash)
            pinned(p,digest(raw));pinned(inp,ih)
            if len(y)!=n:raise ValueError('native frame count mismatch')
            return y,int(m[1])
        old,_=render(baseline,'prefix'); tt=t[:cut]; old=old[:cut]; bm=metric(tt,old); tl=level(tt)
        start_cache={}
        def proposals():
            for raw in starts:
                key=digest(raw)
                if key in start_cache:continue
                try:
                    y,l=render(raw,'prefix');start_cache[key]=(y,l)
                    yield raw
                    yield from projected_variants(raw,tl-level(y[:cut]))
                except (ValueError,RuntimeError,subprocess.SubprocessError):
                    continue
        def measures(raw,y,h,lat,hl,reference,base,phase,nominal_peak,stress_peak):
            m=metric(reference,y);b=metric(reference,base);r=raw_diagnostics(reference,y,44100)
            return dict(preset_sha256=digest(raw),renderer_sha256=renderer_hash,phase=phase,score=m['score'],gain_error_db=r['gain_error_db'],loudness_delta_lu=level(y)-level(reference),raw_envelope_mae_db=r['raw_envelope_mae_db'],nominal_peak_dbtp=nominal_peak,stress_peak_dbtp=stress_peak,component_guard=bool(improved(m,b)),stereo_guard=bool(compare(reference,base,y,44100)['passes']),geometry_pass=lat==hl)
        def train(raw):
            y,l=start_cache.pop(digest(raw)) if digest(raw) in start_cache else render(raw,'prefix')
            h,hl=render(raw,'prefix-hot')
            return measures(raw,y[:cut],h[:cut],l,hl,tt,old,'training',peak(y),peak(h))
        def full(raw):
            b,_=render(baseline,'full');y,l=render(raw,'full');h,hl=render(raw,'full-hot');z,zl=render(raw,'full')
            out=measures(raw,y,h,l,hl,t,b,'whole_main',peak(y),peak(h))
            out['repeat_exact']=bool(np.array_equal(y,z) and l==zl==hl)
            out['chronological_guard']=all(improved(metric(t[a:e],y[a:e]),metric(t[a:e],b[a:e])) and compare(t[a:e],b[a:e],y[a:e],44100)['passes'] for a,e in ((0,cut),(cut,late),(late,len(t))))
            return out
        result=automatic_run(proposals(),train,full,renderer_sha256=renderer_hash,max_proposals=24,max_attempts=48)
        pinned(src,manifest['dry_sha256']);pinned(ref,manifest['main_sha256'])
        return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    if a.manifest.stat().st_size>1_000_000 or a.output.exists():raise ValueError('invalid manifest or existing output')
    result=run(json.loads(a.manifest.read_text()));winner=result.pop('preset_bytes',None)
    a.output.mkdir(exist_ok=False)
    if winner is not None:(a.output/'research.skellpreset').write_bytes(winner)
    (a.output/'receipt.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(result['status'])
    return 0 if winner is not None else 1

if __name__=='__main__':
    raise SystemExit(main())
