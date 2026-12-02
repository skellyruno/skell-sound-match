"""Bounded offline mid/side gain diagnostic; never promotes or writes presets.

Fit only on the early segment of a known, aligned pair, then score the later
segment with frozen gains. The split is not an independent recording. External
pairing/provenance verification is required; matching lengths is not proof.
"""
from __future__ import annotations

import numpy as np
from scipy.signal import resample_poly


def _audio(x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != 2 or not np.isfinite(x).all():
        raise ValueError("finite stereo frames required")
    if np.max(np.abs(x), initial=0) > 1:
        raise ValueError("input exceeds full scale")
    return x


def _ms(x):
    return np.column_stack(((x[:, 0] + x[:, 1]) / 2,
                            (x[:, 0] - x[:, 1]) / 2))


def _levels(x, block):
    n = len(x) // block
    rms = np.sqrt(np.mean(x[:n*block].reshape(n, block, 2)**2, axis=1))
    return 20*np.log10(np.maximum(rms, 1e-12))


def _peak(x):
    return float(20*np.log10(max(1e-12, np.max(np.abs(resample_poly(x, 4, 1, axis=0))))))


def diagnose(reference, candidate, rate, *, max_gain_db=3.0):
    """Return diagnostic metrics and frozen mid/side gains, never modified audio.

    Uses 100 ms nonoverlapping windows. Reject insufficient active overlap,
    regressions in either channel's level descriptor, and unsafe output peaks.
    The mid/side descriptors are level errors, not perceptual similarity scores.
    """
    if type(rate) is not int or not 8000 <= rate <= 192000:
        raise ValueError("invalid sample rate")
    if not np.isfinite(max_gain_db) or not 0 < max_gain_db <= 6:
        raise ValueError("invalid gain bound")
    ref, cand = _audio(reference), _audio(candidate)
    if ref.shape != cand.shape or len(ref) < 5*rate:
        raise ValueError("equal-length aligned stereo pair of at least five seconds required")
    block = rate // 10
    a, b = _levels(_ms(ref), block), _levels(_ms(cand), block)
    split = int(.6*len(a))
    active = (a > -65) & (b > -65)
    # Train only on overlap. Do not mistake silence or missing side for gain error.
    counts = [active[:split].sum(axis=0), active[split:].sum(axis=0)]
    if min(np.min(c) for c in counts) < 10:
        return {"status": "insufficient_overlap", "independent_holdout": False, "approved": False}
    delta = a-b
    gain = np.array([np.clip(np.median(delta[:split,j][active[:split,j]]),
                             -max_gain_db, max_gain_db) for j in range(2)])
    def errors(correction):
        d = np.abs(delta[split:] - correction)
        return np.array([np.mean(d[:,j][active[split:,j]]) for j in range(2)])
    before, after = errors(np.zeros(2)), errors(gain)
    ms = _ms(cand)*10**(gain/20)
    corrected = np.column_stack((ms[:,0]+ms[:,1], ms[:,0]-ms[:,1]))
    peak = _peak(corrected)
    eligible = bool(np.all(after <= before + 1e-9) and
                    np.sum(before-after) >= .1 and peak <= -1)
    return {"status": "diagnostic_candidate" if eligible else "retain_baseline",
            "gain_db_mid_side": gain.tolist(), "before_mae_db": before.tolist(),
            "after_mae_db": after.tolist(), "estimated_peak_dbtp": peak,
            "train_active_windows": counts[0].tolist(),
            "later_active_windows": counts[1].tolist(),
            "independent_holdout": False, "approved": False}
