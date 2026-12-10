"""Research-only native model lead reduction; no audio renderer or promotion.

SkellCore MatchedHistoricalModel.h stores float32 taps in
[tap][basis][output] order. Dropping pre-lead taps changes the transfer;
validate the exact resulting native package before any use.
"""
from __future__ import annotations

import base64
import copy
import numpy as np


def shorten_native_lead(model: dict, lead: int, *, basis_count: int) -> dict:
    """Remove only unavailable early tap rows, retaining every remaining lag.

    The caller supplies the basis count (serial stereo IR uses two).
    The returned dict is independent of the input. No score, peak, or latency
    qualification is implied by this transformation.
    """
    old, n = model['lead'], model['taps']
    if (type(old) is not int or type(n) is not int or type(lead) is not int
            or type(basis_count) is not int or basis_count not in (2, 3, 6)
            or not 0 <= lead <= old <= 128 or not old < n <= 16512):
        raise ValueError('Invalid native model geometry')
    encoded = model['coefficients_f32le']
    if not isinstance(encoded, str) or len(encoded) != 4 * ((n * basis_count * 8 + 2) // 3):
        raise ValueError('Invalid native model coefficient size')
    raw = base64.b64decode(encoded, validate=True)
    if len(raw) != n * basis_count * 8:
        raise ValueError('Invalid native model coefficient size')
    taps = np.frombuffer(raw, dtype='<f4').reshape(n, basis_count, 2)
    if not np.isfinite(taps).all():
        raise ValueError('Nonfinite native model coefficient')
    result = copy.deepcopy(model)
    retained = taps[old - lead:]
    result.update(lead=lead, taps=len(retained),
                  coefficients_f32le=base64.b64encode(retained.tobytes()).decode('ascii'))
    return result
