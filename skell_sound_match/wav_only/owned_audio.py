"""Explicit buffer ownership at an in-place native DSP boundary."""
import numpy as np


def planar_copy(source):
    """Return independently owned float32 [channel, frame] stereo PCM."""
    x = np.asarray(source, dtype="f")
    if x.ndim != 2 or x.shape[1] != 2 or not len(x) or not np.isfinite(x).all():
        raise ValueError("Expected finite stereo PCM")
    return np.array(x.T, dtype="f", order="C", copy=True)

