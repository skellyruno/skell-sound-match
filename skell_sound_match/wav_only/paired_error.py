"""Fixed paired score with gain-matched waveform evidence.

Callers must verify the recording, effect stage, sample rate and alignment.
The established spectral/envelope composite is unchanged. Waveform residual
uses the same RMS adjustment so extra headroom cannot masquerade as progress.
"""
import numpy as np
from .qualification94 import validate_audio
from .vocal_knob_search import _features, _score, Window


def measure(candidate, reference, sample_rate=44100):
    x, target = map(validate_audio, (candidate, reference))
    if x.shape != target.shape or type(sample_rate) is not int or not 32000 <= sample_rate <= 192000:
        raise ValueError("Expected a verified aligned pair at the declared rate")
    if np.mean(target.astype("d")**2) < 1e-14 or np.mean(x.astype("d")**2) < 1e-14:
        raise ValueError("Insufficient paired signal")
    window = Window(0, len(x)/sample_rate)
    result = _score(_features(target, sample_rate, window), _features(x, sample_rate, window))
    adjusted = x.astype("d")*10**(result["gain_to_match_db"]/20)
    target = target.astype("d")
    result["gain_matched_relative_rms"] = float(np.linalg.norm(adjusted-target)/np.linalg.norm(target))
    result["waveform_cosine"] = float(np.sum(adjusted*target)/(np.linalg.norm(adjusted)*np.linalg.norm(target)))
    return result
