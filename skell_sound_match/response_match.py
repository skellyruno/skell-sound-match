"""Learn a compact residual response from training audio after a native preset.

44.1 kHz stereo offline processing. No timeline or target audio in the model.
Paired mode requires aligned takes. Style mode uses distributions only.
"""
from dataclasses import dataclass

import numpy as np
from scipy import signal


def _check(a):
    a = np.asarray(a, dtype=np.float32)
    if a.ndim != 2 or a.shape[1] != 2 or len(a) < 4410 or not np.isfinite(a).all():
        raise ValueError("Expected finite stereo audio at 44100 Hz")
    if np.max(np.abs(a)) < 1e-6:
        raise ValueError("No active audio")
    return a


def _ms(x):
    return np.column_stack(((x[:, 0]+x[:, 1])*.5, (x[:, 0]-x[:, 1])*.5))


def _db(power):
    return 10*np.log10(np.maximum(power, 1e-15))


def _stats(x):
    block = x[:len(x)//441*441].reshape(-1, 441, 2)
    level = _db(np.mean(block**2, axis=(1, 2)))
    peak = _db(np.max(block**2, axis=(1, 2)))
    active = level > max(-85, np.percentile(level, 95)-48)
    if active.sum() < 8:
        raise ValueError("Insufficient active frames")
    # Short/long detector difference distinguishes attacks from decays.
    def smooth(a):
        return signal.lfilter([a], [1, a-1], level, zi=[(1-a)*level[0]])[0]
    return level, peak-level, smooth(.65)-smooth(.09), active


def _basis(stats, pivot):
    level, crest, motion, _ = stats
    z = np.clip((level-pivot)/12, -3, 2)
    return np.column_stack((np.ones(len(z)), z, np.maximum(z, 0),
                            (crest-9)/6, np.clip(motion/10, -2, 2)))


def _power(x):
    return signal.welch(_ms(x), 44100, nperseg=2048, axis=0)[1].astype(float)


def _consensus(rows):
    a = np.stack(rows)
    return np.where(a.min(0)>0, a.min(0), np.where(a.max(0)<0, a.max(0), 0.))


@dataclass(frozen=True)
class Response:
    pivot: float
    dynamics: np.ndarray
    taps: np.ndarray

    def apply(self, audio, *, dynamics=1., spectrum=1.):
        x = _check(audio)
        if not (0 <= dynamics <= 1 and 0 <= spectrum <= 1):
            raise ValueError("Invalid strength")
        if dynamics:
            frames = _basis(_stats(x), self.pivot) @ self.dynamics
            gain = np.interp(np.arange(len(x)), np.arange(len(frames))*441+220,
                             np.clip(frames, -6, 6))
            x = x * np.power(10., gain*dynamics/20).astype('f')[:, None]
        if not spectrum:
            return x.copy()
        ms = _ms(x)
        y = signal.oaconvolve(ms, self.taps, axes=0)[128:128+len(ms)]
        y = ms + spectrum*(y-ms)
        return np.column_stack((y[:, 0]+y[:, 1], y[:, 0]-y[:, 1])).astype('f')


def fit_response(inputs, target, *, paired):
    """Fit only on training portions. Styles require two distinct source takes."""
    xs = [_check(x) for x in inputs]
    t = _check(target)
    if paired and (len(xs) != 1 or len(xs[0]) != len(t)):
        raise ValueError("Supply one aligned pair")
    if not paired and (len(xs)<2 or all(np.array_equal(xs[0], x) for x in xs[1:])):
        raise ValueError("Style fit needs multiple recordings")
    stats = [_stats(x) for x in xs]
    ref, _, _, mask = _stats(t)
    pivot = float(np.median([np.median(s[0][s[-1]]) for s in stats]))
    weights = []
    for s in stats:
        active = s[-1] & mask if paired else s[-1]
        if active.sum() < 8:
            raise ValueError("Insufficient paired activity")
        if paired:
            a = _basis(s, pivot)[active]
            b = ref[active]-s[0][active]
        else:
            q = np.arange(10, 96, 5)
            levels = np.percentile(s[0][active], q)
            z = np.clip((levels-pivot)/12, -3, 2)
            a = np.column_stack((np.ones(len(q)), z, np.maximum(z, 0), np.zeros((len(q), 2))))
            b = np.percentile(ref[mask], q)-levels
        w = np.ones(len(a))
        for _ in range(4):
            coef = np.linalg.solve((a.T*w)@a + np.eye(5)*len(a)*.012, (a.T*w)@b)
            w = 1/np.maximum(1, np.abs(b-a@coef)/2)
        weights.append(coef)
    model = Response(pivot, _consensus(weights), np.empty(0))
    reference = _power(t)
    edges = np.unique(np.rint(np.geomspace(1, 1025, 56)).astype(int))
    corrections = []
    for x in xs:
        source = _power(model.apply(x, spectrum=0))
        bands = []
        for lo, hi in zip(edges, edges[1:]):
            ratio = _db(reference[lo:hi].sum(0))-_db(source[lo:hi].sum(0))
            bands.append(np.clip(ratio, -5, 5))
        curve = np.stack(bands)
        if min(source[:, 1].sum()/max(source[:, 0].sum(), 1e-15),
               reference[:, 1].sum()/max(reference[:, 0].sum(), 1e-15)) < 1e-7:
            curve[:, 1] = 0
        corrections.append(curve)
    curve = _consensus(corrections)
    centers = (edges[1:]+edges[:-1]-1)/2048
    taps = np.column_stack([signal.firwin2(257, np.r_[0, centers, 1],
                            10**(np.r_[c[0], c, c[-1]]/20)) for c in curve.T])
    return Response(pivot, model.dynamics, taps.astype('f'))


def _spectrum(audio):
    ms = _ms(audio)
    f, power = signal.welch(ms[:, 0], 44100, nperseg=2048)
    edges = np.geomspace(70, 16000, 13)
    energy = np.array([power[(f >= lo) & (f < hi)].sum()
                       for lo, hi in zip(edges, edges[1:])])
    bands = _db(np.maximum(energy/max(energy.sum(), 1e-15), 1e-8))
    width = np.diff(_db(np.mean(ms**2, axis=0)))[0]
    return bands, float(width)


def _profile(audio):
    import pyloudnorm as pyln
    bands, width = _spectrum(audio)
    level, _, _, active = _stats(audio)
    quantiles = np.percentile(level[active], [10, 25, 50, 75, 90])
    loudness = pyln.Meter(44100).integrated_loudness(audio)
    if not np.isfinite(loudness):
        raise ValueError("Invalid loudness")
    return bands, float(width), quantiles, float(loudness)


@dataclass(frozen=True)
class StyleProfile:
    """Offline adaptation to each new take using only aggregate reference statistics."""
    bands: np.ndarray
    width: float
    levels: np.ndarray
    loudness: float

    @classmethod
    def learn(cls, reference):
        return cls(*_profile(_check(reference)))

    def apply(self, audio, *, strong=False):
        x = _check(audio)
        if len(x) < 44100:
            raise ValueError("Use at least one second of vocal")
        bands, width, levels, _ = _profile(x)
        # Match the spread of voiced frames, taper to unity below the voice.
        level = _stats(x)[0]
        delta = (self.levels-self.levels[2])-(levels-levels[2])
        limit = 8 if strong else 4
        offsets = np.interp(level, levels, np.clip(delta, -limit, limit))
        offsets *= np.clip((level-levels[0]+12)/12, 0, 1)
        gain = np.interp(np.arange(len(x)), 441*np.arange(len(level))+220, offsets)
        y = x * (10**(gain[:, None]/20)).astype('f')
        # Broad microphone compensation, with tighter limits at both extremes.
        freq = np.geomspace(70, 16000, 13)
        centers = np.sqrt(freq[:-1]*freq[1:])
        correction = np.zeros(12)
        base = y
        for step in ((1., .85, .7) if strong else (.85, .55)):
            correction += step*(self.bands-bands)
            bound = 16 if strong else 10
            edge = 11 if strong else 6
            correction = np.clip(correction, -bound, bound)
            correction[[0, -1]] = np.clip(correction[[0, -1]], -edge, edge)
            taps = signal.firwin2(1025, np.r_[0, centers, 22050],
                                   10**(np.r_[correction[0], correction, 0]/20), fs=44100)
            y = signal.oaconvolve(base, taps.astype('f')[:, None], axes=0)[512:512+len(x)]
            bands, width = _spectrum(y)
        mid, side = _ms(y).T
        if strong and self.width > -45 and width < self.width-9:
            # Decorrelated early reflections supply width missing on mono inputs.
            reflections = np.zeros_like(mid)
            for delay, amount in ((441, .68), (703, -.52), (1097, .41), (1613, -.29)):
                reflections[delay:] += amount*mid[:-delay]
            desired = np.std(mid)*10**(min(-3, self.width)/20)
            side = side+reflections*(desired/max(np.std(reflections), 1e-8))
            width = _db(np.mean(side**2))-_db(np.mean(mid**2))
        if width > -70:
            side = side * 10**(np.clip(self.width-width, -24 if strong else -18, 12 if strong else 8)/20)
        y = np.column_stack((mid+side, mid-side)).astype('f')
        loudness = _profile(y)[3]
        if strong:
            # Bounded linked soft knee before the final oversampled peak check.
            y *= float(10**(np.clip(self.loudness-loudness, -12, 9)/20))
            level = np.max(np.abs(y), axis=1)
            knee = np.maximum(0, level-.60)
            y *= np.minimum(1., (.60+.24*np.tanh(knee/.24))/np.maximum(level, 1e-8))[:, None]
            loudness = _profile(y)[3]
        peak = np.max(np.abs(signal.resample_poly(y, 4, 1, axis=0)))
        trim = min(np.clip(self.loudness-loudness, -12, 9), -1.25-20*np.log10(peak))
        return y*float(10**(trim/20))


def _detectors(dry, processed):
    """Short-time detector bank for source-driven gain, tails and transients."""
    def level(x):
        x = x[:len(x)//441*441].reshape(-1, 441)
        return np.maximum(-95, _db(np.mean(x*x, axis=1)))

    def history(x, ms):
        alpha = np.exp(-10/ms)
        return signal.lfilter([1-alpha], [1, -alpha], x, zi=[alpha*x[0]])[0]

    x = dry.mean(axis=1)
    y = processed.mean(axis=1)
    a, b = level(x), level(y)
    fast = history(b, 25)
    slow = history(b, 180)
    columns = [a, b, b-a, b-fast, fast-slow, a-history(a, 50)]
    for z, l in ((x, a), (y, b)):
        columns.extend([level(np.diff(z, prepend=z[0]))-l,
                        level(signal.lfilter([.04], [1, -.96], z))-l])
    for delay in (1, 3, 8, 16, 25, 33, 50):
        if len(a) <= delay:
            raise ValueError("Detector needs more than half a second")
        columns.append(np.r_[np.full(delay, -95.), a[:-delay]]-b)
    Z = np.column_stack(columns)
    return b, Z


@dataclass(frozen=True)
class GainMemory:
    center: np.ndarray
    spread: np.ndarray
    weights: np.ndarray

    @staticmethod
    def _design(z):
        return np.column_stack((np.ones(len(z)), z, np.maximum(z, 0)))

    @classmethod
    def learn(cls, dry, processed, target):
        dry, processed, target = map(_check, (dry, processed, target))
        if not len(dry) == len(processed) == len(target):
            raise ValueError("Aligned audio required")
        b, detectors = _detectors(dry, processed)
        mid = target.mean(axis=1)[:len(b)*441].reshape(-1, 441)
        t = _db(np.mean(mid**2, axis=1))
        active = (b > -80) & (t > -80)
        if active.sum() < 60:
            raise ValueError("Insufficient voiced training audio")
        f = detectors[active]
        center = np.median(f, axis=0)
        spread = np.maximum(4., np.std(f, axis=0))
        x = cls._design(np.clip((f-center)/spread, -3, 3))
        y = np.clip((t-b)[active], -9, 9)
        w = np.ones(len(x))
        for _ in range(4):
            reg = np.eye(x.shape[1])*.055*len(x)
            coef = np.linalg.solve((x.T*w)@x+reg, (x.T*w)@y)
            w = 1/np.maximum(1., np.abs(y-x@coef)/1.5)
        return cls(center, spread, coef)

    def apply(self, dry, processed, strength=1.):
        dry, processed = map(_check, (dry, processed))
        if len(dry) != len(processed) or not 0 <= strength <= 1:
            raise ValueError("Invalid source or strength")
        b, f = _detectors(dry, processed)
        x = self._design(np.clip((f-self.center)/self.spread, -3, 3))
        gain = np.clip(x@self.weights, -5, 5)*np.clip((b+88)/15, 0, 1)
        gain = np.interp(np.arange(len(processed)), np.arange(len(gain))*441+220, gain)
        return processed*np.power(10., strength*gain[:, None]/20).astype('f')


def _speech_distribution(a):
    block = a[:len(a)//882*882].reshape(-1, 882, 2)
    level = _db(np.mean(block**2, axis=(1, 2)))
    voiced = level[level > max(-80, np.percentile(level, 90)-45)]
    if len(voiced) < 15:
        raise ValueError("Insufficient voiced frames")
    q = np.percentile(voiced, [5, 10, 25, 50, 75, 90, 97])
    return level, q-q[3]


@dataclass(frozen=True)
class PhraseStyle:
    """Bounded phrase dynamics and spectral adaptation after a native style."""
    style: StyleProfile
    distribution: np.ndarray
    crest: float

    @classmethod
    def learn(cls, target):
        x = _check(target)
        return cls(StyleProfile.learn(x), _speech_distribution(x)[1],
                   float(_db(np.max(x*x))-_db(np.mean(x*x))))

    def apply(self, processed):
        # Preserve interchannel phase and avoid synthesizing stereo from a
        # near-mono target. Use linked gain envelopes for consonants and tails.
        x = self.style.apply(processed, strong=True)
        edges = np.geomspace(70, 16000, 13)
        centers = np.sqrt(edges[:-1]*edges[1:])
        for strength in (.86, .60):
            levels, distribution = _speech_distribution(x)
            threshold = max(-80, np.percentile(levels, 90)-45)
            pivot = np.median(levels[levels>threshold])
            g = np.interp(levels-pivot, distribution,
                          np.clip(self.distribution-distribution, -5, 5))
            g *= np.clip((levels-threshold+8)/8, 0, 1)
            x *= np.power(10., strength*np.interp(np.arange(len(x)),
                              np.arange(len(g))*882+441, g)/20).astype('f')[:, None]
            bands = _spectrum(x)[0]
            error = np.clip(self.style.bands-bands, -5, 5)
            error -= np.median(error)
            taps = signal.firwin2(2049, np.r_[0, centers, 22050],
                                   10**(strength*np.r_[error[0], error, 0]/20), fs=44100)
            x = signal.oaconvolve(x, taps.astype('f')[:, None], axes=0)[1024:1024+len(x)]
        # Power-law transient stage, calibrated from peak-to-RMS statistics.
        rms = np.sqrt(np.mean(x*x))
        current = float(20*np.log10(np.max(abs(x))/rms))
        shape = np.clip((self.crest-current)/max(current, 6), -.38, .25)
        relative = np.max(abs(x), axis=1)/rms
        x *= np.maximum(relative, 1.)[:, None]**float(shape)
        _, width, _, loudness = _profile(x)
        if width > -70 and self.style.width > -70:
            mid, side = _ms(x).T
            side = side*float(10**(np.clip(self.style.width-width, -4, 4)/20))
            x = np.column_stack([mid+side, mid-side])
            loudness = _profile(x)[3]
        peak = np.max(np.abs(signal.resample_poly(x, 4, 1, axis=0)))
        gain = min(self.style.loudness-loudness, -1.25-20*np.log10(peak))
        return x*float(10**(gain/20))
