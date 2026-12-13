"""Raw-level diagnostics on already aligned native renders; no audio rendering.

Keep canonical matching score unchanged. Do not align, normalize or fit on a
holdout. A waveform error is diagnostic, not a perceptual similarity score.
"""
import numpy as np


def raw_diagnostics(reference, candidate, sr):
    if not isinstance(sr, (int, np.integer)) or not 32000 <= sr <= 192000:
        raise ValueError('invalid sample rate')
    t, y = (np.asarray(a, dtype=np.float64) for a in (reference, candidate))
    if t.shape != y.shape or t.ndim != 2 or t.shape[1] != 2 or len(t) < sr//4 or not (np.isfinite(t).all() and np.isfinite(y).all()):
        raise ValueError('expected finite aligned stereo with at least 250 ms')
    def db(power): return 10*np.log10(np.maximum(power, 1e-12))
    def frames(a, length, hop):
        p = np.mean(a*a, axis=1)
        s = np.r_[0., np.cumsum(p)]
        i = np.arange(0, len(a)-length+1, hop)
        return db(np.maximum(0., (s[i+length]-s[i])/length))
    def mean(a): return float(np.mean(a)) if a.size else None
    level_t, level_y = db(np.mean(t*t)), db(np.mean(y*y))
    a,b = (frames(z, round(sr*.025), round(sr*.010)) for z in (t,y))
    active = a >= max(-90., float(level_t)-35.)
    quiet = ~active
    p,q = (frames(z, round(sr*.005), round(sr*.005)) for z in (t,y))
    onset = (np.diff(p) >= 3.) & (p[1:] >= max(-90., float(level_t)-35.))
    release = (np.diff(p) <= -3.) & (p[:-1] >= max(-90., float(level_t)-35.))
    err = y-t
    norm = np.linalg.norm(t)*np.linalg.norm(y)
    # Fixed, sample-synchronous correlation; no best-lag search or polarity flip.
    corr = float(np.clip(np.sum(t*y)/norm,-1,1)) if norm>1e-12 else None
    return dict(reference_rms_dbfs=float(level_t), candidate_rms_dbfs=float(level_y),
                gain_error_db=float(level_y-level_t), raw_envelope_mae_db=mean(abs(b-a)),
                active_envelope_mae_db=mean(abs(b[active]-a[active])),
                quiet_envelope_mae_db=mean(abs(b[quiet]-a[quiet])),
                quiet_excess_db=mean(np.maximum(b[quiet]-a[quiet],0)),
                quiet_deficit_db=mean(np.maximum(a[quiet]-b[quiet],0)),
                attack_change_mae_db=mean(abs(np.diff(q)[onset]-np.diff(p)[onset])),
                release_change_mae_db=mean(abs(np.diff(q)[release]-np.diff(p)[release])),
                sample_correlation=corr, raw_residual_dbfs=float(db(np.mean(err*err))),
                relative_residual_db=float(db(np.mean(err*err))-level_t),
                reference_peak_dbfs=float(db(np.max(t*t))),candidate_peak_dbfs=float(db(np.max(y*y))),
                active_frames=int(active.sum()), quiet_frames=int(quiet.sum()))


def select_first_pass(rows, *, target=.5, gain_ceiling_db=1.):
    """Rank only train receipts; expensive full/stress checks stay mandatory.

    Caller supplies the unchanged existing component/stereo eligibility gate.
    Return best eligible index or None, never promote a preset. Require raw
    gain as an explicit separate condition for a target hit.
    """
    def valid(r):
        return (r.get('train_guard_pass') is True and
                all(isinstance(r.get(k),(int,float)) and not isinstance(r[k],bool) and np.isfinite(r[k]) for k in ('score','gain_error_db','raw_envelope_mae_db')) and
                r['score']>=0 and r['raw_envelope_mae_db']>=0)
    if not (np.isfinite(target) and target>0 and np.isfinite(gain_ceiling_db) and gain_ceiling_db>=0): raise ValueError('invalid thresholds')
    eligible=[(i,r) for i,r in enumerate(rows) if valid(r)]
    if not eligible: return dict(index=None, train_target_hit=False, promotion=False)
    # Do not hide a very large gain error behind a low shape score.
    i,r=min(eligible,key=lambda ir:(not(ir[1]['score']<target and abs(ir[1]['gain_error_db'])<=gain_ceiling_db), ir[1]['score']+.2*abs(ir[1]['gain_error_db'])+.1*ir[1]['raw_envelope_mae_db'],ir[0]))
    return dict(index=i,train_target_hit=bool(r['score']<target and abs(r['gain_error_db'])<=gain_ceiling_db),promotion=False)


def estimate_level_curve(reference, candidate, sr, *, max_correction_db=12.):
    """One analytical proposal from aligned training audio only.

    Estimate a bounded monotone input/output curve from simultaneous RMS
    windows. The result is a proposal for existing native dynamics, not a
    renderer, and must be measured through the actual processor.
    """
    if not (np.isfinite(max_correction_db) and 0 < max_correction_db <= 12):
        raise ValueError('invalid correction bound')
    raw_diagnostics(reference, candidate, sr)  # shared geometry/finite checks
    t,y = (np.asarray(a,dtype=np.float64) for a in (reference,candidate))
    def env(a):
        s=np.r_[0.,np.cumsum(np.mean(a*a,axis=1))];n=round(sr*.025)
        i=np.arange(0,len(a)-n+1,round(sr*.010))
        return 10*np.log10(np.maximum((s[i+n]-s[i])/n,1e-12))
    a,b=env(t),env(y)
    knots=np.array([-105.,-75.,-60.,-48.,-36.,-24.,-12.,0.])
    # Do not manufacture signal in silence, or extrapolate noisy measurements.
    valid=(a>-100)&(b>-100)
    if np.count_nonzero(valid)<10: raise ValueError('insufficient joint active windows')
    vals=np.full(len(knots),np.nan);vals[0]=0.
    for i,k in enumerate(knots[1:],1):
        mask=valid&(abs(b-k)<=8.)
        if mask.sum()>=5: vals[i]=np.median(a[mask]-b[mask])
    known=np.isfinite(vals)
    if known.sum()<2: raise ValueError('insufficient observed level bins')
    vals=np.clip(np.interp(knots,knots[known],vals[known]),-max_correction_db,max_correction_db)
    # Monotone output levels, finite slope no higher than 2 dB/dB.
    out=knots+vals
    for i in range(1,len(out)):
        out[i]=np.clip(out[i],out[i-1],out[i-1]+2*(knots[i]-knots[i-1]))
    return knots.tolist(),(out-knots).tolist()
