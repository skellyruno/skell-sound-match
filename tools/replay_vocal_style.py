"""Replay a private frozen style plan on a dry recording without a reference/DAW."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import soundfile as sf
from skell_sound_match.wav_only.input_calibration import fit_gain, apply_gain
from skell_sound_match.wav_only.native_spatial_style import NativeSpatialStyle
from skell_sound_match.wav_only.dry_style98 import peak


def replay(plan_path, source_path, output_path, libraries, *, block=512):
    plan_path, source_path, output_path = map(Path, (plan_path, source_path, output_path))
    raw = plan_path.read_bytes()
    plan = json.loads(raw)
    if plan.get('schema') != 'skell.native-spatial-style.v1':
        raise ValueError('Unsupported frozen vocal style plan')
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    if set(libraries) != {'tone', 'flangus', 'delay', 'room'}:
        raise ValueError('Four native libraries required')
    before = {k: sha(p) for k, p in libraries.items()}
    if before != plan['library_sha256']:
        raise ValueError('Frozen native library identity differs')
    source_hash = sha(source_path)
    x, rate = sf.read(source_path, dtype='float32', always_2d=True)
    if rate != 44100 or x.shape[1] not in (1, 2) or len(x) < 2*rate:
        raise ValueError('Dry source requires at least two seconds at 44100 Hz')
    if x.shape[1] == 1:
        import numpy as np
        x = np.repeat(x, 2, axis=1)
    # Declared input-only calibration. It never reads the target or fit recordings.
    if plan['calibration'] != {'max_seconds': 3, 'fraction': .5, 'target_db': -24.}:
        raise ValueError('Unsupported input calibration declaration')
    cal = fit_gain(x[:min(3*rate, len(x)//2)])
    engine = NativeSpatialStyle(*(libraries[k] for k in ('tone', 'flangus', 'delay', 'room')))
    y = engine.render(apply_gain(x, cal), plan['recipe'], block=block)
    peak_db = peak(y)
    if peak_db > -1:
        raise ValueError('Frozen style exceeds -1 dBTP on this recording; output was not written')
    if sha(source_path) != source_hash or {k: sha(p) for k, p in libraries.items()} != before or sha(plan_path) != hashlib.sha256(raw).hexdigest():
        raise ValueError('Replay input identity changed')
    if output_path.suffix.lower() != '.flac':
        raise ValueError('Lossless .flac output required')
    with output_path.open('xb') as f:
        sf.write(f, y, rate, format='FLAC', subtype='PCM_24')
    return dict(plan_sha256=hashlib.sha256(raw).hexdigest(), source_sha256=source_hash,
                output_sha256=sha(output_path), library_sha256=before,
                calibration=cal, frames=len(y), sample_rate=rate, block=block,
                peak_dbtp_4x=peak_db,
                scope='frozen standalone offline replay; no reference audio or FL runtime')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan', type=Path); p.add_argument('source', type=Path); p.add_argument('output', type=Path)
    for name in ('tone', 'flangus', 'delay', 'room'):
        p.add_argument('--'+name+'-library', required=True, type=Path)
    p.add_argument('--block', type=int, default=512)
    a = p.parse_args()
    print(json.dumps(replay(a.plan, a.source, a.output,
                           {k: getattr(a, k+'_library') for k in ('tone', 'flangus', 'delay', 'room')},
                           block=a.block), indent=2))
