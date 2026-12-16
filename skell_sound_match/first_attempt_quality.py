"""Absolute loudness, spectral stereo and fail-closed training selection.

Analysis only: no normalization, delay fitting, rendering or promotion.
"""
import numpy as np
import pyloudnorm as pyln
from scipy import signal

from .first_pass_diagnostics import raw_diagnostics

BANDS = (40, 160, 350, 700, 1600, 4000, 8000, 14000, 20000)


def absolute_stereo_diagnostics(reference, candidate, sr):
    """Report original-level measurements on synchronized native outputs."""
    raw = raw_diagnostics(reference, candidate, sr)
    t, y = (np.asarray(x, dtype=np.float64) for x in (reference, candidate))

    def loudness(x):
        if len(x) < round(.4 * sr) or not np.any(x):
            return None
        with np.errstate(divide='ignore', invalid='ignore'):
            v = float(pyln.Meter(sr).integrated_loudness(x))
        return v if np.isfinite(v) else None

    lt, ly = loudness(t), loudness(y)

    def spectra(x):
        l, r = x.T
        a = np.column_stack((l, r, (l+r)*.5, (l-r)*.5))
        return signal.welch(a, sr, nperseg=min(4096, len(a)), axis=0)

    f, p = spectra(t)
    _, q = spectra(y)
    df = f[1] - f[0]
    ref_total = float(np.sum(p[:, 2:]) * df)
    active_floor = max(1e-12, ref_total * 1e-5)
    bands = []
    for lo, hi in zip(BANDS[:-1], BANDS[1:]):
        if lo >= sr/2:
            break
        hi = min(hi, sr/2)
        mask = (f >= lo) & (f < hi)
        a, b = (np.sum(z[mask], axis=0)*df for z in (p, q))
        at, bt = float(a[2]+a[3]), float(b[2]+b[3])
        if max(at, bt) < active_floor:
            continue
        def fraction(v):
            total = float(v[2]+v[3])
            return float(v[3]/total) if total >= active_floor else None
        def corr(v):
            den = np.sqrt(v[0]*v[1])
            return float(np.clip((v[2]-v[3])/den, -1, 1)) if den >= active_floor else None
        def delta(i):
            return float(10*np.log10(max(b[i], 1e-12)/max(a[i], 1e-12)))
        sa, sb, ca, cb = fraction(a), fraction(b), corr(a), corr(b)
        bands.append(dict(low_hz=lo, high_hz=hi, reference_active=at>=active_floor,
                          candidate_active=bt>=active_floor, reference_side_fraction=sa,
                          candidate_side_fraction=sb, side_fraction_error=None if sa is None or sb is None else abs(sa-sb),
                          reference_lr_correlation=ca, candidate_lr_correlation=cb,
                          correlation_error=None if ca is None or cb is None else abs(ca-cb),
                          mid_delta_db=delta(2), side_delta_db=delta(3)))
    return dict(reference_lufs=lt, candidate_lufs=ly,
                loudness_delta_lu=None if lt is None or ly is None else ly-lt,
                gain_error_db=raw['gain_error_db'], bands=bands)


def select_qualified_training(rows, *, target=.5, gain_ceiling_db=1., loudness_ceiling_lu=1.):
    """Select using training receipts only; holdout remains a veto, never a fit.

    Require explicit component/stereo guard and actual nominal/+6 dB native
    true-peak evidence. Missing or nonfinite measurements cannot qualify.
    This result is not a first-run or independent-transfer certification.
    """
    def number(v):
        return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_)) and np.isfinite(v)
    if not all(number(v) for v in (target, gain_ceiling_db, loudness_ceiling_lu)) or target <= 0 or min(gain_ceiling_db, loudness_ceiling_lu) < 0:
        raise ValueError('invalid thresholds')
    keys = ('score', 'gain_error_db', 'loudness_delta_lu', 'raw_envelope_mae_db', 'nominal_peak_dbtp', 'stress_peak_dbtp')
    def valid(r):
        return (r.get('train_guard_pass') is True and all(number(r.get(k)) for k in keys)
                and min(r['score'], r['raw_envelope_mae_db']) >= 0
                and max(r['nominal_peak_dbtp'], r['stress_peak_dbtp']) <= -1.)
    def hit(r):
        return r['score'] < target and abs(r['gain_error_db']) <= gain_ceiling_db and abs(r['loudness_delta_lu']) <= loudness_ceiling_lu
    eligible = [(i,r) for i,r in enumerate(rows) if valid(r)]
    if not eligible:
        return dict(index=None, train_target_hit=False, promotion=False)
    i,r = min(eligible, key=lambda v: (not hit(v[1]), v[1]['score']+.2*abs(v[1]['gain_error_db'])+.2*abs(v[1]['loudness_delta_lu'])+.1*v[1]['raw_envelope_mae_db'], v[0]))
    return dict(index=i, train_target_hit=bool(hit(r)), promotion=False)
