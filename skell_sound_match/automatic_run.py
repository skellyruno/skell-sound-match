"""Bounded native candidate orchestration; no alternate audio renderer.

Callbacks must bind a pinned native processor and separate training/full data.
The validation callback is invoked once, after a candidate is frozen. Its
result cannot cause another fit, fallback selection or candidate substitution.
"""
from hashlib import sha256
from math import isfinite
from numbers import Real
from time import monotonic


def digest(data):
    return sha256(data).hexdigest()


def _number(x):
    return isinstance(x, Real) and not isinstance(x, bool) and isfinite(x)


def _valid(row, identity, renderer, phase):
    if not isinstance(row, dict) or any(row.get(k) != v for k, v in (
            ('preset_sha256', identity), ('renderer_sha256', renderer), ('phase', phase))):
        return False
    keys = ('score', 'gain_error_db', 'loudness_delta_lu', 'raw_envelope_mae_db',
            'nominal_peak_dbtp', 'stress_peak_dbtp')
    return all(_number(row.get(k)) for k in keys) and min(row['score'], row['raw_envelope_mae_db']) >= 0


def _hit(row, target, tolerance):
    return (row.get('component_guard') is True and row.get('stereo_guard') is True
            and row.get('geometry_pass') is True and row['score'] < target
            and abs(row['gain_error_db']) <= tolerance and abs(row['loudness_delta_lu']) <= tolerance
            and max(row['nominal_peak_dbtp'], row['stress_peak_dbtp']) <= -1.)


def _rank(row):
    return (row['score'] + .2*abs(row['gain_error_db']) + .2*abs(row['loudness_delta_lu'])
            + .1*row['raw_envelope_mae_db'])


def automatic_run(proposals, evaluate_training, validate_frozen, *, renderer_sha256,
                  max_proposals=24, max_attempts=48, target=.5, tolerance=1.):
    """Consume native preset bytes and return one frozen result or explicit failure.

    Training receipts require real nominal and +6 dB peak renders, no holdout
    metrics. A duplicate package is never rerendered. A bounded input count
    prevents a duplicate-only generator from running forever. Validation must
    independently measure the full Main, chronological guards and exact replay.
    This controller cannot authenticate callback evidence on its own.
    """
    if (not isinstance(renderer_sha256, str) or len(renderer_sha256) != 64
            or any(c not in '0123456789abcdef' for c in renderer_sha256)
            or type(max_proposals) is not int or type(max_attempts) is not int
            or not 1 <= max_proposals <= max_attempts <= 1024
            or not _number(target) or target <= 0 or not _number(tolerance) or tolerance < 0):
        raise ValueError('invalid campaign settings')
    start = monotonic()
    seen, rows, eligible = set(), [], []
    attempts = 0
    iterator = iter(proposals)
    while attempts < max_attempts and len(seen) < max_proposals:
        try:
            payload = next(iterator)
        except StopIteration:
            break
        attempts += 1
        if type(payload) is not bytes or not payload:
            continue
        key = digest(payload)
        if key in seen:
            continue
        seen.add(key)
        try:
            row = evaluate_training(payload)
            if not _valid(row, key, renderer_sha256, 'training'):
                raise ValueError('invalid training receipt')
            # Copy the evidence before advancing a caller-owned generator.
            row = dict(row)
            hit = _hit(row, target, tolerance)
            rows.append(dict(preset_sha256=key, target_hit=hit, score=row['score']))
            if hit:
                eligible.append((_rank(row), key, payload))
        except Exception as exc:
            rows.append(dict(preset_sha256=key, target_hit=False, error=type(exc).__name__))
    result = dict(status='no_training_match', attempts=attempts, unique=len(seen), rows=rows,
                  selected_sha256=None, validation_calls=0, whole_main_score=None,
                  promotion_approved=False, wall_seconds=0.)
    if eligible:
        _, key, payload = min(eligible, key=lambda item: (item[0], item[1]))
        result.update(status='validation_failed', selected_sha256=key, validation_calls=1)
        try:
            row = validate_frozen(payload)
            if _valid(row, key, renderer_sha256, 'whole_main'):
                result['whole_main_score'] = float(row['score'])
                if (_hit(row, target, tolerance) and row.get('repeat_exact') is True
                        and row.get('chronological_guard') is True):
                    result['status'] = 'qualified_research'
                    # Independent qualification is separate; a new-pair fit is
                    # not frozen-preset transfer to another performance.
                    result['preset_bytes'] = payload
        except Exception as exc:
            result['validation_error'] = type(exc).__name__
    result['wall_seconds'] = monotonic()-start
    return result
