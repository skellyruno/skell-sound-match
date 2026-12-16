"""One-pass style transfer for 44.1 kHz vocal takes.

Solve a smooth spectral correction in the training power domain. No optimizer
renders or target samples are required when processing a new performance.
"""
from dataclasses import dataclass

import numpy as np
import pyloudnorm as ln
from scipy import signal
from scipy.ndimage import gaussian_filter1d

from .response_match import _check, _speech_distribution

RATE = 44100
EDGES = np.geomspace(70, 16000, 13)
CENTERS = np.sqrt(EDGES[:-1]*EDGES[1:])
FREQ = np.fft.rfftfreq(2048, 1/RATE)
GROUP = np.searchsorted(EDGES, FREQ, side="right")-1
IN_BAND = (GROUP >= 0) & (GROUP < 12)
WEIGHTS = np.stack([np.interp(np.log(np.maximum(FREQ, 1)), np.log(CENTERS), row)
                    for row in np.eye(12)], axis=1)


def _energy(y):
    return signal.welch(y.mean(axis=1), RATE, nperseg=2048)[1].astype(float)


def _bands(power):
    summed = np.bincount(GROUP[IN_BAND], power[IN_BAND], minlength=12)
    return 10*np.log10(np.maximum(summed/max(summed.sum(), 1e-20), 1e-8))


def _width(x):
    return 10*np.log10(max(np.mean((x[:, 0]-x[:, 1])**2), 1e-14) /
                       max(np.mean((x[:, 0]+x[:, 1])**2), 1e-14))


def _crest(x):
    return 20*np.log10(np.max(abs(x))/np.sqrt(np.mean(x*x)))


@dataclass(frozen=True)
class FastStyle:
    bands: np.ndarray
    levels: np.ndarray
    crest: float
    width: float
    loudness: float

    @classmethod
    def learn(cls, reference):
        x = _check(reference)
        lu = ln.Meter(RATE).integrated_loudness(x)
        if not np.isfinite(lu):
            raise ValueError("Invalid reference loudness")
        return cls(_bands(_energy(x)), _speech_distribution(x)[1],
                   float(_crest(x)), float(_width(x)), float(lu))

    def apply(self, source):
        x = _check(source)
        level, quantiles = _speech_distribution(x)
        cutoff = max(-80., np.percentile(level, 90)-45)
        pivot = np.median(level[level>cutoff])
        # Smooth phrase gain, leaving digital silence and room tone alone.
        db = np.interp(level-pivot, quantiles, np.clip(self.levels-quantiles, -9, 9))
        db = gaussian_filter1d(db, .65)*np.clip((level-cutoff+8)/8, 0, 1)
        gain = np.interp(np.arange(len(x)), np.arange(len(db))*882+441, db)
        x = x * np.exp2(gain/6.020599913).astype('f')[:, None]
        power = _energy(x)
        correction = np.zeros(12)
        for _ in range(5):
            predicted = power*10**((WEIGHTS@correction)/10)
            error = self.bands-_bands(predicted)
            correction += .90*(error-np.median(error))
            correction = np.clip(correction, -18, 15)
            correction[[0,-1]] = np.clip(correction[[0,-1]], -13, 9)
        curve = WEIGHTS@correction
        curve *= np.minimum(1., FREQ/65)*np.clip((RATE/2-FREQ)/5000, 0., 1.)
        taps = np.roll(np.fft.irfft(10**(curve/20)), 1024)*np.hanning(2048)
        y = signal.oaconvolve(x, taps.astype('f')[:, None], axes=0)[1024:1024+len(x)]
        mid = y.mean(1)
        side = (y[:, 0]-y[:, 1])*.5
        width = _width(y)
        if self.width > -45 and width < self.width-9:
            for delay, amount in ((409,.68), (727,-.5), (1261,.36), (1879,-.3)):
                side[delay:] += float(amount*10**(self.width/20))*mid[:-delay]
            width = 10*np.log10(max(np.mean(side*side), 1e-14)/max(np.mean(mid*mid), 1e-14))
        # Near-mono targets only permit reducing excess side, never noise injection.
        side *= float(10**(np.clip(self.width-width, -48, 0 if self.width < -65 else 10)/20))
        y = np.column_stack((mid+side, mid-side))
        # Solve the peak/RMS relationship on a linked stereo transient curve.
        magnitude = np.maximum(np.max(abs(y), axis=1)/max(np.sqrt(np.mean(y*y)), 1e-9), 1.)
        shape = np.clip((self.crest-_crest(y))/max(_crest(y)-2, 6), -.55, .33)
        y *= magnitude[:, None]**float(shape)
        lu = ln.Meter(RATE).integrated_loudness(y)
        if not np.isfinite(lu):
            raise ValueError("Insufficient voiced input")
        peak = np.max(abs(signal.resample_poly(y, 4, 1, axis=0)))
        trim = min(self.loudness-lu, -1.35-20*np.log10(peak), 15.)
        return y*float(10**(trim/20))
