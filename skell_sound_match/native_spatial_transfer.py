"""Reference-free structural stereo hypotheses from a retained native model.

This module produces M/S-to-L/R FIR matrices, not a new fit or a renderer.
Only the existing native engine may render and qualify resulting presets.
"""
from __future__ import annotations
import math
import numpy as np
from scipy import signal


def relative_side_transfer(taps, amount=1.0):
    """Recover bounded relative side response from a linear M/S native model.

    Input layout is [tap, input basis (mid, side), output (left, right)].
    The output preserves the mid exactly after the reported 128-sample lead.
    No audio or target reference is used. A historical transfer is a
    hypothesis, not proof of an equivalent original effect.
    """
    h = np.asarray(taps, dtype=np.float64)
    if (h.ndim != 3 or h.shape[1:] != (2, 2) or not 1 <= len(h) <= 16512
            or not np.isfinite(h).all() or np.max(np.abs(h)) > 16
            or np.max(np.abs(h).sum(axis=(0, 1))) > 128):
        raise ValueError('Invalid bounded historical FIR')
    if type(amount) not in (int, float) or not math.isfinite(amount) or not 0 <= amount <= 1:
        raise ValueError('Expected a finite blend between zero and one')
    size = max(8192, 1 << (len(h) - 1).bit_length())
    spectrum = np.fft.rfft(h[:, 0, :], n=size, axis=0)
    mid = (spectrum[:, 0] + spectrum[:, 1]) * .5
    side = (spectrum[:, 0] - spectrum[:, 1]) * .5
    reg = max(np.percentile(abs(mid)**2, 75) * .02, 1e-8)
    ratio = side * mid.conj() / (abs(mid)**2 + reg)
    ratio *= np.minimum(1., 2.5 / np.maximum(abs(ratio), 1e-8))
    ratio[0] = 0
    z = np.fft.irfft(ratio, n=size)
    lead, length = 128, 1024
    s = np.concatenate((z[-lead:], z[:length-lead]))
    s[:32] *= np.linspace(0, 1, 32)
    s[-128:] *= np.linspace(1, 0, 128)
    s *= amount
    m = np.zeros(length); m[lead] = 1.
    original = m * (1-amount)
    matrix = np.stack([m+s, m-s, original, -original], axis=1)
    return matrix, lead


def right_band_polarity(crossover_hz):
    """Fixed polarity hypothesis: retain low R, invert high R, preserve L.

    Linear-phase 257 taps at 44.1 kHz; do not call this a recovered original
    routing unless verified separately. Use native rendering for all scores.
    """
    if type(crossover_hz) not in (int, float) or not math.isfinite(crossover_hz) or not 80 <= crossover_hz <= 8000:
        raise ValueError('Unsupported crossover')
    low = signal.firwin(257, crossover_hz, fs=44100)
    identity = np.zeros(257); identity[128] = 1.
    right = 2*low - identity
    return np.stack([identity, right, identity, -right], axis=1), 128
