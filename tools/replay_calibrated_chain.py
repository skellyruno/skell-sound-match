"""Replay a frozen vocal chain with input-only gain calibration on a new take."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from skell_sound_match.wav_only.dry_chain import DryChain
from skell_sound_match.wav_only.dynamic_band import replay as band_replay
from skell_sound_match.wav_only.input_calibration import fit_gain, apply_gain


def digest(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b""):
            result.update(chunk)
    return result.hexdigest()


def replay(source, plan_path, output, tone_library, flangus_library, *, block=256):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    plan_bytes = Path(plan_path).read_bytes()
    plan_hash = hashlib.sha256(plan_bytes).hexdigest()
    plan = json.loads(plan_bytes.decode("utf-8-sig"))
    if plan.get("schema") != "skell.calibrated-chain.v1":
        raise ValueError("Unsupported calibrated chain plan")
    for key, path in (("tone_library_sha256", tone_library),
                      ("flangus_library_sha256", flangus_library)):
        if digest(path) != plan[key]:
            raise ValueError("Native renderer identity differs from the frozen plan")
    source_hash = digest(source)
    x, rate = sf.read(source, dtype="float32", always_2d=True)
    if rate != plan["sample_rate"] or x.shape[1] not in (1, 2):
        raise ValueError("Source rate or channel count differs from the plan")
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    config = plan["input_calibration"]
    fraction, seconds = config["fraction"], config["max_seconds"]
    if not .1 <= fraction <= 1 or not 1 <= seconds <= 30:
        raise ValueError("Invalid calibration prefix")
    frames = min(round(seconds*rate), int(len(x)*fraction))
    calibration = fit_gain(x[:frames], rate, target_db=config["target_db"])
    renderer = DryChain(tone_library, flangus_library)
    y = renderer.render(apply_gain(x, calibration), plan["chain"], rate=rate, block=block)
    if plan.get("conditioning"):
        if rate != 44100:
            raise ValueError("Conditioning requires 44.1 kHz")
        stage = plan["conditioning"]
        y = band_replay(y, stage["recipe"], stage["strength"])
    width, trim = plan.get("width", 1.), plan.get("final_gain_db", 0.)
    if not np.isfinite(width) or not .25 <= width <= 3 or not np.isfinite(trim) or not -36 <= trim <= 6:
        raise ValueError("Invalid final gain or stereo width")
    mid = y.mean(1, keepdims=True)
    y = np.asarray((mid+width*(y-mid))*10**(trim/20), dtype="float32")
    peak = float(20*np.log10(max(np.max(abs(resample_poly(y,4,1,axis=0))), 1e-15)))
    if not np.isfinite(y).all() or peak > -1.:
        raise ValueError("Render failed the finite-output or estimated peak check")
    if digest(source) != source_hash:
        raise ValueError("Source changed during replay")
    if digest(plan_path) != plan_hash:
        raise ValueError("Plan changed during replay")
    if digest(tone_library) != plan["tone_library_sha256"] or digest(flangus_library) != plan["flangus_library_sha256"]:
        raise ValueError("Native renderer changed during replay")
    pending = None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent,suffix=".wav",delete=False) as stream:
            pending = Path(stream.name)
            sf.write(stream,y,rate,format="WAV",subtype="FLOAT")
        if os.name == "nt":
            os.rename(pending,output)
        else:
            os.link(pending,output)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    pcm_hash = hashlib.sha256(np.ascontiguousarray(y,dtype="<f4").tobytes()).hexdigest()
    return dict(source_sha256=source_hash,output_sha256=digest(output),pcm_sha256=pcm_hash,
                frames=len(y),sample_rate=rate,input_calibration=calibration,
                peak_dbtp_4x=peak,plan_sha256=plan_hash)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "plan", "output", "tone_library", "flangus_library"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--block", type=int, default=256)
    args = parser.parse_args()
    print(json.dumps(replay(args.source,args.plan,args.output,args.tone_library,
                            args.flangus_library,block=args.block),indent=2))


if __name__ == "__main__":
    main()
