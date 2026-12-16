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
    # Frame-local normalized autocorrelation gives coarse pitch evidence only.
    # Report uncertainty instead of assigning a singer identity or genre.
    m=signal.resample_poly(mid,80,441).astype(float)  # 8 kHz
    frames=np.lib.stride_tricks.sliding_window_view(m,320)[::160].copy()
    frames-=frames.mean(axis=1,keepdims=True);frames*=np.hanning(320)
    ac=np.fft.irfft(abs(np.fft.rfft(frames,640,axis=1))**2,640,axis=1)[:,:124]
    ac/=np.maximum(ac[:,0:1],1e-12)
    lags=np.arange(12,123);band=ac[:,lags]
    lag=lags[band.argmax(1)];confidence=band.max(1)
    voiced=(confidence>.55)&(np.mean(frames**2,axis=1)>max(1e-10,np.max(np.mean(frames**2,axis=1))*1e-4))
    f0=8000/lag[voiced]
    pitch=[float(v) for v in np.percentile(f0,[10,50,90])] if len(f0)>=5 else None
    return dict(active_fraction=float(active.mean()), dynamic_span_db=float(q[2]-q[0]),
                pitch_estimate_hz_p10_p50_p90=pitch, periodic_frame_fraction=float(voiced.mean()),
                pitch_evidence='heuristic normalized autocorrelation; octave errors possible',
                side_mid_db=float(width), high_mid_db=float(10*np.log10(power(3500,10000)/power(350,2000))))


def prepare_song(mix, rate, role='all_vocals', *, separator=None, vocal_backend=None, role_references=None, spatial_guidance=False, covariance_guidance=False, role_noise_context=None):
    """Prepare one bounded excerpt. A learned vocal backend may be injected.

    The backend must return a vocal estimate of identical geometry. Role
    extraction is still heuristic; residual vocals stay out of the backing.
    No isolated-target or paired claim follows from mixture consistency.
    """
    mix = audio(mix)
    if rate != RATE or len(mix)>RATE*30 or role not in (*ROLES,'all_vocals'):
        raise ValueError('44.1 kHz excerpt <=30s and valid vocal role required')
    if role_noise_context is not None and (not covariance_guidance or vocal_backend is None or role_references is None):raise ValueError('role noise context requires covariance guidance, labelled roles and a vocal backend')
    if covariance_guidance and spatial_guidance:raise ValueError('choose one guided role method')
    if covariance_guidance and role_references is None:raise ValueError('covariance guidance requires role references')
    if spatial_guidance and role_references is None:raise ValueError("spatial guidance requires role references")
    if separator is None and role_references is None:
        from skell_sound_match.song_stems import separate as separator
    v = audio(vocal_backend(mix.copy(),rate)) if vocal_backend is not None else mix
    if v.shape != mix.shape:
        raise ValueError('vocal backend changed geometry')
    if role_references is not None:
        if vocal_backend is None:raise ValueError("role-guided preparation requires a vocal-isolation backend")
        if role != "all_vocals" and role not in role_references:raise ValueError("selected role needs a labelled reference")
        if covariance_guidance:
            from covariance_roles import covariance_roles
            nuisance=None
            if role_noise_context is not None:
                context=audio(role_noise_context,minimum=RATE)
                if len(context)>30*RATE:raise ValueError('bounded instrumental-only context required')
                nuisance=audio(vocal_backend(context.copy(),rate),minimum=RATE)
                if nuisance.shape!=context.shape:raise ValueError('context backend changed geometry')
                # A backend with no measurable leaked accompaniment needs no nuisance dictionary.
                if np.mean(nuisance.astype(float)**2)<1e-14:nuisance=None
            s=covariance_roles(v,rate,role_references,nuisance_reference=nuisance)
        elif spatial_guidance:
            from spatial_roles import spatial_roles
            s=spatial_roles(v,rate,role_references)
        else:
            from role_guidance import estimate_roles
            s=estimate_roles(v,rate,role_references)
    else:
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
    total_energy=max(float(np.mean(vocal.astype(float)**2)),1e-14)
    meta['role_evidence']={k:dict(energy_relative_to_vocal_db=float(10*np.log10(max(float(np.mean(v.astype(float)**2)),1e-14)/total_energy)),verified=False) for k,v in roles.items()}
    meta['role_labels']='reference-guided estimates; not verified roles' if role_references is not None else 'heuristic acoustic candidates; no role confidence or accuracy assertion'
    meta['spatial_guidance']=bool(spatial_guidance)
    meta['covariance_guidance']=bool(covariance_guidance)
    meta['role_noise_context_supplied']=role_noise_context is not None
    meta['role_noise_context_provenance']='caller-declared instrumental-only passage; not independently certified' if role_noise_context is not None else None
    meta['role_noise_dictionary_used']=bool(role_noise_context is not None and nuisance is not None)
    meta['role_reference_keys']=sorted(role_references) if role_references is not None else []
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


def role_quality(estimates, references, accompaniment):
    """Assess distinct known aligned role stems; no metric from unlabeled mixes."""
    if set(estimates)!=set(references) or not estimates or not set(estimates)<=set(ROLES):
        raise ValueError('matching explicit role reference keys required')
    b=audio(accompaniment)
    refs={k:audio(v) for k,v in references.items()}
    if any(v.shape!=b.shape for v in refs.values()):raise ValueError('unaligned role references')
    out={}
    for role,truth in refs.items():
        e=audio(estimates[role]);other=b.copy()
        for k,v in refs.items():
            if k!=role:other=other+v
        out[role]=separation_quality(e,truth,other)
    return out
