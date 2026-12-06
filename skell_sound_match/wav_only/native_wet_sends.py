"""Offline bindings for recovered standalone delay, ducker and room engines.

Requires explicitly supplied research bridges. No substitute DSP or DAW is
loaded. These are offline whole-take calls, not audio callback wrappers.
"""
import ctypes as C
from pathlib import Path
import numpy as np


class NativeWetSends:
    def __init__(self, delay_library, room_library):
        self.delay_library = C.CDLL(str(Path(delay_library).resolve(strict=True)))
        self.room_library = C.CDLL(str(Path(room_library).resolve(strict=True)))
        f = np.ctypeslib.ndpointer(dtype=np.float32, flags='C_CONTIGUOUS')
        i = np.ctypeslib.ndpointer(dtype=np.int32, ndim=1, flags='C_CONTIGUOUS')
        self._delay = self.delay_library.render_send_delay
        self._delay.argtypes = [f, f, C.c_size_t, C.c_double, f, C.c_int, C.c_size_t]
        self._delay.restype = C.c_int
        self._duck = self.delay_library.render_duck
        self._duck.argtypes = [f, f, C.c_size_t, C.c_double]+[C.c_float]*4
        self._duck.restype = C.c_int
        self._room = self.room_library.render_space
        self._room.argtypes = [f, f, C.c_int, C.c_int, C.c_int, i,
                               C.c_float, C.c_void_p, C.c_float, C.c_double]
        self._room.restype = C.c_int

    @staticmethod
    def _input(source, rate, block):
        x = np.asarray(source)
        if (np.iscomplexobj(x) or x.ndim != 2 or x.shape[1] != 2 or not len(x)
                or not np.isfinite(x).all() or type(rate) is not int
                or not 32000 <= rate <= 192000 or type(block) is not int
                or not 1 <= block <= 8192):
            raise ValueError('Invalid native wet input or geometry')
        if np.max(np.abs(x)) > 8:
            raise ValueError('Input exceeds the recovered engine range')
        return np.array(x, dtype='f', order='C', copy=True)

    def delay(self, source, controls, *, route=0, rate=44100, block=512):
        x = self._input(source, rate, block)
        p = np.asarray(controls)
        if (np.iscomplexobj(p) or p.shape != (16,) or not np.isfinite(p).all()
                or np.any(p < 0) or np.any(p > 1) or type(route) is not int
                or route not in (0, 1, 2)):
            raise ValueError('Expected sixteen normalized delay controls and route 0–2')
        y = np.empty_like(x)
        if self._delay(x, y, len(x), rate, np.ascontiguousarray(p, dtype='f'), route, block):
            raise RuntimeError('Native delay failed')
        if not np.isfinite(y).all():
            raise RuntimeError('Nonfinite native delay output')
        return y

    def duck(self, source, *, depth=.5, threshold_db=-30., release_ms=180.,
             attack_ms=8., rate=44100):
        x = self._input(source, rate, 512)
        v = np.array([depth, threshold_db, release_ms, attack_ms])
        if (not np.isfinite(v).all() or not 0 <= depth <= 1
                or not -80 <= threshold_db <= 0 or not 5 <= release_ms <= 2000
                or not .1 <= attack_ms <= 100):
            raise ValueError('Invalid native ducking controls')
        y = np.empty(len(x), dtype='f')
        if self._duck(x, y, len(x), rate, *v):
            raise RuntimeError('Native ducker failed')
        if not np.isfinite(y).all() or np.any(y < 0) or np.any(y > 1):
            raise RuntimeError('Invalid native ducking gain')
        return y

    def room(self, source, controls, *, rate=44100, block=512):
        x = self._input(source, rate, block)
        v = np.asarray(controls)
        # Named order: lowCut, highCut, predelay, room, diffusion, decay,
        # damp, bass, cross, sep, dry, earlyReflections, wet, modSpeed, modDepth.
        low = np.array([0, 0, 0, 1, 0, 1, 0, 0, 0, -64, 0, 0, 0, 0, 0])
        high = np.array([20000, 221, 1536, 100, 100, 200, 221, 200, 20000,
                         64, 160, 160, 160, 2048, 2048])
        if (np.iscomplexobj(v) or v.shape != (15,) or not np.isfinite(v).all()
                or np.any(v != np.floor(v)) or np.any(v < low) or np.any(v > high)
                or v[10] != 0):
            raise ValueError('Expected fifteen integer room controls with dry=0')
        planar = np.array(x.T, dtype='f', order='C', copy=True)
        if not self._room(*planar, len(x), rate, block,
                          np.ascontiguousarray(v, dtype='i'), 1., None, 0., 120.):
            raise RuntimeError('Native room failed')
        if not np.isfinite(planar).all():
            raise RuntimeError('Nonfinite native room output')
        return planar.T.copy()
