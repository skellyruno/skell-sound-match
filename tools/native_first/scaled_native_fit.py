"""Training-only native proposal fitting, never a replacement renderer.

Per-frequency, per-basis regularization avoids penalizing low-energy dynamics
features as if they had the energy of the direct vocal path.
"""
import numpy as np
from scipy import signal


def native_basis(x, kind):
    x = np.asarray(x, dtype=np.float32)
    m = x.mean(1)
    if kind == 0:
        return np.column_stack((m, (x[:, 0]-x[:, 1])*.5))
    p = m.astype(float)**2
    en = []
    for ms in (3, 85, 85, 350):
        a = -np.expm1(-1000/(44100*ms))
        en.append(np.sqrt(np.maximum(signal.lfilter([a], [1, a-1], p), 1e-12)))
    a, g, v, w = en
    g = np.clip(np.maximum(a, g)/.063, .03, 30)
    return np.column_stack((m, m*(np.clip(g**-.5, .2, 4)-1),
                            m*(np.clip(g**-.85, .1, 6)-1),
                            m*(np.clip(a/(v+1e-6), .2, 4)-1),
                            m*(np.clip(v/(w+1e-6), .2, 4)-1),
                            m*np.abs(m)/(.08+np.abs(m))))


def scaled_fit(x, t, kind, taps, reg):
    x, t = (np.asarray(v) for v in (x, t))
    if (x.ndim != 2 or x.shape[1] != 2 or x.shape != t.shape or
            len(x) < 44100 or len(x) > 44100*600 or
            np.iscomplexobj(x) or np.iscomplexobj(t) or
            not all(np.isfinite(v).all() for v in (x, t)) or
            min(np.mean(x.astype(float)**2), np.mean(t.astype(float)**2)) < 1e-14):
        raise ValueError('expected finite aligned 44.1 kHz stereo training audio')
    if (type(kind) is not int or kind not in (0, 4) or type(taps) is not int or
            taps not in (1025, 4097) or type(reg) not in (int, float) or
            not np.isfinite(reg) or not .001 <= reg <= .2):
        raise ValueError('invalid bounded model configuration')
    b = native_basis(x, kind)
    n = 8192
    hop = n//2
    stft = lambda a: np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a, n, axis=0)[::hop].transpose(0, 2, 1)*np.hanning(n)[None, :, None], axis=1)
    X, Y = stft(b), stft(t)
    cov = np.einsum('nfi,nfj->fij', X.conj(), X, optimize=True)
    cross = np.einsum('nfi,nfj->fij', X.conj(), Y, optimize=True)
    diag = np.maximum(np.diagonal(cov, axis1=1, axis2=2).real, 0)
    floor = np.maximum(np.percentile(diag, 75, axis=0)*.015, 1e-10)
    regularizer = reg*(diag+floor)
    h = np.linalg.solve(cov+regularizer[:, :, None]*np.eye(b.shape[1])[None], cross)
    h *= np.minimum(1, 8/np.maximum(abs(h), 1e-12))
    z = np.fft.irfft(h, n=n, axis=0)
    z = np.concatenate([z[-128:], z[:taps-128]], axis=0)
    z[:128] *= np.sin(np.linspace(0, np.pi/2, 128))[:, None, None]**2
    tail = min(512, (taps-128)//4)
    z[-tail:] *= np.cos(np.linspace(0, np.pi/2, tail))[:, None, None]**2
    z *= min(1., 120/max(np.sum(abs(z), axis=(0, 1))))
    return z.reshape(taps, -1)


def style_curve(candidate, reference, global_db, strength):
    """Different-performance envelope distributions, not aligned waveforms."""
    y, t = (np.asarray(v, dtype=np.float64) for v in (candidate, reference))
    if (any(v.ndim != 2 or v.shape[1] != 2 or not 44100 <= len(v) <= 44100*600
            or not np.isfinite(v).all() or np.mean(v*v) < 1e-14 for v in (y, t))
            or type(global_db) not in (int, float) or not -24 <= global_db <= 24
            or type(strength) not in (int, float) or not 0 <= strength <= 1):
        raise ValueError('invalid unpaired training excerpts')
    def env(v, db):
        p = np.mean(v*v, axis=1)*10**(-db/10)
        a = -np.expm1(-1000/(44100*25))
        e = 10*np.log10(np.maximum(signal.lfilter([a], [1, a-1], p), 1e-12))[::441]
        return e[e > max(-85, np.percentile(e, 90)-45)]
    x, z = env(y, global_db), env(t, 0)
    if min(len(x), len(z)) < 13:
        raise ValueError('insufficient active envelope coverage')
    q = np.linspace(5, 95, 13)
    xq, zq = np.percentile(x, q), np.percentile(z, q)
    delta = zq-xq
    delta -= delta[6]
    knots = np.array([-110, -80, -60, -45, -34, -24, -12, 0.])
    v = np.interp(knots, xq, delta)
    return knots.tolist(), np.clip(v*strength, -8, 8).tolist()
