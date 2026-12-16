"""Propose bounded edits to existing native module-59 recipe fields.

Only the canonical analysis metric examines the training reference. No audio
is produced here; every resulting package must go through the actual processor.
"""
from __future__ import annotations
import argparse
import copy
import json
import math
from pathlib import Path
import tempfile

import numpy as np
from native_package_sweep import decode, encode, sha
from score_native_packages import audio, digest, native_render, pinned, package_check
from skell_sound_match.wav_only.vocal_knob_search import BANDS, Window, _features


def propose(baseline, rendered, reference, sr, train):
    doc = decode(baseline)
    active = [s for s in doc['chain'] if s.get('enabled') is True]
    if len(active) != 1 or active[0]['type'] != 59:
        raise ValueError('Expected one native vocal recipe; preserve other rack types')
    slot = active[0]['slotId']
    state = json.loads(active[0]['nativeMatchState'])
    if state.get('schema') != 'skell.native-vocal-style.v1':
        raise ValueError('Unsupported native recipe')
    direct = state['recipe']['direct']
    if direct.get('post_bells'):
        raise ValueError('Preserve existing post EQ; use a separate bounded search')
    comp = direct['compressor']
    if len(comp) not in (4, 8):
        raise ValueError('Unsupported compressor recipe')
    if not (0 <= train[0] < train[1] <= len(rendered)/sr) or rendered.shape != reference.shape:
        raise ValueError('Misaligned training data')
    a = _features(rendered, sr, Window(*train))
    b = _features(reference, sr, Window(*train))
    # This only proposes parameters; it is not an alternate EQ audio renderer.
    delta = np.clip(b['bands_db'] - a['bands_db'] - (b['rms_db'] - a['rms_db']), -6, 6)
    centers = [math.sqrt(lo*hi) for lo, hi in BANDS]
    result = [('baseline', baseline)]
    seen = {sha(baseline)}
    def add(label, strength, slope_delta, slow_factor, output_trim):
        d = copy.deepcopy(doc);s = copy.deepcopy(state);r = s['recipe'];v = r['direct']
        if strength:
            v['post_bells'] = [[hz, .8, float(g*strength)] for hz, g in zip(centers, delta)]
        v['compressor'][3] = max(0., min(.98, comp[3]+slope_delta))
        v['compressor'][1] = max(10., comp[0], min(400., comp[1]*slow_factor))
        r['output_db'] = max(-48., min(18., r['output_db']+output_trim))
        text = json.dumps(s, separators=(',', ':'), allow_nan=False)
        if len(text.encode())>24000:
            raise ValueError('Native state size exceeds existing decoder')
        d['chain'][slot]['nativeMatchState'] = text
        raw = encode(d);h = sha(raw)
        if h not in seen:
            result.append((label, raw));seen.add(h)
    # Fixed train-derived grid. No feedback from development or late windows.
    for g in (.4, .8, 1.2):
        for trim in (0., -.75):
            add(f'post-eq-{g}-trim-{trim}', g, 0., 1., trim)
    for slope in (-.10, .10, .20):
        for time in (.6, 1.5):
            add(f'dynamics-{slope}-{time}', 0., slope, time, 0.)
            add(f'joint-{slope}-{time}', .8, slope, time, 0.)
    return result


def stage(manifest, output):
    base = next(c for c in manifest['candidates'] if c['sha256'] == manifest['baseline_sha256'])
    package = pinned(base['path'], base['sha256'])
    package_check(package)
    raw = package.read_bytes()
    target = pinned(manifest['target'], manifest['target_sha256'])
    dry = pinned(manifest['dry'], manifest['dry_sha256'])
    renderer = pinned(manifest['renderer'], manifest['renderer_sha256'])
    x, rate = audio(dry)
    t, _ = audio(target, rate, len(x))
    out = Path(output).resolve()
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='native-proposal-', dir=out.parent) as tmp:
        work = Path(tmp); baseline_render = work/'baseline.wav'
        y, latency = native_render(renderer, manifest['renderer_sha256'], package, base['sha256'],
                                   dry, baseline_render, rate, len(x), manifest.get('bpm', 120), 180)
        candidates = propose(raw, y, t, rate, manifest['windows']['train'])
        stage_dir = work/'stage'; stage_dir.mkdir()
        m = copy.deepcopy(manifest); m['candidates'] = []
        for i, (label, data) in enumerate(candidates):
            name = f'{i:03d}.skellpreset'; (stage_dir/name).write_bytes(data)
            m['candidates'].append(dict(path=str(out/name), sha256=sha(data), label=label))
        m['proposal_baseline_render_sha256'] = digest(baseline_render)
        m['proposal_baseline_latency'] = latency
        (stage_dir/'manifest.json').write_text(json.dumps(m, indent=2, allow_nan=False)+'\n')
        stage_dir.rename(out)
    return m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    stage(json.loads(a.manifest.read_text()), a.output)


if __name__ == '__main__':
    main()
