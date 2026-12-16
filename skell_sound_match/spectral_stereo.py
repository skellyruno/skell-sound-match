"""Offline frequency-dependent stereo challenger; no preset promotion."""
import numpy as np
from scipy.signal import firwin2, fftconvolve, resample_poly

BANDS = (0, 160, 400, 1000, 2500, 6000, 12000)


def _audio(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or x.shape[1] != 2 or not np.isfinite(x).all():
        raise ValueError('finite stereo audio required')
    return x


def _ms(x):
    return np.column_stack(((x[:, 0]+x[:, 1])/2, (x[:, 0]-x[:, 1])/2))


def _lr(x):
    return np.column_stack((x[:, 0]+x[:, 1], x[:, 0]-x[:, 1]))


def _peak(x):
    return float(20*np.log10(max(1e-12, np.max(np.abs(resample_poly(x, 4, 1, axis=0))))))


def _edges(rate):
    return np.array([b for b in BANDS if b < rate/2]+[rate/2])


def _levels(x, rate):
    n = rate//10
    w = np.hanning(n)
    frames = x[:len(x)//n*n].reshape(-1,n,2)*w[None,:,None]
    power = abs(np.fft.rfft(frames,axis=1))**2
    power[:,1:-1 if n%2==0 else None] *= 2
    power /= n*np.sum(w*w)
    hz = np.fft.rfftfreq(n,1/rate)
    edges = _edges(rate)
    bands = [power[:,(hz>=lo)&((hz<hi) if hi<rate/2 else (hz<=hi)),:].sum(axis=1)
             for lo,hi in zip(edges[:-1],edges[1:])]
    return 10*np.log10(np.maximum(np.stack(bands,axis=1),1e-24))


def _pair(a,b,rate):
    if type(rate) is not int or not 8000<=rate<=192000:
        raise ValueError('invalid rate')
    a,b = _audio(a),_audio(b)
    if a.shape != b.shape or len(a)<5*rate:
        raise ValueError('aligned equal-length stereo pair of at least five seconds required')
    return a,b


def fit(reference, candidate, rate):
    """Fit only on caller-supplied development audio; gains are private data."""
    a,b = _pair(reference,candidate,rate)
    a,b = _levels(_ms(a),rate),_levels(_ms(b),rate)
    active = (a>-70)&(b>-70)
    gains = np.zeros(a.shape[1:])
    for k,ch in np.ndindex(gains.shape):
        mask = active[:,k,ch]
        if mask.sum()>=10:
            gains[k,ch] = np.clip(.75*np.median((a-b)[mask,k,ch]),-3,3)
    return gains


def apply(candidate, rate, gains):
    """Symmetric offline FIR, smooth gain interpolation, no circular convolution."""
    if type(rate) is not int or not 8000<=rate<=192000:
        raise ValueError('invalid rate')
    x = _ms(_audio(candidate)); edges = _edges(rate)
    gains = np.asarray(gains,dtype=float)
    if gains.shape != (len(edges)-1,2) or not np.isfinite(gains).all() or np.max(abs(gains))>3:
        raise ValueError('invalid frozen gains')
    centers = (edges[1:]+edges[:-1])/2
    taps = 2*int(np.ceil(rate*.01))+1
    for ch in range(2):
        g = 10**(gains[:,ch]/20)
        h = firwin2(taps,np.r_[0,centers,rate/2],np.r_[g[0],g,g[-1]],fs=rate)
        x[:,ch] = fftconvolve(x[:,ch],h,mode='same')
    return _lr(x)


def compare(reference, baseline, challenger, rate):
    """Measure actual output, not predicted gain; masks fixed by reference/baseline."""
    a,b = _pair(reference,baseline,rate); _,c = _pair(a,challenger,rate)
    a,b,c = (_levels(_ms(x),rate) for x in (a,b,c))
    active = (a>-70)|(b>-70)
    counts = active.sum(axis=0)
    before = np.sum(np.where(active,abs(a-b),0),axis=0)/np.maximum(counts,1)
    after = np.sum(np.where(active,abs(a-c),0),axis=0)/np.maximum(counts,1)
    valid = counts>=10
    # Both recordings must actually contain measurable side energy. A noisy
    # baseline alone is not evidence of a stereo target.
    shared = ((a>-70)&(b>-70)).sum(axis=0)>=10
    # Do not hide newly introduced energy by excluding quiet cells from MAE.
    # Separate veto keeps the metric mask fixed across different challengers.
    new_leakage = int(np.count_nonzero((~active)&(c>-65)))
    peak = _peak(challenger)
    peak_ok = peak<=-1
    improvement = float(np.mean((before-after)[valid])) if valid.any() else 0.
    # No band may lose >0.10 dB on this diagnostic. Missing side abstains.
    eligible = bool(shared[:,0].any() and shared[:,1].any() and new_leakage==0 and
                    np.all((after-before)[valid]<=.10) and improvement>=.05 and peak_ok)
    return dict(eligible=eligible, before=before.tolist(),after=after.tolist(),
                counts=counts.tolist(),shared_active=shared.tolist(),new_leakage_cells=new_leakage,mean_improvement_db=improvement,
                peak_dbtp=peak,approved=False)


def diagnose(reference, baseline, rate):
    """Same-recording split, explicitly NOT independent; separate FIR boundary."""
    a,b = _pair(reference,baseline,rate)
    n = int(len(a)*.6)//(rate//10)*(rate//10)
    gains = fit(a[:n],b[:n],rate)
    if len(a)-n<5*rate:
        raise ValueError('later segment too short')
    report = compare(a[n:],b[n:],apply(b[n:],rate,gains),rate)
    report.update(gains_db=gains.tolist(),independent_holdout=False)
    return report
