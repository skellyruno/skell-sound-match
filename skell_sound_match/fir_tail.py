"""Bounded causal FIR resource optimization, not a new audio renderer."""
from __future__ import annotations
import math
from numbers import Real


def trim_fir_tail(taps: list[float], l1_budget: float = 1e-5, *, guard_taps: int = 16) -> tuple[list[float], float]:
    """Drop only trailing taps, preserving every retained lag and one tap.

    For bounded input |x| <= A, the isolated FIR output difference is at
    most A * removed_l1, at the coefficient sample rate. Cascades and
    resampled kernels require actual processor/peak/timing verification.
    Retain a 16-tap original collar for the native windowed-sinc regrid.
    No change to phase alignment, lead, or preset identity is implied.
    """
    if isinstance(l1_budget, bool) or not isinstance(l1_budget, Real) or not math.isfinite(l1_budget) or not 0 <= l1_budget <= 1e-3:
        raise ValueError('Invalid bounded tail budget')
    if type(guard_taps) is not int or not 0 <= guard_taps <= 128:
        raise ValueError('Invalid regrid collar')
    if not isinstance(taps, list) or len(taps) > 16512:
        raise ValueError('Invalid FIR geometry')
    if any(isinstance(x, bool) or not isinstance(x, Real) or not math.isfinite(x) for x in taps):
        raise ValueError('FIR coefficients must be finite real values')
    end = len(taps)
    total = 0.0
    while end > 1:
        # Round upward rather than silently exceeding the budget.
        a = abs(float(taps[end - 1]))
        candidate = math.nextafter(total + a, math.inf) if a else total
        if candidate > l1_budget:
            break
        total = candidate
        end -= 1
    end = min(len(taps), end + guard_taps)
    # Recompute the upward bound for the actually removed samples.
    total = 0.0
    for v in taps[end:]:
        a = abs(float(v))
        if a:
            total = math.nextafter(total + a, math.inf)
    if total > l1_budget:
        return taps[:], 0.0
    return taps[:end], total
