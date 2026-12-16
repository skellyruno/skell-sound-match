"""Offline research replay for private mono-input envelope/FIR banks.

Build in a VS developer prompt with cl /O2 /LD envelope_fir.cpp.
Run python replay_envelope.py DLL BANK.npz DRY.wav OUTPUT.wav.
"""
import argparse
import ctypes as ct
from pathlib import Path

import numpy as np
import soundfile as sf


def replay(library, bank, samples, rate):
    if rate != int(bank["sr"]):
        raise ValueError("Bank and input rates differ")
    x = np.ascontiguousarray(samples, dtype=np.float32)
    if x.ndim != 1 or not 0 < x.size < 2**29 or not np.isfinite(x).all():
        raise ValueError("Expected finite mono input")
    x = x * float(bank["scale"])
    h = np.ascontiguousarray(bank["h"], dtype=np.float32)
    if h.ndim != 2 or h.shape[1] != 2 or not 64 < len(h) <= 65536:
        raise ValueError("Expected stereo taps with 64 samples of lookahead")
    gain = float(bank["gain"])
    mix = float(bank.get("mix", 0))
    ratio = float(bank.get("r", 1))
    if not (0 <= mix <= 1 and 0 < gain <= 1 and 0 < ratio < 1000):
        raise ValueError("Invalid mix parameters")
    fn = ct.CDLL(str(Path(library).resolve())).reconstruct
    ptr = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
    fn.argtypes = [ptr, ptr, ct.c_int, ptr, ct.c_int, ct.c_int] + [ct.c_float]*4
    fn.restype = None
    out = np.zeros((len(x), 2), np.float32)
    for params, weight in [(bank["p"], 1-mix), ((.04, .001, .6, 0), mix*ratio)]:
        if not weight:
            continue
        attack, release, power, drive = map(float, params)
        if not (0 < attack <= 1 and 0 < release <= 1 and 0 <= power <= 2 and 0 <= drive <= 100):
            raise ValueError("Invalid detector parameters")
        branch = np.zeros_like(out)
        fn(x, branch, len(x), h*weight, len(h), 64, attack, release, power, drive)
        out += branch
    out *= gain
    if not np.isfinite(out).all():
        raise ValueError("Nonfinite render")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("library", "bank", "dry", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    dry, sr = sf.read(args.dry, dtype="float32", always_2d=True)
    if dry.shape[1] > 2:
        parser.error("Supply mono or stereo dry vocals")
    with np.load(args.bank, allow_pickle=False) as model:
        audio = replay(args.library, model, dry.mean(axis=1), sr)
    with args.output.open("xb") as output:
        sf.write(output, audio, sr, format="WAV", subtype="FLOAT")
