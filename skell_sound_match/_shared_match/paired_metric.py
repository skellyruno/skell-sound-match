"""Authoritative paired metric, shared by native and historical research callers.

Extracted without changing formulas or numeric operations. No rendering or
legacy optimization dependency. Keep historical score versions separate.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
import numpy as np
from scipy import signal

BANDS = ((80, 160), (160, 350), (350, 700), (700, 1600),
         (1600, 4000), (4000, 8000), (8000, 14000))


@dataclass(frozen=True)
class Window:
    start: float
    end: float


def _features(audio: np.ndarray, sr: int, window: Window) -> dict:
    """Computationally cheap, differentiable-*agnostic* comparison features.

    Input should already be synchronized; no implicit time shifting or hidden
    reference audio is ever applied during rendering. RMS matching makes the
    score insensitive to overall gain, so loudness is audited separately.
    """
    lo, hi = round(window.start * sr), round(window.end * sr)
    x = audio[lo:hi]
    if len(x) < 512:
        raise ValueError("Too little audio")
    # Spectrum: Hann block average on exact same time interval. Summing power
    # before converting to dB keeps quiet bands stable.
    nperseg = min(4096, len(x))
    freqs, power = signal.welch(x, fs=sr, window="hann", nperseg=nperseg,
                                noverlap=nperseg // 2, axis=0)
    power = np.mean(power, axis=1)
    powers = []
    for low, high in BANDS:
        mask = (freqs >= low) & (freqs < min(high, sr * .49))
        powers.append(float(np.sum(power[mask]) * (freqs[1] - freqs[0]) + 1e-14))
    bands_db = 10 * np.log10(powers)
    # 25 ms RMS tracks vocal envelope, 10 ms hop for attack/release comparisons.
    win = max(128, round(sr * .025))
    hop = max(64, round(sr * .010))
    mid = (x[:, 0] + x[:, 1]) / 2
    side = (x[:, 0] - x[:, 1]) / 2
    # Batch the same contiguous RMS windows; preserve the original dtype,
    # per-window reduction order, scalar sqrt, floor and hop exactly.
    if len(mid) >= win:
        windows = np.lib.stride_tricks.sliding_window_view(mid, win)[::hop]
        # Bounded scratch space even for long, high-rate recordings.
        power = np.concatenate([np.mean(windows[i:i + 256] ** 2, axis=1)
                                for i in range(0, len(windows), 256)])
        env = np.asarray([math.sqrt(float(v) + 1e-14) for v in power])
    else:
        env = np.asarray([])
    rms = math.sqrt(float(np.mean(x ** 2)) + 1e-14)
    mid_rms = math.sqrt(float(np.mean(mid ** 2)) + 1e-14)
    side_rms = math.sqrt(float(np.mean(side ** 2)) + 1e-14)
    centered = x - np.mean(x, axis=0)
    norm = math.sqrt(float(np.sum(centered[:, 0] ** 2) * np.sum(centered[:, 1] ** 2)))
    correlation = float(np.sum(centered[:, 0] * centered[:, 1]) / norm) if norm > 1e-12 else 0.0
    return {"bands_db": bands_db, "env_db": 20 * np.log10(env + 1e-10),
            "rms_db": 20 * math.log10(rms), "lr_correlation": correlation,
            "side_mid_db": max(-40., 20 * math.log10(side_rms / mid_rms)),
            "crest_db": 20 * math.log10(max(float(np.max(np.abs(x))), 1e-12) / rms)}


def _score(ref: dict, candidate: dict) -> dict:
    # Match integrated loudness before comparing shape, like A/B playback.
    gain = ref["rms_db"] - candidate["rms_db"]
    band = float(np.mean(np.abs(candidate["bands_db"] + gain - ref["bands_db"])))
    # A fixed extraction floor shifts when gain is applied in feature space.
    # Clamp both envelopes at the same reference-relative noise floor so digital
    # silence cannot earn a better dynamics score from a mere gain change.
    floor = ref["rms_db"] - 80.
    env = float(np.mean(np.abs(np.maximum(candidate["env_db"] + gain, floor)
                               - np.maximum(ref["env_db"], floor))))
    width = abs(candidate["side_mid_db"] - ref["side_mid_db"])
    crest = abs(candidate["crest_db"] - ref["crest_db"])
    # All values in dB; width error is clamped so mono targets don't blow up.
    weighted = .42 * band + .32 * env + .18 * min(width, 20.) + .08 * crest
    return {"score": round(weighted, 6), "band_mae_db": round(band, 6),
            "envelope_mae_db": round(env, 6), "width_error_db": round(width, 6),
            "crest_error_db": round(crest, 6), "gain_to_match_db": round(gain, 6),
            "lr_correlation_error": abs(ref["lr_correlation"] - candidate["lr_correlation"])}


