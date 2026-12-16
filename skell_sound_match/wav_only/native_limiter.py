"""Optional frozen native limiter-only replay with explicit lookahead removal.

Pinned external Gridline DSP, no FL host or original plugin binary. The safe
static subset disables its compressor/gate; this is not an FL-state decoder.
"""
from ctypes import CDLL,c_int,c_double
from pathlib import Path
import numpy as np
from .owned_audio import planar_copy


class NativeLimiter:
    def __init__(self,library):
        self.path=Path(library).resolve(strict=True);self.library=CDLL(str(self.path))
        ptr=np.ctypeslib.ndpointer(dtype=np.float32,ndim=1,flags='C_CONTIGUOUS')
        dp=np.ctypeslib.ndpointer(dtype=np.float64,ndim=1,flags='C_CONTIGUOUS')
        self._latency=self.library.skell_limiter_latency;self._latency.argtypes=[c_int,c_double];self._latency.restype=c_int
        self._render=self.library.skell_limiter_take;self._render.argtypes=[ptr,ptr,c_int,c_int,c_int,dp];self._render.restype=c_int

    def latency_samples(self,attack_ms,rate=44100):
        if type(rate)is not int or not 32000<=rate<=192000 or not np.isfinite(attack_ms):raise ValueError('Invalid limiter clock')
        latency=self._latency(rate,float(attack_ms))
        if latency<0:raise ValueError('Invalid limiter lookahead')
        return latency

    def render(self,source,controls=(0.,0.,2.,85.5,10.,0.,2.,2.),*,rate=44100,block=256):
        if np.iscomplexobj(source) or np.iscomplexobj(controls):
            raise ValueError('Native limiter requires real audio and controls')
        x=np.asarray(source,dtype='f');p=np.asarray(controls,dtype='d')
        if (x.ndim!=2 or x.shape[1]!=2 or not len(x)or len(x)>3000000 or not np.isfinite(x).all()or np.max(abs(x))>32
                or p.shape!=(8,)or not np.isfinite(p).all()or type(rate)is not int or not 32000<=rate<=192000
                or type(block)is not int or not 1<=block<=8192):raise ValueError('Invalid native limiter source or controls')
        latency=self.latency_samples(float(p[2]),rate)
        if latency<0 or len(x)+latency>3000000:raise ValueError('Invalid limiter lookahead')
        padded=np.pad(x,((0,latency),(0,0)));planes=planar_copy(padded)
        if not self._render(*planes,len(padded),rate,block,np.ascontiguousarray(p)):raise ValueError('Native limiter rejected controls')
        y=planes[:,latency:latency+len(x)].T.copy()
        if not np.isfinite(y).all():raise ValueError('Nonfinite native limiter output')
        return y
