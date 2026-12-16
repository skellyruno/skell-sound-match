"""Apply an exact native vocal profile; optionally measure a new paired Main.

The reference is read after rendering, never used as input to the renderer.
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

import numpy as np
import soundfile as sf
from scipy import signal
from .transfer_guard import classify
from .first_pass_diagnostics import raw_diagnostics
from .first_attempt_quality import absolute_stereo_diagnostics
from .wav_only.vocal_knob_search import Window, _features, _score


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def read(path):
    x, rate = sf.read(path, dtype='float32', always_2d=True)
    if rate != 44100 or x.shape[1] != 2 or len(x) < 13230 or not np.isfinite(x).all():
        raise ValueError('Expected finite 44.1 kHz stereo audio, at least 0.3 seconds')
    if np.mean(x.astype('float64')**2) < 1e-14:
        raise ValueError('Insufficient signal')
    return x


def pcm(x):
    return hashlib.sha256(np.asarray([44100, *x.shape], dtype='<i8').tobytes() + x.astype('<f4').tobytes()).hexdigest()


def peak(x):
    return float(20 * np.log10(max(1e-12, np.max(np.abs(signal.resample_poly(x, 16, 1, axis=0))))))


def apply(manifest_path, name, renderer, dry, output, bpm, main=None, confirmed_pair=False, fresh_take=False):
    manifest_path, renderer, dry, output = map(lambda p: Path(p).resolve(), (manifest_path, renderer, dry, output))
    main = None if main is None else Path(main).resolve()
    if output.exists() or output.suffix.lower() != '.wav':
        raise ValueError('Output must be a new WAV path; existing files are protected')
    if not math.isfinite(bpm) or not 20 <= bpm <= 400:
        raise ValueError('Specify the actual tempo in BPM')
    m = json.loads(manifest_path.read_text())
    if m.get('schema') != 'skell.frozen-main-profiles.v1':
        raise ValueError('Unsupported profile manifest')
    profile = dict(m['profiles'][name], known_dry_pcm_sha256=m['known_dry_pcm_sha256'],
                   known_main_pcm_sha256=m['known_main_pcm_sha256'])
    filename = profile['preset']
    if Path(filename).name != filename:
        raise ValueError('Invalid preset filename')
    preset = manifest_path.parent / 'profiles' / filename
    if sha(preset) != profile['preset_sha256'] or sha(renderer) != m['renderer_sha256']:
        raise ValueError('Preset or renderer identity mismatch')
    x = read(dry)
    pair = dict(preset_sha256=sha(preset), dry_pcm_sha256=pcm(x), main_pcm_sha256=None)
    classify(profile, pair)  # Validate registry before rendering.
    with tempfile.TemporaryDirectory(prefix='skell-frozen-') as tmp:
        w = Path(tmp)
        def render(src, dst):
            r = subprocess.run([str(renderer), '--preview-preset', str(preset), str(src), str(dst), '0', str(bpm)],
                               capture_output=True, text=True, timeout=180, check=True)
            match = re.search(r'removed latency (\d+) samples \| frames (\d+)', r.stdout)
            y = read(dst)
            if not match or int(match[2]) != len(x) or y.shape != x.shape:
                raise ValueError('Native render geometry differs from dry input')
            return y, int(match[1])
        src = w/'dry.wav'; sf.write(src, x, 44100, subtype='FLOAT')
        y, lead = render(src, w/'result.wav')
        report = dict(profile=name, preset_sha256=sha(preset), renderer_sha256=sha(renderer), bpm=bpm,
                      dry_pcm_sha256=pcm(x), frames=len(x), nominal_peak=peak(y), archived_score=profile.get('whole_main_error'))
        if main is not None:
            if not confirmed_pair:
                raise ValueError('Confirm same take, same original Main preset and aligned export before measuring')
            t = read(main)
            if t.shape != x.shape:
                raise ValueError('Main and dry must have identical frames and channel geometry')
            pair.update(main_pcm_sha256=pcm(t), same_take=True, same_main_preset=True, aligned=True, fresh_take_confirmed=fresh_take)
            win = Window(0, len(x)/44100)
            metrics = _score(_features(t, 44100, win), _features(y, 44100, win))
            hot = w/'hot.wav'; sf.write(hot, x*np.float32(10**.3), 44100, subtype='FLOAT')
            h, hl = render(hot, w/'hot-out.wav'); z, zl = render(src, w/'repeat.wav')
            metrics.update(nominal_peak=report['nominal_peak'], stress_peak=peak(h), repeat_exact=bool(np.array_equal(y,z) and lead==hl==zl))
            report['metrics'] = metrics
            report['raw_diagnostics'] = raw_diagnostics(t, y, 44100)
            report['absolute_stereo_diagnostics'] = absolute_stereo_diagnostics(t, y, 44100)
            report['assessment'] = classify(profile, pair, metrics)
            report['main_pcm_sha256'] = pair['main_pcm_sha256']
        else:
            report['assessment'] = classify(profile, pair)
        if sha(preset) != profile['preset_sha256'] or sha(renderer) != m['renderer_sha256']:
            raise ValueError('Frozen identities changed during evaluation')
        # Exclusive create avoids overwriting even if a path appears during the render.
        with output.open('xb') as dst, (w/'result.wav').open('rb') as src_file:
            shutil.copyfileobj(src_file, dst)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ('manifest','profile','renderer','dry','output'):
        p.add_argument('--'+flag, required=True)
    p.add_argument('--bpm', required=True, type=float)
    p.add_argument('--main')
    p.add_argument('--confirmed-pair', action='store_true')
    p.add_argument('--fresh-take', action='store_true')
    a=p.parse_args()
    print(json.dumps(apply(a.manifest,a.profile,a.renderer,a.dry,a.output,a.bpm,a.main,a.confirmed_pair,a.fresh_take),indent=2,allow_nan=False))


if __name__ == '__main__':
    main()
