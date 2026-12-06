"""Experimental paired dry-vocal reconstruction, offline only.

Fit a short centered FIR on dry stereo and a bounded envelope-conditioned
basis. No reference audio or reference-dependent adaptation during replay.
Use only provenance-checked, aligned pairs. No automatic preset promotion.
"""
from dataclasses import dataclass
import numpy as np
from scipy.signal import fftconvolve, lfilter


@dataclass(frozen=True)
class Refit:
    rate: int
    level: float
    kernel: np.ndarray


def _audio(x, rate):
    x = np.asarray(x, dtype=np.float64)
    if (type(rate) is not int or not 8000 <= rate <= 192000 or x.ndim != 2
            or x.shape[1] != 2 or not len(x) or not np.isfinite(x).all()
            or np.max(abs(x)) > 8):
        raise ValueError('invalid audio or sample rate')
    return x


def _features(x, rate, level):
    a = -np.expm1(-1 / (.025 * rate))
    env = np.sqrt(np.maximum(lfilter([a], [1, a-1], np.mean(x*x, axis=1)), 1e-12))
    g = np.clip((env/max(level, 1e-6))**(-.5), .25, 4.)
    return np.c_[x, x*(g[:, None]-1)]


def fit(source, reference, rate, *, half=32, ridge=.003):
    """Fit training samples only. Limit to 12,000 deterministic regression rows."""
    x, y = _audio(source, rate), _audio(reference, rate)
    if (x.shape != y.shape or len(x) < rate or type(half) is not int
            or not 1 <= half <= 64 or not np.isfinite(ridge) or not .0001 <= ridge <= 1):
        raise ValueError('invalid training geometry or settings')
    level = float(np.sqrt(np.mean(x*x)))
    if min(level, np.sqrt(np.mean(y*y))) < 1e-5:
        raise ValueError('insufficient signal')
    f = _features(x, rate, level)
    ids = np.linspace(half, len(x)-half-1, min(12000, len(x)-2*half), dtype=int)
    rows = f[ids[:, None]-np.arange(-half, half+1)].reshape(len(ids), -1)
    gram = rows.T@rows/len(rows)
    lam = ridge*max(np.trace(gram)/len(gram), 1e-10)
    w = np.linalg.solve(gram+lam*np.eye(len(gram)), rows.T@y[ids]/len(rows))
    h = w.reshape(2*half+1, 4, 2)
    if not np.isfinite(h).all() or np.max(np.sum(abs(h), axis=(0, 1))) > 64:
        raise ValueError('excessive fitted gain')
    h.setflags(write=False)
    return Refit(rate, level, h)


def render(source, model, *, input_db=0.):
    """Replay frozen model. Peak protection is a separate downstream stage.

    Half-kernel lookahead is compensated by centered convolution; this is not
    a streaming implementation. Run the same recipe again for input stress.
    """
    if not isinstance(model, Refit):
        raise ValueError('invalid model')
    x = _audio(source, model.rate)
    h = np.asarray(model.kernel, dtype=float)
    if (not np.isfinite([model.level, input_db]).all() or not 1e-6 <= model.level <= 8
            or not -12 <= input_db <= 6 or h.ndim != 3 or h.shape[1:] != (4, 2)
            or not 3 <= len(h) <= 129 or len(h)%2 != 1 or not np.isfinite(h).all()
            or np.max(np.sum(abs(h), axis=(0, 1))) > 64):
        raise ValueError('invalid frozen model or input gain')
    f = _features(x*10**(input_db/20), model.rate, model.level)
    return np.column_stack([sum(fftconvolve(f[:, k], h[:, k, c], mode='same')
                                for k in range(4)) for c in range(2)])
