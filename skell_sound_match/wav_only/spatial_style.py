"""Supporting spatial evidence for unrelated vocal performances.

Compare distributions, never time-align different singers. Echo peaks are
hypotheses: stereo vocals, room reflections and music can produce them too.
No measurement here establishes a listening approval or identifies a preset.
"""
import numpy as np
from scipy import signal


def _audio(source, rate):
    x = np.asarray(source)
    if (type(rate) is not int or not 32000 <= rate <= 192000
            or np.iscomplexobj(x) or x.ndim != 2 or x.shape[1] != 2
            or len(x) < rate or not np.isfinite(x).all()):
        raise ValueError('At least one second of finite real stereo audio required')
    return x.astype(float)


def echo_evidence(source, rate=44100):
    """Signed, pre-emphasized mid-to-later-side correlation, 40–800 ms.

    Three disjoint regions must agree before a peak is called recurring.
    Confidence is a correlation, not a probability or an effect identity.
    """
    x = _audio(source, rate)
    x = signal.sosfilt(signal.butter(2, [350, 6000], 'bandpass', fs=rate,
                                   output='sos'), x, axis=0)
    x = signal.lfilter([1, -.95], [1], x, axis=0)
    # 11.025 kHz retains the analysis band below its new Nyquist.
    # Resampling includes its own anti-alias filter.
    x = signal.resample_poly(x, 1, 4, axis=0)
    sr = rate / 4
    mid, side = x.mean(1), (x[:, 0]-x[:, 1])*.5
    lags = np.arange(round(.04*sr), round(.8*sr)+1)
    rows = []
    for lo, hi in zip(np.linspace(0, len(x), 4, dtype=int)[:-1],
                      np.linspace(0, len(x), 4, dtype=int)[1:]):
        a, b = mid[lo:hi], side[lo:hi]
        count = len(a)
        if count <= lags[-1]+32:
            rows.append(np.zeros(len(lags)))
            continue
        corr = signal.correlate(b, a, 'full', method='fft')[count-1+lags]
        ae = np.r_[0., np.cumsum(a*a)]
        be = np.r_[0., np.cumsum(b*b)]
        denom = np.sqrt(ae[count-lags]*(be[-1]-be[lags]))
        rows.append(np.divide(corr, denom, out=np.zeros_like(corr),
                              where=denom > 1e-16))
    rows = np.asarray(rows)
    average = np.median(rows, axis=0)
    peaks, _ = signal.find_peaks(abs(average), distance=round(.012*sr))
    peaks = sorted(peaks, key=lambda k: abs(average[k]), reverse=True)[:8]
    evidence = []
    radius = max(1, round(.002*sr))
    for k in peaks:
        local = [r[max(0, k-radius):k+radius+1] for r in rows]
        signed = [float(v[np.argmax(abs(v))]) for v in local]
        recurring = (min(abs(v) for v in signed) >= .12
                     and len(set(np.sign(signed))) == 1)
        evidence.append(dict(milliseconds=float(lags[k]*1000/sr),
                             correlation=float(average[k]),
                             regional_correlations=signed, recurring=recurring))
    return dict(peaks=evidence, scope='ambiguous echo hypotheses, not recovered settings')


def describe(source, rate=44100):
    """Gain-invariant stereo balance, phase, width and movement statistics."""
    x = _audio(source, rate)
    frame, hop = round(rate*.04), round(rate*.02)
    v = np.lib.stride_tricks.sliding_window_view(x, frame, axis=0)[::hop]
    energy = np.mean(v*v, axis=(1, 2))
    active = energy > max(float(np.max(energy))*1e-3, 1e-15)
    if np.count_nonzero(active) < 10:
        raise ValueError('Insufficient active stereo evidence')
    e = np.mean(v*v, axis=2)
    lr = np.mean(v[:, 0]*v[:, 1], axis=1)
    mid = np.mean((v[:, 0]+v[:, 1])**2, axis=1)*.25
    side = np.mean((v[:, 0]-v[:, 1])**2, axis=1)*.25
    eps = max(float(np.max(energy))*1e-10, 1e-24)
    ild = 10*np.log10((e[:, 0]+eps)/(e[:, 1]+eps))
    width = 10*np.log10((side+eps)/(mid+eps))
    coherence = lr/np.sqrt((e[:, 0]+eps)*(e[:, 1]+eps))
    adjacent = active[1:] & active[:-1]
    movement = np.abs(np.diff(ild))[adjacent]
    return dict(ild_db=np.quantile(ild[active], [.1, .5, .9]).tolist(),
                width_db=np.quantile(width[active], [.1, .5, .9]).tolist(),
                correlation=np.quantile(coherence[active], [.1, .5, .9]).tolist(),
                movement_db=np.quantile(movement, [.5, .9]).tolist()
                if len(movement) else [0., 0.])


def distance(actual, target):
    """Separate errors; callers must not label their sum perceptual similarity."""
    return {k: float(np.mean(np.abs(np.asarray(actual[k])-target[k])))
            for k in ('ild_db', 'width_db', 'correlation', 'movement_db')}
