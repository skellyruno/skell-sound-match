"""Offline joint bell and high-pass fitting from active cross-performance tone.

Return frozen causal IIR controls. Native bell replay uses the identical RBJ
response. The high-pass is a fourth-order Butterworth filter designed at rate.
"""
import numpy as np
from scipy import optimize, signal
from . import cross_take_features98 as features
from .qualification94 import validate_audio


def bell_response(frequencies, gains, q, analysis_frequencies, rate):
    z = np.exp(-2j*np.pi*np.asarray(analysis_frequencies)/rate)
    result = np.ones(len(z), dtype=np.complex128)
    for frequency, gain in zip(frequencies, gains, strict=True):
        a = 10**(gain/40)
        alpha = np.sin(2*np.pi*frequency/rate)/(2*q)
        cosine = np.cos(2*np.pi*frequency/rate)
        result *= ((1+alpha*a-2*cosine*z+(1-alpha*a)*z*z)
                   /(1+alpha/a-2*cosine*z+(1-alpha/a)*z*z))
    return result


def fit_joint_tone(source, reference, *, sample_rate=44100, highpass_max=220., max_nfev=75):
    """Fit first-stage controls on caller-provided training excerpts at 44.1 kHz.

    Eight bell gains and one shared Q interact, so solve their cascade jointly.
    Penalize large and alternating gains to retain broad vocal character.
    No native engine parity is asserted for the descriptor prediction itself.
    """
    if type(sample_rate) is not int or sample_rate != 44100:
        raise ValueError('Calibration requires 44.1 kHz audio')
    x, target = map(validate_audio, (source, reference))
    if min(len(x), len(target)) < 44100 or not 75 <= highpass_max <= 250:
        raise ValueError('At least one second and a high-pass maximum of 75–250 Hz required')
    if type(max_nfev) is not int or not 1 <= max_nfev <= 250:
        raise ValueError('Invalid optimizer budget')
    z = features.spec(x).astype(np.complex128)
    desired = features.descriptors(features.power(features.spec(target)))
    frequencies = features.CENTERS.astype(float)
    calls = 0
    def residual(parameters):
        nonlocal calls
        gains, q, highpass_hz = parameters[:8], parameters[8], parameters[9]
        sos = signal.butter(4, highpass_hz, fs=44100, btype='highpass', output='sos')
        _, h = signal.sosfreqz(sos, worN=features.F, fs=44100)
        response = bell_response(frequencies, gains, q, features.F, 44100)*h
        actual = features.descriptors(features.power(z*response))
        calls += 1
        return np.r_[(actual['tone']-desired['tone']).ravel()/np.sqrt(3),
                     .11*gains, .045*np.diff(gains), .35*(q-.9)]
    initial = np.r_[np.zeros(8), .9, 75.]
    bounds = (np.r_[np.full(8,-14.), .55, 35.],
              np.r_[np.full(8,14.), 1.7, highpass_max])
    fit = optimize.least_squares(residual, initial, bounds=bounds,
                                 max_nfev=max_nfev, diff_step=.015,
                                 ftol=3e-4, xtol=3e-4)
    return dict(highpass_hz=float(fit.x[9]),
                bells=[[float(f),float(fit.x[8]),float(gain)]
                       for f,gain in zip(frequencies,fit.x[:8])],
                fit_calls=calls, training_objective=float(np.mean(residual(fit.x)**2)))
