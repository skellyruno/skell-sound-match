"""Score exact importable native presets using Skell Preset's actual preview processor.

No DSP implementation or fallback renderer here. Research receipts only.
The expected binary hash must come from a separately verified build receipt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

import numpy as np
import soundfile as sf

from latency_policy import require_low_latency
from native_stereo_guard import compare as compare_stereo


HEX = re.compile(r'[0-9a-f]{64}\Z')
REV = re.compile(r'[0-9a-f]{40}\Z')


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def pinned(path, expected):
    p = Path(path).resolve(strict=True)
    if not p.is_file() or not isinstance(expected, str) or not HEX.fullmatch(expected) or digest(p) != expected:
        raise ValueError('Input does not match pinned SHA256: ' + str(p))
    return p


def package_check(p):
    if p.suffix.lower() != '.skellpreset' or p.stat().st_size > 8_000_000:
        raise ValueError('Expected bounded native preset package')
    with zipfile.ZipFile(p) as z:
        if z.namelist() != ['preset.json'] or z.getinfo('preset.json').file_size > 8_000_000:
            raise ValueError('Expected exactly one native preset.json')
        doc = json.loads(z.read('preset.json'))
    slots = doc.get('chain')
    if doc.get('schemaVersion') != 2 or not isinstance(slots, list) or len(slots) != 16:
        raise ValueError('Expected schemaVersion 2 and 16 rack slots')
    if [s.get('slotId') for s in slots] != list(range(16)):
        raise ValueError('Invalid rack slot order')
    # Refuse hosted/native-FL state before invoking the processor (import may
    # instantiate external code). Keep the actual decoder as the final authority.
    if any(type(s.get('type')) is not int or not 0 <= s['type'] < 60 or s['type'] in (12, 58) for s in slots):
        raise ValueError('Only native rack packages are eligible')
    if doc.get('originalFlMixer') or any(s.get(k) for s in slots for k in ('hostBundle', 'hostClass', 'hostState', 'originalFLState', 'originalFLId')):
        raise ValueError('External/original-FL state is not eligible')


def audio(path, expected_rate=None, expected_frames=None):
    x, rate = sf.read(path, dtype='float32', always_2d=True)
    if x.shape[1] != 2 or not 32000 <= rate <= 192000 or len(x) < 1 or len(x) > 600 * rate:
        raise ValueError('Expected bounded stereo audio')
    if not np.isfinite(x).all() or (expected_rate is not None and rate != expected_rate) or (expected_frames is not None and len(x) != expected_frames):
        raise ValueError('Nonfinite or misaligned audio')
    return x, rate


def native_render(renderer, renderer_hash, preset, preset_hash, dry, output, rate, frames, bpm, timeout):
    pinned(renderer, renderer_hash)
    pinned(preset, preset_hash)
    input_hash = digest(dry)
    result = subprocess.run([str(renderer), '--preview-preset', str(preset), str(dry), str(output), '0', str(bpm)],
                            capture_output=True, text=True, timeout=timeout, check=False)
    if result.returncode != 0 or not output.is_file():
        raise RuntimeError('Native preview failed, no fallback: ' + str(result.returncode))
    match = re.search(r'removed latency (\d+) samples \| frames (\d+)', result.stdout)
    if not match or int(match[2]) != frames or int(match[1]) > 65536:
        raise RuntimeError('Missing or invalid native alignment receipt')
    require_low_latency(int(match[1]), rate)
    pinned(renderer, renderer_hash)
    pinned(preset, preset_hash)
    pinned(dry, input_hash)
    if sf.info(output).subtype != 'FLOAT':
        raise ValueError('Native renderer must emit float WAV')
    x, _ = audio(output, rate, frames)
    return x, int(match[1])


def improves(a, b):
    if not all(math.isfinite(float(v['score'])) for v in (a, b)) or a['score'] >= b['score'] - .000001:
        return False
    for field in ('band_mae_db', 'envelope_mae_db', 'width_error_db', 'crest_error_db'):
        if field in b and (field not in a or not math.isfinite(a[field]) or a[field] > b[field] + .1):
            return False
    if 'gain_to_match_db' in b and ('gain_to_match_db' not in a or not math.isfinite(a['gain_to_match_db']) or abs(a['gain_to_match_db']) > abs(b['gain_to_match_db']) + .2):
        return False
    return True


def run(manifest, output, *, features=None, score=None, peak=None):
    # Production uses existing canonical metric, not a new scoring scale.
    # Injection is for isolated orchestration regression tests only.
    if features is None or score is None or peak is None:
        from skell_sound_match.wav_only.vocal_knob_search import Window, _features, _score
        from skell_sound_match.wav_only.stereo_finish_audit import estimate_true_peak_db
        features = lambda x, sr, w: _features(x, sr, Window(*w))
        score, peak = _score, estimate_true_peak_db
    if manifest.get('schema') != 'skell.native-package-campaign.v1':
        raise ValueError('Unsupported campaign schema')
    for k in ('preset_revision', 'core_revision'):
        if not isinstance(manifest.get(k), str) or not REV.fullmatch(manifest[k]):
            raise ValueError('Expected declared exact build revisions')
    if manifest.get('same_take') is not True or not manifest.get('take_id') or not manifest.get('target_stage'):
        raise ValueError('Explicit aligned same-take identity required')
    renderer = pinned(manifest['renderer'], manifest['renderer_sha256'])
    dry = pinned(manifest['dry'], manifest['dry_sha256'])
    target = pinned(manifest['target'], manifest['target_sha256'])
    if dry == target or manifest['dry_sha256'] == manifest['target_sha256']:
        raise ValueError('Dry and reference must be distinct')
    source, sr = audio(dry)
    ref, _ = audio(target, sr, len(source))
    windows = manifest['windows']
    if set(windows) != {'train', 'development', 'late'}:
        raise ValueError('Expected train/development/late windows')
    end = 0.
    for k in ('train', 'development', 'late'):
        a, b = windows[k]
        if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (a,b)) or a < end or b-a < .3 or b > len(source)/sr:
            raise ValueError('Invalid ordered disjoint windows')
        end = b
    bpm = manifest.get('bpm', 120.)
    if not isinstance(bpm, (int,float)) or not math.isfinite(bpm) or not 40 <= bpm <= 260:
        raise ValueError('Invalid tempo')
    rows = manifest['candidates']
    if not isinstance(rows, list) or not 1 <= len(rows) <= 256:
        raise ValueError('Invalid bounded candidate list')
    packages = []
    seen = set()
    for row in rows:
        p = pinned(row['path'], row['sha256'])
        package_check(p)
        if row['sha256'] in seen:
            raise ValueError('Duplicate preset bytes')
        seen.add(row['sha256'])
        packages.append((p, row['sha256']))
    if 'baseline_sha256' not in manifest:
        raise ValueError('Declare retained native baseline hash or null for a new target')
    baseline_hash = manifest['baseline_sha256']
    stereo_guard = manifest.get('stereo_guard', False)
    if type(stereo_guard) is not bool or (stereo_guard and baseline_hash is None):
        raise ValueError('Stereo guard requires a retained native baseline')
    if baseline_hash is not None and baseline_hash not in seen:
        raise ValueError('Retained native baseline must be included')
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    reference = {k: features(ref, sr, windows[k]) for k in ('train', 'development')}
    results, eligible, selected = [], [], None
    with tempfile.TemporaryDirectory(prefix='native-match-', dir=output.parent) as work:
        w = Path(work)
        stress = w / 'stress.wav'
        sf.write(stress, source * np.float32(10**(6/20)), sr, subtype='FLOAT')
        for i, (p, h) in enumerate(packages):
            nominal, hot = w / f'{i}.wav', w / f'{i}-stress.wav'
            try:
                y, lat = native_render(renderer, manifest['renderer_sha256'], p, h, dry, nominal, sr, len(source), bpm, 180)
                z, hotlat = native_render(renderer, manifest['renderer_sha256'], p, h, stress, hot, sr, len(source), bpm, 180)
                nominal_peak, stress_peak = float(peak(y)), float(peak(z))
                if lat != hotlat or not all(math.isfinite(v) for v in (nominal_peak, stress_peak)) or max(nominal_peak, stress_peak) > -1.:
                    raise ValueError('Peak/latency gate failed')
                scores = {k: score(reference[k], features(y, sr, windows[k])) for k in reference}
                if not all(math.isfinite(float(v['score'])) for v in scores.values()):
                    raise ValueError('Nonfinite score')
                row = dict(sha256=h, status='safe_research', latency_frames=lat, nominal_peak_dbtp=nominal_peak,
                           stress_peak_dbtp=stress_peak, scores=scores, render_sha256=digest(nominal))
                # Never compute late scores for losing candidates or use them for selection.
                key = (scores['development']['score'], scores['train']['score'], h)
                eligible.append((key, p, h, nominal, row))
            except (RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
                row = dict(sha256=h, status='rejected', reason=str(exc))
            results.append(row)
        baseline = next((v for v in eligible if v[2] == baseline_hash), None)
        if baseline_hash is None:
            selected = min(eligible, default=None, key=lambda v: v[0])
        elif baseline is not None:
            contenders = [v for v in eligible if v[2] != baseline_hash and all(
                improves(v[4]['scores'][k], baseline[4]['scores'][k]) for k in ('train', 'development'))]
            if stereo_guard:
                old, _ = audio(baseline[3], sr, len(source))
                def region(x, k):
                    a, b = windows[k]
                    return x[round(a*sr):round(b*sr)]
                passing = []
                for v in contenders:
                    candidate, _ = audio(v[3], sr, len(source))
                    diagnostics = {k: compare_stereo(region(ref,k),region(old,k),region(candidate,k),sr)
                                   for k in ('train','development')}
                    v[4]['stereo_guard'] = diagnostics
                    if all(d['passes'] for d in diagnostics.values()):
                        passing.append(v)
                contenders = passing
            selected = min(contenders, default=None, key=lambda v: v[0])
        pinned(dry, manifest['dry_sha256'])
        pinned(target, manifest['target_sha256'])
        pinned(renderer, manifest['renderer_sha256'])
        receipt = dict(schema='skell.native-package-research-receipt.v1', status='no_safe_candidate',
                       renderer_sha256=manifest['renderer_sha256'], declared_preset_revision=manifest['preset_revision'],
                       declared_core_revision=manifest['core_revision'], dry_sha256=manifest['dry_sha256'],
                       target_sha256=manifest['target_sha256'], take_id=manifest['take_id'], target_stage=manifest['target_stage'],
                       sample_rate=sr, frames=len(source), bpm=bpm, windows=windows, candidates=results,
                       baseline_sha256=baseline_hash, stereo_guard_enabled=stereo_guard, independent_validation=False, production_approved=False)
        # Publish only complete research evidence in a newly-created directory.
        out = w / 'receipt'
        out.mkdir()
        if baseline_hash is not None:
            receipt['status'] = 'retained_baseline' if baseline is not None else 'baseline_not_verified'
        if baseline is not None:
            old_audio, _ = audio(baseline[3], sr, len(source))
            receipt['baseline_late'] = score(features(ref, sr, windows['late']), features(old_audio, sr, windows['late']))
        if selected:
            _, p, h, nominal, row = selected
            y, _ = audio(nominal, sr, len(source))
            late = score(features(ref, sr, windows['late']), features(y, sr, windows['late']))
            receipt.update(selected_sha256=h, selected_late=late)
            passes_late = math.isfinite(float(late['score']))
            if baseline is not None:
                passes_late &= improves(late, receipt['baseline_late'])
                if stereo_guard:
                    diagnostic = compare_stereo(region(ref,'late'),region(old_audio,'late'),region(y,'late'),sr)
                    receipt['selected_late_stereo_guard'] = diagnostic
                    passes_late &= diagnostic['passes']
            # Later data can veto selection but cannot select another contender.
            if passes_late:
                pinned(p, h)
                shutil.copyfile(p, out / 'winner.skellpreset')
                pinned(out / 'winner.skellpreset', h)
                receipt['status'] = 'research_candidate_only'
            else:
                receipt['status'] = 'late_veto'
        (out / 'receipt.json').write_text(json.dumps(receipt, indent=2, allow_nan=False) + '\n', encoding='utf-8')
        out.rename(output)
    return receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    if args.manifest.stat().st_size > 1_000_000:
        p.error('Manifest too large')
    result = run(json.loads(args.manifest.read_text()), args.output)
    print(result['status'])
    return 0 if result['status'] == 'research_candidate_only' else 1


if __name__ == '__main__':
    raise SystemExit(main())
