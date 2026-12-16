import numpy as np
import pytest
from scipy import signal

from skell_sound_match.wav_only import cross_take_features98 as features
from skell_sound_match.wav_only.direct_tone_fit import bell_response, fit_joint_tone
from skell_sound_match.wav_only.dry_style98 import fit_direct


def causal_bells(source, frequencies, gains, q):
    out = source.copy()
    for frequency, gain in zip(frequencies, gains, strict=True):
        a = 10**(gain/40)
        w = 2*np.pi*frequency/44100
        alpha = np.sin(w)/(2*q)
        numerator = [1+alpha*a, -2*np.cos(w), 1-alpha*a]
        denominator = [1+alpha/a, -2*np.cos(w), 1-alpha/a]
        out = signal.lfilter(numerator, denominator, out, axis=0)
    return out


def test_joint_fit_recovers_a_cascaded_filter_better_than_band_gains():
    rng = np.random.default_rng(124)
    rate = 44100
    source = rng.normal(0, .10, (rate*2, 2)).astype('f')
    frequencies = features.CENTERS
    gains = np.array([-2., 3., -3., 5., -2., 3., -2., 1.])
    highpass = signal.butter(4, 125, fs=rate, btype='highpass', output='sos')
    target = causal_bells(signal.sosfilt(highpass, source, axis=0), frequencies, gains, 1.1)
    fitted = fit_joint_tone(source, target, max_nfev=50)
    f = np.geomspace(90, 16000, 256)
    _, actual_hp = signal.sosfreqz(highpass, worN=f, fs=rate)
    actual = actual_hp*bell_response(frequencies, gains, 1.1, f, rate)
    fitted_hp = signal.butter(4, fitted['highpass_hz'], fs=rate, btype='highpass', output='sos')
    _, h = signal.sosfreqz(fitted_hp, worN=f, fs=rate)
    bells = fitted['bells']
    recovered = h*bell_response([b[0] for b in bells], [b[2] for b in bells], bells[0][1], f, rate)
    naive = fit_direct(features.power(features.spec(source)), features.power(features.spec(target)))
    previous = bell_response(frequencies, np.clip(naive['eq']*.70,-7,7), .95, f, rate)
    error = lambda response: np.mean(abs(20*np.log10(abs(response/actual))))
    assert error(recovered) < .75
    assert error(recovered) < error(previous)*.40


@pytest.mark.parametrize('rate', [48000, 22050, True])
def test_rejects_unsupported_calibration_rate(rate):
    x = np.ones((44100, 2), dtype='f')
    with pytest.raises(ValueError, match='44.1'):
        fit_joint_tone(x, x, sample_rate=rate)


def test_rejects_silence_and_invalid_optimizer_controls():
    x = np.zeros((44100, 2), dtype='f')
    with pytest.raises(ValueError, match='active'):
        fit_joint_tone(x, x)
    with pytest.raises(ValueError, match='budget'):
        fit_joint_tone(x, x, max_nfev=True)
