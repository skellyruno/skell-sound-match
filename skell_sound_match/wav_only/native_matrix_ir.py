"""Native four-path stereo response replay. No FL/plugin host is loaded."""
from ctypes import CDLL, c_int
from pathlib import Path
import numpy as np
from .owned_audio import planar_copy


class NativeMatrixIR:
    def __init__(self, library):
        self.library_path = Path(library).resolve(strict=True)
        self._library = CDLL(str(self.library_path))
        ptr = np.ctypeslib.ndpointer(dtype=np.float32, ndim=1, flags="C_CONTIGUOUS")
        self._render = self._library.skell_matrix_ir_take
        self._render.argtypes = [ptr, ptr, c_int, ptr, c_int, c_int]
        self._render.restype = c_int

    def render(self, source, kernels, block=256):
        x = np.asarray(source, dtype="f")
        h = np.asarray(kernels, dtype="f")
        if (x.ndim != 2 or x.shape[1] != 2 or not 1 <= len(x) <= 3000000
                or not np.isfinite(x).all() or np.max(abs(x)) > 32):
            raise ValueError("Invalid stereo source")
        if (h.ndim != 3 or h.shape[:2] != (2, 2) or not 1 <= h.shape[2] <= 1048576
                or not np.isfinite(h).all()):
            raise ValueError("Expected finite kernels shaped [output, input, taps]")
        if type(block) is not int or not 1 <= block <= 8192:
            raise ValueError("Invalid native block size")
        planar = planar_copy(x)
        flat = np.ascontiguousarray(h).reshape(-1)
        if not self._render(*planar, len(x), flat, h.shape[2], block):
            raise ValueError("Native stereo matrix render failed")
        if not np.isfinite(planar).all():
            raise ValueError("Nonfinite native output")
        return planar.T.copy()

