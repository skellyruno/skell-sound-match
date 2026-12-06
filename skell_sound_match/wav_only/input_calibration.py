"""Input-only gain calibration for independently recorded dry vocals.

Fit on a declared calibration prefix, then freeze before validation and stress
renders. The optional detector high-pass affects the level measurement only.
"""
import numpy as np
from scipy import signal
from .qualification94 import validate_audio


def fit_gain(source, sample_rate=44100, *, target_db=-24.):
    x = validate_audio(source)
    if (type(sample_rate) is not int or not 32000 <= sample_rate <= 192000
            or not np.isfinite(target_db) or not -36 <= target_db <= -12):
        raise ValueError("Invalid input calibration controls")
    frame = round(sample_rate*.02)
    count = len(x)//frame
    if count < 50:
        raise ValueError("At least one second of calibration input required")
    sos = signal.butter(2,60.,fs=sample_rate,btype="highpass",output="sos")
    detector = signal.sosfilt(sos,x,axis=0)[:count*frame]
    rms = np.sqrt(np.mean(detector.reshape(count,frame,2)**2,axis=(1,2)))
    maximum = float(np.max(rms))
    if maximum < 1e-6:
        raise ValueError("Insufficient vocal signal for calibration")
    active = rms > max(maximum*10**(-32/20),1e-7)
    if np.count_nonzero(active) < 25:
        raise ValueError("Insufficient active calibration frames")
    level = float(np.median(20*np.log10(rms[active])))
    gain = float(np.clip(target_db-level,-18.,18.))
    return dict(gain_db=gain,measured_active_db=level,target_db=float(target_db),
                active_frames=int(np.count_nonzero(active)),calibration_frames=count*frame,
                sample_rate=sample_rate)


def apply_gain(source, recipe):
    x = validate_audio(source)
    gain = recipe["gain_db"]
    if not np.isfinite(gain) or not -18 <= gain <= 18:
        raise ValueError("Invalid frozen input gain")
    return np.asarray(x*10**(gain/20),dtype="f")
