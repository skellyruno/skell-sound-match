"""Balanced cold-start native structure competition, training data only.
Reuse the existing gate policy unchanged. No locked preset input or holdout.
"""
import copy
import numpy as np
from adaptive_gate import gate_proposals, staged_root_gain
from architecture_evidence import evidence, seeds
from character_refine import room_variants
from compact_refine import append_correction
from joint_dynamics import joint_proposals
from one_shot_pipeline import neutral, append_native, curve_node, band_node
from native_package_io import encode, decode
from phase_tone import phase_response
from multiview_tone import multiview_response
from spectral_balance import proposal as spectrum
from temporal_fit import fit_temporal, envelope_node
from window_dynamics import fit_window_curve
from band_fit17 import propose_band
from coherent_residual import propose_residual
from unified_search import RootEvidence, Tournament


def structures(ev):
    """Interleave supported wet and dry architectures before refinement."""
    menu=list(seeds(ev))
    wet=[(n,d) for n,d in menu if n.startswith('pitch-room-') or n in ('room','chorus','chorus-room','room-chorus')]
    yield from wet
    for n,d in wet:
        if n=='chorus' or n=='room-chorus':continue
        z=copy.deepcopy(d);s=next(s for s in z['chain'] if s['enabled'] and s['type']==18)
        s['wet']=.85;s['params'][0]=.8;s['params'][3]=.55
        yield n+'-long',z
    names={n for n,_ in wet}
    yield from ((n,d) for n,d in menu if n not in names)


def search(dry,target,render_train,features,score,window,*,max_renders=48,experimental_multiview=False):
    if type(max_renders) is not int or not 24<=max_renders<=80:raise ValueError('invalid structural render budget')
    ev=evidence(dry,target);x=np.asarray(dry);pool=Tournament(target,render_train,features,score,window,max_renders)
    roots=RootEvidence(pool.t);pitch=ev['pitch'] is not None;wet=ev['wet_evidence'] or ev['wide_evidence']
    settings=[dict(micGateOn=False),dict(micGateOn=True)]+gate_proposals(x,pool.t)[:1]
    root_limit=min(max_renders-12,7 if pitch else 12 if wet else 17)
    root_champs=[]
    for i,g in enumerate(settings):
        if pool.calls>=root_limit-1:break
        d=neutral(g['micGateOn']);d['globals'].update(g);y=pool.render(encode(d))
        menu=((0,[(1025,.012,.45)]),(2,[(1025,.006,.2),(4097,.015,.35)]),(4,[(4097,.012,.35)])) if i<2 else ((2,[(2049,.009,.25)]),(4,[(2049,.018,.5)]))
        candidates=[]
        for kind,opts in menu:
            if pool.calls>=root_limit:break
            try:
                for taps,_,_,mat in roots.fit(y,kind,opts):
                    if pool.calls>=root_limit:break
                    q=pool.offer(f'root-{i}-{kind}-{taps}',encode(append_native(d,mat,kind,128)),f'root-{i}-{kind}')
                    if q is not None:candidates.append(q)
            except (ValueError,RuntimeError,np.linalg.LinAlgError) as ex:pool.rows.append(dict(label=f'root-{i}-{kind}',error=str(ex)[:180]))
        if candidates:root_champs.append(min(candidates,key=lambda q:q.rank))
    structural=[];limit=min(max_renders-10,pool.calls+(18 if wet or pitch else 8))
    for n,d in structures(ev):
        if pool.calls+2>limit:break
        try:
            y=pool.render(encode(d))
            mat=multiview_response(y,pool.t) if experimental_multiview else spectrum(y,pool.t,1.,12.)
            q=pool.offer(n+('+multiview' if experimental_multiview else '+tone'),encode(append_native(d,mat)),n)
            if q is not None:structural.append(q)
        except (ValueError,RuntimeError,np.linalg.LinAlgError) as ex:pool.rows.append(dict(label=n,error=str(ex)[:180]))
    if not pool.survivors:raise RuntimeError('no valid native root or structure')
    def curve(q,ms=25.):
        d=decode(q.raw);g=d['globals']['outputDb'];pool.propose(q.label+f'+curve-{ms:g}',q.lineage,lambda:append_correction(d,curve_node(*fit_window_curve(q.pcm,pool.t,g,ms),ms)))
    # Rescue a whole family's best candidate before discarding it.
    for q in ([min(root_champs,key=lambda q:q.rank)] if root_champs else [])+([min(structural,key=lambda q:q.rank)] if structural else []):
        if pool.calls<pool.budget-1:curve(q)
    def gain(q):
        d=decode(q.raw)
        if d['chain'][0]['type']==59 and abs(q.lu)>.05:pool.propose(q.label+'+gain',q.lineage,lambda:staged_root_gain(d,-q.lu))
    def tone(q):
        d=decode(q.raw)
        if experimental_multiview:pool.propose(q.label+'+multiview-refine',q.lineage,lambda:append_native(d,multiview_response(q.pcm,pool.t,.85,8.)))
        else:pool.propose(q.label+'+phase-tone',q.lineage,lambda:append_native(d,phase_response(x,q.pcm,pool.t,.75)))
    def temporal(q):
        d=decode(q.raw);g=d['globals']['outputDb'];pool.propose(q.label+'+temporal',q.lineage,lambda:append_correction(d,envelope_node(fit_temporal(q.pcm,pool.t,g,12.),12.,.8)))
    def joint(q):
        d=decode(q.raw)
        for label,node in joint_proposals(q.pcm,pool.t,d['globals']['outputDb']):
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+'+label,q.lineage,lambda node=node:append_correction(d,node))
    def band(q):
        d=decode(q.raw);g=d['globals']['outputDb'];pool.propose(q.label+'+band',q.lineage,lambda:append_native(d,np.array([[1.,1.,1.,-1.]]),node=band_node(propose_band(q.pcm,pool.t,g,10.),10.,.8)))
    def residual(q):
        d=decode(q.raw);pool.propose(q.label+'+coherent',q.lineage,lambda:append_native(d,propose_residual(q.pcm,pool.t,.7,513),lead=128))
    def room(q):
        for label,d in list(room_variants(decode(q.raw)))[:3]:
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+'+label,q.lineage,lambda d=d:d)
    rounds=[('gain',gain),('phase-tone',tone),('temporal',temporal),('joint',joint),('band',band),('coherent',residual),('curve-fast',lambda q:curve(q,5.)),('curve-slow',lambda q:curve(q,80.))]
    if wet or pitch:rounds.insert(1,('room',room))
    for name,fn in rounds:
        if pool.calls>=pool.budget-1:break
        pool.round(name,fn)
    raw,report=pool.finish();report.update(scope='neutral-start structural family tournament',experimental_multiview=bool(experimental_multiview),architecture_evidence=ev,root_families=len(root_champs),structural_candidates=len(structural),fft_count=roots.fft_count,target_fft_cache_hits=roots.fft_hits);return raw,report
