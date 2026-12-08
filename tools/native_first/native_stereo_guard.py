"""Frequency-resolved stereo diagnostics of actual native renders; no DSP."""
import numpy as np

BANDS = (0, 160, 400, 1000, 2500, 6000, 12000)
FLOOR = 1e-7  # -70 dBFS power per 100 ms band


def _profile(x, rate):
    x = np.asarray(x, dtype=np.float64)
    n = rate // 10
    if x.ndim != 2 or x.shape[1] != 2 or len(x) < 3*n or not np.isfinite(x).all():
        raise ValueError('Expected at least three finite stereo analysis frames')
    w = np.hanning(n)
    hz = np.fft.rfftfreq(n, 1/rate)
    edges = [b for b in BANDS if b < rate/2] + [rate/2]
    # Process bounded chunks; avoid allocating the whole recording FFT.
    out = []
    for start in range(0, len(x)//n, 32):
        frames = x[start*n:min(start+32,len(x)//n)*n].reshape(-1,n,2)
        f = np.fft.rfft(frames*w[None,:,None], axis=1)
        norm = np.full(len(hz), 2/(n*np.sum(w*w)))
        norm[0] *= .5
        if n % 2 == 0: norm[-1] *= .5
        l, r = f[:,:,0], f[:,:,1]
        rows = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            mask = (hz>=lo)&((hz<hi) if hi<rate/2 else (hz<=hi))
            a = np.sum(abs(l[:,mask])**2*norm[mask], axis=1)
            b = np.sum(abs(r[:,mask])**2*norm[mask], axis=1)
            cross = np.sum(l[:,mask]*r[:,mask].conj()*norm[mask], axis=1)
            power = a+b
            denom = np.maximum(power, 1e-24)
            # Normalized signed descriptors; remain defined for one silent channel.
            rows.append(np.stack((power,(a-b)/denom,2*cross.real/denom,2*cross.imag/denom),axis=-1))
        out.append(np.stack(rows,axis=1))
    return edges, np.concatenate(out,axis=0)


def compare(reference, baseline, challenger, rate):
    """Fixed ref/incumbent mask; veto regressions, never change canonical score."""
    if type(rate) is not int or not 32000 <= rate <= 192000:
        raise ValueError('Invalid sample rate')
    if not np.shape(reference)==np.shape(baseline)==np.shape(challenger):
        raise ValueError('Expected aligned equal-length audio')
    edges, a = _profile(reference,rate)
    _, b = _profile(baseline,rate)
    _, c = _profile(challenger,rate)
    active = (a[:,:,0] >= FLOOR) | (b[:,:,0] >= FLOOR)
    leakage = (~active) & (c[:,:,0] >= 10*FLOOR)
    # A silent candidate cannot appear to match a live reference by defaulting to zero.
    dropout = (a[:,:,0] >= FLOOR) & (b[:,:,0] >= FLOOR) & (c[:,:,0] < FLOOR)
    bands = []
    for i, (lo,hi) in enumerate(zip(edges[:-1],edges[1:])):
        m = active[:,i]
        count = int(m.sum())
        if count < 3:
            bands.append(dict(lo_hz=lo,hi_hz=hi,active_frames=count,before=None,after=None))
            continue
        before = np.mean(abs(a[m,i,1:] - b[m,i,1:]),axis=0)
        after = np.mean(abs(a[m,i,1:] - c[m,i,1:]),axis=0)
        bands.append(dict(lo_hz=lo,hi_hz=hi,active_frames=count,before=before.tolist(),after=after.tolist()))
    valid = [row for row in bands if row['before'] is not None]
    # 0.05 normalized descriptor units: experimental research veto, not perceptual calibration.
    regressions = [row['lo_hz'] for row in valid if np.any(np.array(row['after']) > np.array(row['before'])+.05)]
    return dict(schema='skell.native-stereo-guard.v1',descriptors=['balance','signed_cross_real','signed_cross_imag'],bands=bands,
                regression_bands_hz=regressions,new_leakage_frames=int(leakage.sum()),dropout_frames=int(dropout.sum()),
                passes=bool(valid and not regressions and not leakage.any() and not dropout.any()),
                independent_validation=False,production_approved=False)
