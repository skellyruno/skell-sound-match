"""Analytical final-trim proposals from measured native training renders.

No audio renderer or limiter. An infeasible interval indicates that gain alone
cannot satisfy both loudness and peak requirements. Re-render actual preset
bytes at nominal and stress levels before any qualification.
"""
from math import isfinite
from numbers import Real


def trim_proposal(*, gain_error_db, loudness_delta_lu, nominal_peak_dbtp,
                  stress_peak_dbtp, current_trim_db, trim_min_db=-24.,
                  trim_max_db=12., tolerance_db=1., tolerance_lu=1.,
                  peak_ceiling_dbtp=-1., safety_margin_db=.25):
    values = (gain_error_db, loudness_delta_lu, nominal_peak_dbtp,
              stress_peak_dbtp, current_trim_db, trim_min_db, trim_max_db,
              tolerance_db, tolerance_lu, peak_ceiling_dbtp, safety_margin_db)
    if not all(isinstance(v, Real) and not isinstance(v, bool) and isfinite(v) for v in values):
        raise ValueError('finite measured numbers required')
    if not (trim_min_db <= current_trim_db <= trim_max_db and
            min(tolerance_db, tolerance_lu, safety_margin_db) >= 0 and peak_ceiling_dbtp <= 0):
        raise ValueError('invalid trim bounds or safety limits')
    safe_upper = min(trim_max_db-current_trim_db,
                     peak_ceiling_dbtp-safety_margin_db-max(nominal_peak_dbtp,stress_peak_dbtp))
    control_lower = trim_min_db-current_trim_db
    lower = max(control_lower, -tolerance_db-gain_error_db, -tolerance_lu-loudness_delta_lu)
    upper = min(safe_upper, tolerance_db-gain_error_db, tolerance_lu-loudness_delta_lu)
    feasible = lower <= upper
    if safe_upper < control_lower:
        delta = None
        status = 'trim_range_exhausted'
    else:
        ideal = -(gain_error_db+loudness_delta_lu)/2
        delta = float(min(max(ideal, lower if feasible else control_lower), upper if feasible else safe_upper))
        status = 'trim_candidate' if feasible else 'requires_dynamic_peak_control'
    return dict(status=status, feasible=feasible, delta_db=delta,
                proposed_trim_db=None if delta is None else float(current_trim_db+delta),
                peak_loudness_gap_db=float(max(0., lower-safe_upper)),
                gain_loudness_conflict=abs(gain_error_db-loudness_delta_lu)>tolerance_db+tolerance_lu,
                predicted_only=True, promotion=False)
