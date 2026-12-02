"""Opt-in offline native Flangus rendering; no approximation or silent fallback."""
from ctypes import CDLL, c_int
from numbers import Integral
from pathlib import Path

import numpy as np

RAW_MIN = (1, 0, 0, 0, 0, -128, -128, -128)
RAW_MAX = (9, 1024, 1024, 128, 128, 128, 128, 128)


def raw_state(values):
    values = tuple(values)
    if len(values) != 8 or any(
        isinstance(v, (bool, np.bool_)) or not isinstance(v, Integral)
        or not lo <= v <= hi
        for v, lo, hi in zip(values, RAW_MIN, RAW_MAX)
    ):
        raise ValueError("expected eight in-range native Flangus integers")
    return np.ascontiguousarray(values, dtype=np.int32)


class NativeFlangusRenderer:
    """Explicit external library; engine sources and private settings stay out of Git."""

    def __init__(self, library):
        self.library = CDLL(str(Path(library).resolve(strict=True)))
        abi = self.library.skell_match_flangus_abi
        abi.argtypes, abi.restype = [], c_int
        if abi() != 1:
            raise RuntimeError("unsupported native Flangus ABI")
        self._render = self.library.skell_match_flangus_render
        fp = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
        ip = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
        self._render.argtypes = [fp, fp, c_int, c_int, ip, c_int]
        self._render.restype = c_int

    def render(self, audio, state, rate=44100, block=512):
        if (isinstance(rate, (bool, np.bool_)) or not isinstance(rate, Integral)
                or not 32000 <= rate <= 192000):
            raise ValueError("unsupported native sample rate")
        if (isinstance(block, (bool, np.bool_)) or not isinstance(block, Integral)
                or not 1 <= block <= 512):
            raise ValueError("unsupported native block size")
        x = np.asarray(audio)
        if (x.ndim != 2 or x.shape[1] != 2 or not 0 < len(x) <= 2**31 - 1
                or not np.issubdtype(x.dtype, np.number) or np.iscomplexobj(x)):
            raise ValueError("expected nonempty real stereo PCM")
        with np.errstate(over="ignore", invalid="ignore"):
            x = np.ascontiguousarray(x, dtype=np.float32)
        if not np.isfinite(x).all():
            raise ValueError("nonfinite native PCM")
        s = raw_state(state)
        y = np.empty_like(x)
        if self._render(x, y, len(x), int(rate), s, int(block)) != 1 or not np.isfinite(y).all():
            raise RuntimeError("native Flangus render failed")
        return y

    def render_at_clock(self,audio,state,preroll_frames,rate=44100,block=512):
        """Offline zero-input clock priming; this is not an output time shift.

        The same native engine advances its oscillator and delay state before
        the recording starts. The frozen count must come from training evidence.
        No target audio or fractional waveform warping enters replay.
        """
        if (isinstance(preroll_frames,(bool,np.bool_)) or not isinstance(preroll_frames,Integral)
                or not isinstance(rate,Integral) or not 32000<=rate<=192000
                or not 0<=preroll_frames<=8*rate):raise ValueError('Invalid native clock preroll')
        x=np.asarray(audio)
        if x.ndim!=2 or x.shape[1]!=2 or not len(x):raise ValueError('Expected nonempty stereo PCM')
        padded=np.concatenate((np.zeros((int(preroll_frames),2),dtype=x.dtype),x))
        return self.render(padded,state,rate,block)[int(preroll_frames):].copy()
