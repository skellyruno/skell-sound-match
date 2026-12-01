"""Frozen stereo FIR and linked dynamics replay using standalone native DSP.

Offline take renderer. A nonzero lead is declared lookahead, not a recovered
original effect delay. A streaming host must report that latency to its host.
No target audio, FL process or original effect binary is used at replay.
"""
from ctypes import CDLL, c_int, c_double
from pathlib import Path
import numpy as np
from .native_matrix_ir import NativeMatrixIR
from .owned_audio import planar_copy


class NativePairedTransfer:
    def __init__(self, matrix_library, dynamics_library):
        self.matrix = NativeMatrixIR(matrix_library)
        self._library = CDLL(str(Path(dynamics_library).resolve(strict=True)))
        self._compress = self._library.skell_compress_take_v2
        ptr = np.ctypeslib.ndpointer(dtype=np.float32, ndim=1, flags='C_CONTIGUOUS')
        self._compress.argtypes = [ptr, ptr, c_int, c_int, c_int] + [c_double]*8
        self._compress.restype = c_int

    def render(self, source, impulse, *, lead=0, compressor=None, gain=1., block=256):
        x = np.asarray(source, dtype='f')
        h = np.asarray(impulse, dtype='f')
        if (x.ndim != 2 or x.shape[1] != 2 or not 1 <= len(x) <= 2991808
                or not np.isfinite(x).all() or np.max(abs(x)) > 32
                or h.ndim != 3 or h.shape[1:] != (2, 2)
                or not 1 <= len(h) <= 1048576 or not np.isfinite(h).all()
                or type(lead) is not int or not 0 <= lead < min(len(h), 8193)
                or not np.isfinite(gain) or not 0 < gain <= 8):
            raise ValueError('Invalid paired transfer or lookahead')
        padded = np.pad(x, ((0, lead), (0, 0)))
        kernels = np.ascontiguousarray(h.transpose(2, 1, 0))
        y = self.matrix.render(padded, kernels, block)[lead:lead+len(x)]
        if compressor is not None:
            p = np.asarray(compressor, dtype=float)
            if p.shape != (8,) or not np.isfinite(p).all():
                raise ValueError('Expected eight frozen compressor controls')
            channels = planar_copy(y)
            if not self._compress(*channels, len(y), 44100, block, *p):
                raise ValueError('Invalid native compressor settings')
            y = channels.T.copy()
        y *= gain
        if not np.isfinite(y).all():
            raise ValueError('Nonfinite paired transfer output')
        return y
