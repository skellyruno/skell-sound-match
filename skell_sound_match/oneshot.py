"""Single-pair, offline acoustic identification. No preset or reference replay."""
from dataclasses import dataclass

import numpy as np
from scipy import ndimage, signal

from .response_match import _check


def _frames(x, floor=-100.):
    mono = x.mean(1).astype(float)
    energy = np.cumsum(np.r_[0., mono*mono])
    level = 10*np.log10(np.maximum((energy[1102::441]-energy[:-1102:441])/1102, 1e-14))
    return np.maximum(level, floor)


def _history(x, delay):
    return np.r_[np.full(delay, -100.), x][:len(x)]


def _design(level):
    columns = [level]
    for n in (3, 10, 25, 50):
        columns.append(ndimage.maximum_filter1d(level, n, origin=(n-1)//2))
    for n in (5, 12, 17, 25, 33, 38, 50, 75):
        columns.append(_history(level, n))
    return np.column_stack(columns)


def _curve(x, center, scale):
    z = np.clip((x-center)/scale, -3., 3.)
    return np.column_stack((np.ones(len(z)), z, np.maximum(z, 0), np.maximum(-1-z, 0)))


def _fit_gain(source, target, residual):
    levels = _frames(source)
    y = _frames(target)
    X = _design(levels)
    active = (levels > -95) & (y > -100)
    if active.sum() < 12:
        raise ValueError("Insufficient overlap in training audio")
    center = np.median(X[active], 0)
    scale = np.maximum(6., np.std(X[active], 0))
    A = _curve(X[active], center, scale)
    delta = np.clip((y-levels)[active], -32, 32)
    weights = np.ones(len(A))
    for _ in range(4):
        reg = np.eye(A.shape[1])*len(A)*(.09 if residual else .012)
        reg[0, 0] = .001
        c = np.linalg.solve((A.T*weights)@A+reg, (A.T*weights)@delta)
        weights = 1/np.maximum(1., abs(delta-A@c)/2)
    return center, scale, c


def _gain(source, params, limit):
    level = _frames(source)
    center, scale, coef = params
    frames = _curve(_design(level), center, scale)@coef
    frames = np.clip(frames, -limit, limit)
    frames = ndimage.gaussian_filter1d(frames, .75)
    db = np.interp(np.arange(len(source)), np.arange(len(frames))*441+551, frames)
    return source * np.power(10., db/20).astype('f')[:, None]


@dataclass(frozen=True)
class OneShot:
    """Learn gain memory before a stereo filter, followed by residual gain."""
    pre: tuple
    taps: np.ndarray
    post: tuple

    @staticmethod
    def _filter(x, taps):
        return signal.oaconvolve(x.mean(1)[:, None], taps, axes=0)[256:256+len(x)]

    @classmethod
    def learn(cls, dry, target):
        dry, target = _check(dry), _check(target)
        if len(dry) != len(target):
            raise ValueError("Aligned audio required")
        pre = _fit_gain(dry, target, False)
        x = _gain(dry, pre, 30).mean(1)
        # Estimate coherent phase and smoothed power separately. Phase falls
        # back to zero where the source cannot explain the reference.
        def transform(a):
            frames = np.lib.stride_tricks.sliding_window_view(a, 4096)[::1024]
            return np.fft.rfft(frames*np.hanning(4096), axis=1)
        X = transform(x)
        energy = np.mean(abs(X)**2, 0)
        if energy.max() < 1e-12:
            raise ValueError("No active mid channel")
        denom = energy+energy.max()*1e-8
        columns = []
        for channel in target.T:
            Y = transform(channel)
            cross = np.mean(X.conj()*Y, 0)
            yp = np.mean(abs(Y)**2, 0)
            coherence = abs(cross)/np.sqrt(denom*yp+1e-18)
            response = ndimage.gaussian_filter1d(cross/denom, 2)
            power = np.sqrt(ndimage.gaussian_filter1d(yp, 4) /
                            ndimage.gaussian_filter1d(denom, 4))
            phase = np.where(coherence>.18, np.angle(response), 0.)
            h = np.fft.irfft(np.clip(power, .02, 12)*np.exp(1j*phase))
            columns.append(np.roll(h, 256)[:513]*np.hanning(513))
        taps = np.column_stack(columns).astype('f')
        filtered = cls._filter(_gain(dry, pre, 30), taps)
        return cls(pre, taps, _fit_gain(filtered, target, True))

    def apply(self, dry):
        y = self._filter(_gain(_check(dry), self.pre, 30), self.taps)
        return _gain(y, self.post, 6)


def _vocal_states(dry, processed):
    if len(dry) != len(processed) or len(dry) < 44100:
        raise ValueError("Supply at least one second of aligned dry and processed audio")
    e, d = _frames(processed, -140.), _frames(dry, -140.)
    features = []
    for audio in (dry, processed):
        mag = abs(signal.stft(audio.mean(1), 44100, nperseg=1102, noverlap=661,
                              nfft=2048, boundary=None, padded=False)[2])
        for lo, hi in ((3,11), (11,30), (30,90), (90,210), (210,370), (370,670)):
            features.append(10*np.log10(np.mean(mag[lo:hi]**2, 0)+1e-15))
        features.append(10*np.log10(np.max(mag**2, 0)/(np.mean(mag**2, 0)+1e-14)+1e-8))
    f = np.column_stack(features)
    active = np.clip((d+78)/24, 0, 1)
    hiss = np.clip((f[:, 4]-f[:, 1]+24)/22, 0, 1)
    states = np.column_stack((active*(1-hiss), active*hiss, 1-active))
    ctx = [d, e, d-e, f[:, 1]-d, f[:, 5]-d, f[:, 6], f[:, 8]-e, f[:, 12]-e, f[:, 13]]
    for n in (4, 12, 25, 45):
        for env in (d, e):
            ctx.append(ndimage.maximum_filter1d(env, n, origin=(n-1)//2)-e)
    return e, states, np.column_stack(ctx)


@dataclass(frozen=True)
class VocalStates:
    center: np.ndarray
    spread: np.ndarray
    weights: np.ndarray
    loud: float

    @staticmethod
    def _basis(ctx, center, spread):
        z = np.clip((ctx-center)/spread, -2.5, 2.5)
        return np.column_stack([np.ones(len(z)), z, np.maximum(z, 0)])

    @classmethod
    def learn(cls, dry, processed, target):
        if len(target) != len(processed):
            raise ValueError("Reference must be aligned")
        e, states, ctx = _vocal_states(_check(dry), _check(processed))
        ref = _frames(_check(target), -140.)
        active = (e > -110) & (ref > -110)
        if active.sum() < 12:
            raise ValueError("Too little voiced overlap")
        center = np.median(ctx[active], axis=0)
        spread = np.maximum(4, np.std(ctx[active], axis=0))
        x = cls._basis(ctx, center, spread)
        residual = np.clip(ref-e, -14, 14)
        weights = []
        for part in states.T:
            w = active*part
            reg = np.eye(x.shape[1])*max(w.sum()*.08, 4)
            for _ in range(5):
                coef = np.linalg.solve((x.T*w)@x+reg, (x.T*w)@residual)
                w = active*part/np.maximum(1, abs(residual-x@coef))
            weights.append(coef)
        return cls(center, spread, np.stack(weights).T, float(np.percentile(e[active], 90)))

    def apply(self, dry, processed):
        e, states, ctx = _vocal_states(_check(dry), _check(processed))
        delta = np.sum((self._basis(ctx, self.center, self.spread)@self.weights)*states, axis=1)
        gain = ndimage.gaussian_filter1d(np.clip(delta, -8, 8), .7)*np.clip((self.loud-e)/12, .1, 1)
        gain *= np.clip((e+110)/10, 0, 1)
        db = np.interp(np.arange(len(processed)), np.arange(len(gain))*441+551, gain)
        return processed*np.power(10., db/20).astype('f')[:, None]


def render_match(args):
    from pathlib import Path
    import soundfile as sf
    from .response_match import PhraseStyle, GainMemory, fit_response

    def load(path):
        if not path:
            raise ValueError("Missing aligned training/source audio")
        audio, rate = sf.read(path, dtype="float32", always_2d=True)
        if rate != 44100 or audio.shape[1] > 2:
            raise ValueError("Expected 44.1 kHz mono or stereo")
        return _check(np.broadcast_to(audio, (len(audio), 2)))

    source, target = load(args.source), load(args.target)
    if args.mode == "style":
        y = PhraseStyle.learn(target).apply(source)
    elif args.mode == "fast-style":
        from .fast_style import FastStyle
        y = FastStyle.learn(target).apply(source)
    elif args.mode == "one-shot":
        y = OneShot.learn(load(args.dry_training), target).apply(source)
    elif args.mode == "memory":
        model = GainMemory.learn(load(args.dry_training), load(args.training), target)
        y = model.apply(load(args.dry), source, .8)
    elif args.mode == "vocal-states":
        model = VocalStates.learn(load(args.dry_training), load(args.training), target)
        y = model.apply(load(args.dry), source)
    else:
        y = fit_response([load(args.training)], target, paired=True).apply(source)
    peak = np.max(np.abs(signal.resample_poly(_check(y), 4, 1, axis=0)))
    y *= min(1., 10**(-1.35/20)/peak)
    with Path(args.output).open("xb") as f:
        sf.write(f, y, 44100, format="WAV", subtype="FLOAT")
