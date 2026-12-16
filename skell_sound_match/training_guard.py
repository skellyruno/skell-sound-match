"""Training-only robust selection of native research proposals, never promotion."""
from __future__ import annotations

import math
import re
from numbers import Real

WINDOWS = ('train', 'first', 'second')
COMPONENTS = {'band_mae_db': .10, 'envelope_mae_db': .10,
              'width_error_db': .10, 'crest_error_db': .10,
              'lr_correlation_error': .02}


def _finite(value):
    return isinstance(value, Real) and not isinstance(value, bool) and math.isfinite(value)


def _valid(scores):
    if not isinstance(scores, dict) or set(scores) != set(WINDOWS):
        return False
    for m in scores.values():
        if not isinstance(m, dict):
            return False
        for k in ('score', *COMPONENTS):
            if not _finite(m.get(k)) or m[k] < 0:
                return False
        if not _finite(m.get('gain_to_match_db')):
            return False
    return True


def eligible(baseline, row, rate=44100):
    """Fail closed on malformed or non-training metrics and latency reports."""
    if type(rate) is not int or not 32000 <= rate <= 192000 or not _valid(baseline):
        return False
    if not isinstance(row, dict) or not _valid(row.get('scores')):
        return False
    if not isinstance(row.get('sha256'), str) or not re.fullmatch('[0-9a-f]{64}', row['sha256']):
        return False
    if row.get('stereo') is not True or type(row.get('latency')) is not int:
        return False
    if not 0 <= row['latency'] * 2000 <= 3 * rate:
        return False
    scores = row['scores']
    b, c = baseline['train'], scores['train']
    if not (c['score'] < b['score'] - .001 and
            all(c[k] <= b[k] + tol for k, tol in COMPONENTS.items()) and
            abs(c['gain_to_match_db']) <= abs(b['gain_to_match_db']) + .2):
        return False
    return all(scores[k]['score'] <= baseline[k]['score'] + .05 and
               scores[k]['crest_error_db'] <= baseline[k]['crest_error_db'] + .1
               for k in ('first', 'second'))


def select_training_candidate(baseline, rows, rate=44100):
    """Choose by worst relative half-window error, then complete train error.

    The returned receipt is only a frozen research proposal. Exact bytes,
    stereo, peak, unseen recordings, sustained host timing and owner listening
    still require separate checks. Never score or fit development/late here.
    """
    valid = [r for r in rows if eligible(baseline, r, rate)]
    return min(valid, key=lambda r: (
        max(r['scores'][k]['score'] / max(baseline[k]['score'], 1e-8)
            for k in ('first', 'second')),
        r['scores']['train']['score'], r['sha256']), default=None)
