"""Opt-in bounded neutral-start search combining physical effect structures and
existing coherent/nonlinear native roots in a single tournament. No holdout or
locked package argument. Analysis only; render_train must invoke the native DSP.
"""
import numpy as np
from architecture_evidence import evidence,seeds
from phase_tone import phase_response
from unified_search import Tournament,RootEvidence
from one_shot_pipeline import neutral,append_native,curve_node
from native_package_io import encode,decode
from spectral_balance import proposal as spectrum
from window_dynamics import fit_window_curve
from compact_refine import append_correction
from character_refine import room_variants


def search(dry,target,render_train,features,score,window,*,max_renders=32):
    if type(max_renders) is not int or not 16<=max_renders<=80:raise ValueError('invalid architecture budget')
    ev=evidence(dry,target);pool=Tournament(target,render_train,features,score,window,max_renders)
    x=np.asarray(dry);root=RootEvidence(pool.t)
    # Allocate conventional fallback before any evidence-routed hypothesis.
    d=neutral(False);y=pool.render(encode(d))
    for kind in (0,2,4):
        for _,_,_,mat in root.fit(y,kind,[(1025,.015,.35)]):
            pool.propose('coherent-root-'+str(kind),'root-'+str(kind),lambda:append_native(d,mat,kind,128))
    root_limit=max(pool.calls,min(max_renders-7,int(max_renders*.65)))
    for label,d in seeds(ev):
        if pool.calls+2>root_limit:break
        try:
            y=pool.render(encode(d));pool.propose(label+'+tone',label,lambda:append_native(d,spectrum(y,pool.t,1.,12.)))
        except (ValueError,RuntimeError,np.linalg.LinAlgError) as ex:pool.rows.append(dict(label=label,error=str(ex)[:180]))
    if not pool.survivors:raise RuntimeError('no native candidate')
    def curve(q):
        d=decode(q.raw);g=d['globals']['outputDb'];pool.propose(q.label+'+curve',q.lineage,lambda:append_correction(d,curve_node(*fit_window_curve(q.pcm,pool.t,g,25.),25.)))
    def phase(q):
        d=decode(q.raw);pool.propose(q.label+'+phase-response',q.lineage,lambda:append_native(d,phase_response(x,q.pcm,pool.t,.75)))
    def room(q):
        for label,d in room_variants(decode(q.raw)):
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+'+label,q.lineage,lambda d=d:d)
    for label,f in (('active-dynamics',curve),('phase-response',phase),('room-coordinates',room)):
        if pool.calls>=pool.budget-1:break
        pool.round(label,f)
    raw,r=pool.finish();r.update(scope='opt-in architecture cold start',architecture_evidence=ev,fft_count=root.fft_count,target_fft_cache_hits=root.fft_hits);return raw,r
