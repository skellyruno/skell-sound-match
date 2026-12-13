"""Training-only paired effect evidence; never a renderer or preset approval.

Estimates observable direct dynamics, not vendor parameters or effect order.
Residual energy is deliberately ambiguous (EQ, saturation, modulation, wet).
"""
import numpy as np
from scipy.optimize import lsq_linear


def direct_dynamics_evidence(source, reference, sr):
    """Choose a bounded gain/hinge model on chronological training folds.

    Only positively coherent frames contribute to direct gain fitting. The
    later part of the *supplied training slice* is an internal check; the
    caller must keep external validation completely outside this function.
    """
    x, y = (np.asarray(v, dtype=np.float64) for v in (source, reference))
    if (type(sr) is not int or not 32000 <= sr <= 192000 or x.shape != y.shape
            or x.ndim != 2 or x.shape[1] != 2 or len(x) < sr*2
            or not np.isfinite(x).all() or not np.isfinite(y).all()):
        raise ValueError('expected aligned finite stereo training audio of at least two seconds')
    n = round(sr*.02)
    x, y = (v[:len(v)//n*n].reshape(-1,n*2) for v in (x,y))
    xx, yy, xy = (np.mean(v, axis=1) for v in (x*x,y*y,x*y))
    db = lambda p: 10*np.log10(np.maximum(p,1e-15))
    lev, target = db(xx), db(yy)
    coh = xy/np.sqrt(np.maximum(xx*yy,1e-30))
    floor = max(-85., float(np.percentile(lev,90))-55.)
    active = (lev >= floor) & (target >= -100.)
    good = active & (coh >= .8)
    cut = len(lev)*2//3
    fit, check = good.copy(), good.copy()
    fit[cut:] = False
    check[:cut] = False
    result = dict(status='insufficient_direct_evidence', model='unknown',
                  direct_frames=int(good.sum()), active_frames=int(active.sum()),
                  coherent_fraction=float(good.sum()/max(1,active.sum())),
                  quiet_target_frames=int(((lev<floor)&(target>=floor)).sum()),
                  residual_fraction=float(np.clip(np.sum(np.maximum(yy-xy*xy/np.maximum(xx,1e-15),0))/max(1e-15,np.sum(yy)),0,1)),
                  parameters=None, validation_gain_mae_db=None, baseline_gain_mae_db=None,
                  routing_hints=[], promotion=False)
    if result['residual_fraction'] > .15:
        result['routing_hints'].append('investigate_tone_nonlinear_or_wet_residual')
    if result['quiet_target_frames'] >= 5:
        result['routing_hints'].append('investigate_tail_or_noise_before_gate')
    if min(fit.sum(),check.sum()) < 20:
        return result
    # Direct projection preserves level; avoid using total wet RMS as gain.
    gain = 20*np.log10(np.maximum(xy/np.maximum(xx,1e-15),1e-8))
    baseline = float(np.clip(np.median(gain[fit]),-24,24))
    err = lambda p,m: float(np.mean(np.abs(gain[m]-p[m])))
    base = np.full(len(gain),baseline)
    be, bv = err(base,fit), err(base,check)
    best = (bv, 'gain', dict(gain_db=baseline), be)
    # Minimum data support on either side of each hinge; no extrapolated
    # threshold based on unobserved quiet/loud levels.
    if np.ptp(lev[fit]) >= 12:
        thresholds = np.unique(np.percentile(lev[fit],[20,35,50,65,80]))
        for kind in ('compression','expansion','combined'):
            pairs = [(None,t) for t in thresholds] if kind=='compression' else [(t,None) for t in thresholds] if kind=='expansion' else [(a,b) for a in thresholds for b in thresholds if b-a>=8]
            for low,high in pairs:
                if any(t is not None and min(np.sum(fit&(lev<t)),np.sum(fit&(lev>=t)),np.sum(check&(lev<t)),np.sum(check&(lev>=t)))<8 for t in (low,high)):
                    continue
                cols = [np.ones(len(lev))]
                if low is not None: cols.append(-np.maximum(low-lev,0))
                if high is not None: cols.append(-np.maximum(lev-high,0))
                a = np.column_stack(cols)
                upper = [24.] + ([4.] if low is not None else []) + ([.9] if high is not None else [])
                lower = [-24.] + [0.]*(len(cols)-1)
                # Robust IRLS on training only; bounded and deterministic.
                w = np.ones(int(fit.sum()))
                for _ in range(3):
                    z = lsq_linear(a[fit]*w[:,None],gain[fit]*w,bounds=(lower,upper)).x
                    w = np.sqrt(np.minimum(1.,2./np.maximum(np.abs(gain[fit]-a[fit]@z),1e-8)))
                pred = a@z
                e,v = err(pred,fit),err(pred,check)
                if e > be-.15 or v > bv-.15 or v+.08*(len(cols)-1)>=best[0]:
                    continue
                p = dict(gain_db=float(z[0]))
                if low is not None: p.update(expansion_threshold_db=float(low), expansion_slope=float(z[1]))
                if high is not None: p.update(compression_threshold_db=float(high), compression_slope=float(z[-1]))
                best = (v+.08*(len(cols)-1),kind,p,e)
    _,kind,p,_ = best
    pred = np.full(len(lev),p['gain_db'])
    if 'expansion_slope' in p: pred -= p['expansion_slope']*np.maximum(p['expansion_threshold_db']-lev,0)
    if 'compression_slope' in p: pred -= p['compression_slope']*np.maximum(lev-p['compression_threshold_db'],0)
    result.update(status='estimated',model=kind,parameters=p,validation_gain_mae_db=err(pred,check),baseline_gain_mae_db=bv)
    if kind in ('compression','combined'): result['routing_hints'].append('test_native_compressor')
    if kind in ('expansion','combined'): result['routing_hints'].append('test_native_expander')
    return result
