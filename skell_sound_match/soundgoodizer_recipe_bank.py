"""Research-only Maximus v4 bank serialization from documented SG recipes.

The caller supplies authorized raw controls and the four compression curves.
This is NOT recovery of the original a.dat-d.dat bytes: unknown options are
zero and the unused odd envelope maps are explicitly neutral. The existing
native processor is the DSP and import authority. No parameter fitting.
"""
from __future__ import annotations

import math
from numbers import Real
import struct

GLOBAL_RANGES = ((0,65536),(0,1),(0,65536),(0,1),(0,10000),(0,1000),(-1,65536))
BAND_RANGES = ((0,3),(0,2000),(0,2000),(-1000,1000),(-1000,1000),(0,2000),
               (0,10000),(0,10000),(1,8),(0,10000),(1,8),(0,10000),(0,1))
RANGES = GLOBAL_RANGES + BAND_RANGES * 4
V4_FIXED = 4 + 0x1f1


def _number(v):
    return isinstance(v, Real) and not isinstance(v, bool) and math.isfinite(v)


def reconstruct_recipe_bank(raw, curves):
    """Encode 59 integer controls and four delta-x/y/tension curve maps.

    Only the documented neutral-option v4 hypothesis and type-zero curves
    are emitted. No vendor factory bytes, dynamic code, or private values are
    bundled here. Validate with the actual native engine before comparison.
    """
    if (not isinstance(raw, (tuple, list)) or len(raw) != len(RANGES) or
            any(type(v) is not int or not lo <= v <= hi
                for v, (lo,hi) in zip(raw,RANGES))):
        raise ValueError('Expected 59 bounded integer controls')
    if not isinstance(curves, (tuple,list)) or len(curves) != 4:
        raise ValueError('Expected four compression curves')
    data = bytearray(V4_FIXED)
    struct.pack_into('<60i', data, 0, 4, *raw)
    for curve in curves:
        if not isinstance(curve,(tuple,list)) or not 2 <= len(curve) <= 64:
            raise ValueError('Unsupported curve size')
        if any(not isinstance(p,(tuple,list)) or len(p) != 3 or
               not all(_number(v) for v in p) for p in curve):
            raise ValueError('Invalid curve points')
        if (curve[0][0] != 0 or any(p[0] <= 0 for p in curve[1:]) or
                abs(math.fsum(p[0] for p in curve)-1) > 1e-6 or
                any(not 0 <= y <= 1 or abs(t) > 1 for _,y,t in curve)):
            raise ValueError('Unsupported curve domain')
        for points in (curve, ((0.,0.,0.),(1.,1.,0.))):
            data += struct.pack('<3i',0,0,len(points))
            for dx,y,t in points:
                data += struct.pack('<ddfB3x',dx,y,t,0)
            data += bytes(20)
    return bytes(data)
