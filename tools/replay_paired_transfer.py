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
from skell_sound_match.wav_only.native_limiter import NativeLimiter
from skell_sound_match.wav_only.input_calibration import fit_gain,apply_gain
from tools.replay_calibrated_chain import digest


def replay(source, plan_path, model_path, output, matrix_library, dynamics_library, *, block=256,limiter_library=None):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    paths=(source,plan_path,model_path,matrix_library,dynamics_library)+((limiter_library,)if limiter_library is not None else ())
    identities = {str(p): digest(p) for p in paths}
    plan = json.loads(Path(plan_path).read_text(encoding='utf-8-sig'))
    version=plan.get('schema')
    if version not in ('skell.native-paired-transfer.v1','skell.native-paired-transfer.v2') or plan.get('sample_rate') != 44100:
        raise ValueError('Unsupported frozen transfer')
    if version.endswith('.v2'):
        if limiter_library is None or digest(limiter_library)!=plan['limiter']['library_sha256']:raise ValueError('Frozen limiter identity differs')
    elif limiter_library is not None:raise ValueError('Version 1 has no limiter stage')
    for key, path in (('model_sha256', model_path), ('matrix_sha256', matrix_library), ('dynamics_sha256', dynamics_library)):
        if digest(path) != plan[key]:
            raise ValueError('Frozen dependency identity differs')
    x, rate = sf.read(source, always_2d=True, dtype='float32')
    if rate != 44100 or x.shape[1] not in (1, 2):
        raise ValueError('Expected 44.1 kHz mono/stereo dry input')
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    calibration=None
    if plan.get('input_calibration'):
        config=plan['input_calibration'];fraction=config['fraction'];seconds=config['max_seconds']
        if not np.isfinite(fraction)or not .1<=fraction<=1 or not np.isfinite(seconds)or not 1<=seconds<=30:raise ValueError('Invalid calibration prefix')
        frames=min(round(seconds*rate),round(len(x)*fraction))
        calibration=fit_gain(x[:frames],rate,target_db=config['target_db']);x=apply_gain(x,calibration)
    with np.load(model_path, allow_pickle=False) as model:
        impulse = model['impulse']
    renderer = NativePairedTransfer(matrix_library, dynamics_library)
    foundation_gain=plan['gain']if version.endswith('.v1')else plan['foundation_gain']
    y = renderer.render(x, impulse, lead=plan['lead'], compressor=plan.get('compressor'), gain=foundation_gain, block=block)
    latency=plan['lead']
    if version.endswith('.v2'):
        stage=plan['limiter'];gain=plan['final_gain']
        if not np.isfinite(gain)or not 0<gain<=8:raise ValueError('Invalid final gain')
        limiter=NativeLimiter(limiter_library);y=limiter.render(y,stage['controls'],block=block)*gain
        latency+=limiter.latency_samples(stage['controls'][2])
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
                lookahead_samples=latency, source_sha256=identities[str(source)],input_calibration=calibration)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'plan', 'model', 'output', 'matrix_library', 'dynamics_library'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--block', type=int, default=256)
    parser.add_argument('--limiter-library',type=Path)
    a = parser.parse_args()
    print(json.dumps(replay(a.source,a.plan,a.model,a.output,a.matrix_library,a.dynamics_library,block=a.block,limiter_library=a.limiter_library),indent=2))
