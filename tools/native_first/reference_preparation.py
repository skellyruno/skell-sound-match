"""Shared reference preparation and separation evidence; no production DSP."""
import numpy as np
from scipy import signal

RATE = 44100
ROLES = ('lead', 'doubles', 'harmonies', 'adlibs')


def audio(x, *, minimum=4096):
    if np.iscomplexobj(x):
        raise ValueError('complex audio')
    x = np.asarray(x, dtype=np.float32)
    if x.ndim != 2 or x.shape[1] != 2 or len(x) < minimum or not np.isfinite(x).all():
        raise ValueError('finite stereo audio required')
    return x


def profile(x):
    """Acoustic vocal character, not a singer identity or effect diagnosis."""
    x = audio(x, minimum=RATE)
    n = len(x)//882*882
    level = 10*np.log10(np.maximum(np.mean(x[:n].reshape(-1,882,2).astype(float)**2, axis=(1,2)),1e-14))
    active = level > max(-85., float(np.percentile(level,90))-45.)
    if active.sum() < 15:
        raise ValueError('insufficient vocal activity')
    mid, side = x.mean(1), (x[:,0]-x[:,1])*.5
    f,p = signal.welch(mid, RATE, nperseg=2048)
    def power(lo,hi):
        return max(float(p[(f>=lo)&(f<hi)].sum()),1e-14)
    width = 10*np.log10(max(float(np.mean(side**2)),1e-14)/max(float(np.mean(mid**2)),1e-14))
    q = np.percentile(level[active],[10,50,90])
    return dict(active_fraction=float(active.mean()), dynamic_span_db=float(q[2]-q[0]),
                side_mid_db=float(width), high_mid_db=float(10*np.log10(power(3500,10000)/power(350,2000))))


def prepare_song(mix, rate, role='all_vocals', *, separator=None, vocal_backend=None):
    """Prepare one bounded excerpt. A learned vocal backend may be injected.

    The backend must return a vocal estimate of identical geometry. Role
    extraction is still heuristic; residual vocals stay out of the backing.
    No isolated-target or paired claim follows from mixture consistency.
    """
    mix = audio(mix)
    if rate != RATE or len(mix)>RATE*30 or role not in (*ROLES,'all_vocals'):
        raise ValueError('44.1 kHz excerpt <=30s and valid vocal role required')
    if separator is None:
        from skell_sound_match.song_stems import separate as separator
    v = audio(vocal_backend(mix.copy(),rate)) if vocal_backend is not None else mix
    if v.shape != mix.shape:
        raise ValueError('vocal backend changed geometry')
    s = separator(v,rate)
    roles = {k:audio(s[k]) for k in ROLES}
    if any(a.shape != mix.shape for a in roles.values()):
        raise ValueError('role geometry mismatch')
    assigned = sum(roles.values())
    if vocal_backend is None:
        vocal = assigned
        residual_vocal = np.zeros_like(mix)
    else:
        vocal = v
        residual_vocal = vocal-assigned
    instrumental = mix-vocal
    reconstruction = sum(roles.values())+residual_vocal+instrumental
    selected = vocal if role=='all_vocals' else roles[role]
    meta = dict(source='song-estimate',role=role,backend='provided-vocal-backend' if vocal_backend is not None else 'heuristic',
                reconstruction_peak=float(np.max(abs(reconstruction-mix))),
                ground_truth_verified=False, paired=False, character=profile(selected))
    return selected, dict(roles,all_vocals=vocal,unassigned_vocals=residual_vocal,instrumental=instrumental), meta


def separation_quality(estimate, vocal, accompaniment):
    """Known aligned stems only: SI-SDR and projected accompaniment leakage."""
    e,v,b = [audio(x).astype(float).reshape(-1) for x in (estimate,vocal,accompaniment)]
    if not e.shape==v.shape==b.shape:
        raise ValueError('ground truth geometry mismatch')
    e,v,b = [x-x.mean() for x in (e,v,b)]
    if min(v@v,b@b,e@e)<1e-12:
        raise ValueError('non-silent ground truth and estimate required')
    def sdr(x):
        p=v*(x@v/(v@v)); r=x-p
        return float(10*np.log10(max(p@p,1e-12)/max(r@r,1e-12)))
    # Remove the true vocal component before measuring accompaniment projection.
    q=b-v*(b@v/(v@v)); residual=e-v*(e@v/(v@v))
    if q@q<1e-12:
        raise ValueError('accompaniment not independently identifiable')
    leak=q*(residual@q/(q@q))
    return dict(si_sdr_db=sdr(e), mixture_si_sdr_db=sdr(v+b), improvement_db=sdr(e)-sdr(v+b),
                projected_leakage_db=float(10*np.log10(max(leak@leak,1e-12)/max(e@e,1e-12))))
