"""Codex power-domain tone fit, expressed as a bounded native M/S FIR proposal.
No audio is rendered here; the existing tournament renders exact package bytes.
"""
import numpy as np
from scipy import signal

RATE = 44100


def proposal(candidate, reference, strength=.8, max_db=6.):
    if np.iscomplexobj(candidate) or np.iscomplexobj(reference):
        raise ValueError('complex audio')
    y, t = (np.asarray(v, dtype=np.float64) for v in (candidate, reference))
    if any(v.ndim != 2 or v.shape[1] != 2 or not RATE <= len(v) <= 60*RATE
           or not np.isfinite(v).all() or np.mean(v*v) < 1e-14 for v in (y, t)):
        raise ValueError('invalid audio')
    if not (np.isfinite(strength) and 0 <= strength <= 1 and np.isfinite(max_db) and 0 < max_db <= 12):
        raise ValueError('invalid bounds')
    edges = np.geomspace(70., 16000., 13)
    centers = np.sqrt(edges[:-1]*edges[1:])
    f, power = signal.welch(y.mean(1), RATE, nperseg=2048)
    _, target = signal.welch(t.mean(1), RATE, nperseg=2048)
    group = np.searchsorted(edges, f, side='right')-1
    valid = (group >= 0) & (group < 12)
    basis = np.stack([np.interp(np.log(np.maximum(f, 1.)), np.log(centers), row) for row in np.eye(12)], axis=1)
    def bands(p):
        summed = np.bincount(group[valid], p[valid], minlength=12)
        return 10*np.log10(np.maximum(summed/max(summed.sum(), 1e-20), 1e-8))
    correction = np.zeros(12)
    target_bands = bands(target)
    for _ in range(5):
        error = target_bands-bands(power*10**((basis@correction)/10))
        correction = np.clip(correction+.9*(error-np.median(error)), -max_db, max_db)
    # Translate the predicted magnitude to a causal minimum-phase native FIR.
    grid = np.fft.rfftfreq(8192, 1/RATE)
    curve = np.interp(np.log(np.maximum(grid, 1.)), np.log(centers), correction)*strength
    curve *= np.minimum(1., grid/65)*np.clip((RATE/2-grid)/5000, 0., 1.)
    cep = np.fft.irfft(curve*np.log(10)/20, n=8192)
    cmin = np.zeros_like(cep)
    cmin[0], cmin[4096] = cep[0], cep[4096]
    cmin[1:4096] = 2*cep[1:4096]
    h = np.fft.irfft(np.exp(np.fft.rfft(cmin)))[:1025]
    h[-128:] *= np.cos(np.linspace(0, np.pi/2, 128))**2
    # Do not fabricate side energy or fit unstable near-mono width ratios.
    def width(a):
        return 10*np.log10(max(np.mean((a[:, 0]-a[:, 1])**2), 1e-14)/max(np.mean((a[:, 0]+a[:, 1])**2), 1e-14))
    yw, tw = width(y), width(t)
    side_db = np.clip(tw-yw, -max_db, max_db)*strength if yw > -40 and tw > -40 else 0.
    s = h*10**(side_db/20)
    mat = np.column_stack((h, h, s, -s)).astype(np.float32)
    if not np.isfinite(mat).all() or np.max(abs(mat)) > 16 or np.max(np.sum(abs(mat.reshape(len(mat), -1, 2)), axis=(0, 1))) > 128:
        raise ValueError('native FIR bounds exceeded')
    return mat
