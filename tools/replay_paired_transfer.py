"""Replay a hash-frozen native paired transfer on a new 44.1 kHz dry take."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from skell_sound_match.wav_only.native_paired_transfer import NativePairedTransfer
from tools.replay_calibrated_chain import digest


def replay(source, plan_path, model_path, output, matrix_library, dynamics_library, *, block=256):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    identities = {str(p): digest(p) for p in (source, plan_path, model_path, matrix_library, dynamics_library)}
    plan = json.loads(Path(plan_path).read_text(encoding='utf-8-sig'))
    if plan.get('schema') != 'skell.native-paired-transfer.v1' or plan.get('sample_rate') != 44100:
        raise ValueError('Unsupported frozen transfer')
    for key, path in (('model_sha256', model_path), ('matrix_sha256', matrix_library), ('dynamics_sha256', dynamics_library)):
        if digest(path) != plan[key]:
            raise ValueError('Frozen dependency identity differs')
    x, rate = sf.read(source, always_2d=True, dtype='float32')
    if rate != 44100 or x.shape[1] not in (1, 2):
        raise ValueError('Expected 44.1 kHz mono/stereo dry input')
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    with np.load(model_path, allow_pickle=False) as model:
        impulse = model['impulse']
    renderer = NativePairedTransfer(matrix_library, dynamics_library)
    y = renderer.render(x, impulse, lead=plan['lead'], compressor=plan.get('compressor'), gain=plan['gain'], block=block)
    peak = float(20*np.log10(max(float(np.max(abs(resample_poly(y, 4, 1, axis=0)))), 1e-15)))
    if peak > -1:
        raise ValueError('Render exceeds the frozen output peak limit')
    for path, expected in identities.items():
        if digest(path) != expected:
            raise ValueError('Input or dependency changed during replay')
    pending = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent, suffix='.wav', delete=False) as stream:
            pending = Path(stream.name)
            sf.write(stream, y, rate, format='WAV', subtype='FLOAT')
        if os.name == 'nt':
            os.rename(pending, output)
        else:
            os.link(pending, output)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return dict(output_sha256=digest(output), frames=len(y), peak_dbtp_4x=peak,
                lookahead_samples=plan['lead'], source_sha256=identities[str(source)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'plan', 'model', 'output', 'matrix_library', 'dynamics_library'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--block', type=int, default=256)
    a = parser.parse_args()
    print(json.dumps(replay(a.source,a.plan,a.model,a.output,a.matrix_library,a.dynamics_library,block=a.block),indent=2))
