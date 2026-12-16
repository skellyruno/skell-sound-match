"""One native tournament entry point; paired and unpaired metrics stay distinct.
Training excerpts only. A caller supplies actual native rendering for the exact
serialized package; independent and peak qualification remain outside search.
"""
import copy
from dataclasses import dataclass
import numpy as np
from scipy import signal
import pyloudnorm as ln
from native_package_io import encode, decode
from one_shot_pipeline import neutral, append_native, curve_node
from compact_refine import append_correction
from scaled_native_fit import style_curve
from fast_spectral_proposal import proposal as fast_spectrum
from reference_preparation import audio, profile, prepare_song, RATE


@dataclass(frozen=True)
class Window:
    start: float
    end: float


def style_features(x, rate, window):
    """Distribution metric, deliberately distinct from the paired Main score."""
    if rate!=RATE:
        raise ValueError('44.1 kHz required')
    x=audio(x[round(window.start*rate):round(window.end*rate)],minimum=RATE)
    mid,side=x.mean(1),(x[:,0]-x[:,1])*.5
    f,p=signal.welch(mid,RATE,nperseg=2048)
    edges=np.geomspace(70,16000,13)
    b=np.array([p[(f>=a)&(f<z)].sum() for a,z in zip(edges,edges[1:])])
    b=10*np.log10(np.maximum(b/max(b.sum(),1e-20),1e-8))
    frames=x[:len(x)//882*882].reshape(-1,882,2)
    e=10*np.log10(np.maximum(np.mean(frames.astype(float)**2,axis=(1,2)),1e-14))
    e=e[e>max(-80,np.percentile(e,90)-45)]
    if len(e)<15:
        raise ValueError('insufficient style activity')
    q=np.percentile(e,[10,25,50,75,90]);q-=q[2]
    return dict(tone=b,width=max(-40.,float(10*np.log10(max(np.mean(side**2),1e-14)/max(np.mean(mid**2),1e-14)))),
                env=q,crest=float(20*np.log10(max(np.max(abs(x)),1e-12)/np.sqrt(np.mean(x.astype(float)**2)))))


def style_score(a,b):
    tone=float(np.mean(abs(a['tone']-b['tone'])))
    env=float(np.mean(abs(a['env']-b['env'])))
    width=abs(a['width']-b['width']);crest=abs(a['crest']-b['crest'])
    return dict(score=.48*tone+.30*env+.12*width+.10*crest,tone=tone,envelope=env,width=width,crest=crest)


def _slot(doc, kind, params, wet=1.):
    d=copy.deepcopy(doc)
    i=max((i for i,s in enumerate(d['chain']) if s['enabled']),default=-1)+1
    if i>=16 or d['chain'][i]['type']!=0:
        raise ValueError('occupied rack')
    d['chain'][i]=dict(slotId=i,type=kind,enabled=True,wet=float(wet),params=list(params)+[.5]*12)
    d['activeSlotCount']=max(d['activeSlotCount'],i+1)
    return d


def _consensus(values):
    a=np.asarray(values,dtype=float)
    return np.where(np.all(a>0,axis=0)|np.all(a<0,axis=0),np.sign(a[0])*np.min(abs(a),axis=0),0.)


def style_native(source, target, render_train, *, max_renders=16, locked=None, extra_sources=()):
    """One tournament, multiple independently rendered training performances.

    Separate native invocations reset processor state between takes. All takes
    have equal duration and weight; no aligned comparison is inferred. The
    candidate budget counts packages, while actual processor calls are recorded.
    """
    from unified_search import Tournament
    takes=[audio(v,minimum=3*RATE) for v in (source,*extra_sources)]
    t=audio(target,minimum=3*RATE)
    if len(takes)>4 or len(t)>30*RATE:
        raise ValueError('at most four training takes and a bounded reference')
    n=min(*(len(v) for v in takes),30*RATE//len(takes), *([len(t)] if len(takes)==1 else []))
    if n<3*RATE:raise ValueError('at least three seconds per take')
    takes=[v[:n] for v in takes]
    # Preserve the established single-take path; full-reference comparison is opt-in with multiple takes.
    if len(takes)==1:t=t[:n]
    total=n*len(takes)
    descriptor=style_features(t,RATE,Window(0,len(t)/RATE))
    # Tournament requires same geometry for its callback and reference. The
    # scaffold is only used for geometry; all comparisons use the full reference
    # descriptor, never a truncated or repeated-reference style metric.
    scaffold=np.tile(t,(int(np.ceil(total/len(t))),1))[:total]
    native_calls=0
    def render(raw):
        nonlocal native_calls
        parts=[]
        for x in takes:
            native_calls+=1
            y=audio(render_train(raw,x),minimum=n)
            if y.shape!=x.shape:raise ValueError('native take geometry mismatch')
            parts.append(y)
        return np.concatenate(parts)
    def features(x,rate,window):
        lo,hi=round(window.start*rate),round(window.end*rate)
        # Tournament folds refer to a fraction of each take, not to a
        # contiguous range crossing a concatenation boundary.
        a,b=round(lo/len(takes)),round(hi/len(takes))
        if not 0<=a<b<=n or b-a<RATE:raise ValueError('insufficient per-take fold')
        return [style_features(x[i*n+a:i*n+b],rate,Window(0,(b-a)/rate)) for i in range(len(takes))]
    def score(ignored,b):
        rows=[style_score(descriptor,v) for v in b]
        # Equal weight per take, with a worst-take guard in the training rank.
        return {k:float(.5*np.mean([v[k] for v in rows])+.5*max(v[k] for v in rows)) for k in rows[0]}
    pool=Tournament(scaffold,render,features,score,Window,max_renders)
    pool.tl=float(pool.meter.integrated_loudness(t))
    base=neutral(False)
    if locked is not None:
        pool.offer('locked',locked,'benchmark')
    else:
        pool.offer('neutral',encode(base),'neutral')
        for label,kind,params,wet in [('compression',19,[.5,.27,.12,.3],1.),('drive',5,[.42,.5,.5,.5],.85)]:
            pool.propose(label,label,lambda k=kind,p=params,w=wet:_slot(base,k,p,w))
        if descriptor['width']>-35:
            pool.propose('room','room',lambda:_slot(base,18,[.65,.6,.05,.35],.45))
            pool.propose('chorus','chorus',lambda:_slot(base,20,[.18,.25,.4,.6],.4))
    def tone(q):
        def fit():
            proposals=[fast_spectrum(v,t,1.,9.) for v in np.split(q.pcm,len(takes))]
            mat=np.mean(proposals,axis=0)
            # Competing microphones/performances cannot create artificial side.
            if len(takes)>1:
                h=mat[:,0].copy();mat=np.column_stack((h,h,h,-h))
            return append_native(decode(q.raw),mat)
        pool.propose(q.label+'+power-tone',q.lineage,fit)
    def phrase(q):
        d=decode(q.raw)
        def fit():
            curves=[style_curve(v,t,d['globals']['outputDb'],.85) for v in np.split(q.pcm,len(takes))]
            return append_correction(d,curve_node(curves[0][0],_consensus([v[1] for v in curves]).tolist(),25.))
        pool.propose(q.label+('+phrase-consensus' if len(takes)>1 else '+phrase'),q.lineage,fit)
    # Codex's crest/phrase insight enters the same native candidate budget.
    def transient(q):
        from style_transient import multitake_transient
        d=decode(q.raw)
        node=multitake_transient(np.split(q.pcm,len(takes)),t,d['globals']['outputDb'],.85)
        if node is not None:
            pool.propose(q.label+'+transient-consensus',q.lineage,lambda:append_correction(d,node))
    stages=[('power-domain-tone',tone),('phrase-distribution',phrase)]
    if len(takes)>1:stages.append(('transient-character',transient))
    stages.append(('tone-refine',tone))
    for name,fn in stages:
        if pool.calls<pool.budget-1:pool.round(name,fn)
    raw,receipt=pool.finish()
    receipt.update(metric='style-distribution-v1',selection_metric='style-multitake-mean-worst-v2' if len(takes)>1 else 'style-distribution-v1',paired=False,
                   training_frames=total,reference_frames=len(t),training_takes=len(takes),frames_per_take=n,
                   processor_invocations=native_calls,scope='native unpaired training research',promotion=False)
    return raw,receipt


def match(source, reference, render_train, *, kind, same_take=False, locked=None,
          max_renders=16, role='all_vocals', separator=None, vocal_backend=None,
          instrumental_context=None, song_window=None, extra_sources=(), adaptive_context=False, phrase_balanced=False, physical_coordinates=False, role_references=None, spatial_guidance=False, formant_evidence=False, covariance_guidance=False, structural_evidence=False, role_noise_context=None):
    """One entry, three input preparations, no competing production renderers."""
    source=audio(source,minimum=3*RATE)
    if role_noise_context is not None and (kind!='song' or not covariance_guidance or vocal_backend is None or instrumental_context is not None):raise ValueError('role noise context requires song, covariance guidance and separate vocal backend')
    if adaptive_context and (kind!='song' or instrumental_context is None):raise ValueError('adaptive context requires song and instrumental context')
    if covariance_guidance and (kind!='song' or role_references is None or spatial_guidance):raise ValueError('covariance guidance requires song role references and no competing guided method')
    if spatial_guidance and (kind!='song' or role_references is None):raise ValueError('spatial guidance requires song role references')
    if (phrase_balanced or physical_coordinates or formant_evidence or structural_evidence) and kind!='paired':raise ValueError('paired proposal requires aligned evidence')
    if role_references is not None and kind!='song':raise ValueError('role references require song mode')
    if kind=='paired':
        if extra_sources:raise ValueError('additional unpaired takes are not aligned pair evidence')
        from unified_search import search,refine
        from skell_sound_match._shared_match.paired_metric import _features,_score,Window as PairWindow
        target=audio(reference,minimum=3*RATE)
        if same_take is not True or source.shape!=target.shape or len(source)>30*RATE:
            raise ValueError('explicit aligned same-take training pair required')
        callback=lambda raw:render_train(raw,source)
        options=dict(max_renders=max_renders,r1_fast_spectral=True,r1_state_balanced=True,evidence_routing=True,r1_phrase_balanced=bool(phrase_balanced),r1_physical_coordinates=bool(physical_coordinates),r1_formant_evidence=bool(formant_evidence),r1_structural_evidence=bool(structural_evidence))
        if locked is None:
            raw,receipt=search(source,target,callback,_features,_score,PairWindow,**options)
        else:
            raw,receipt=refine(locked,target,callback,_features,_score,PairWindow,**options)
        receipt.update(metric='existing-paired',paired=True,reference_kind='paired')
        return raw,receipt
    if kind=='song':
        song=audio(reference)
        if song_window is not None:
            a,b=song_window
            if not (type(a) is int and type(b) is int and 0<=a<b<=len(song) and 3*RATE<=b-a<=30*RATE):
                raise ValueError('invalid declared song training window')
        else:
            a,b=0,len(song)
            if b>30*RATE:raise ValueError('declare a bounded training window in the full song')
        if instrumental_context is not None:
            if vocal_backend is not None:raise ValueError('choose one vocal estimate backend')
            from guided_vocal import estimate_vocals, estimate_vocals_adaptive
            estimate=estimate_vocals_adaptive if adaptive_context else estimate_vocals
            vocal_backend=lambda x,r:estimate(x,r,instrumental_context)
        target,_,metadata=prepare_song(song[a:b],RATE,role,separator=separator,vocal_backend=vocal_backend,role_references=role_references,spatial_guidance=spatial_guidance,covariance_guidance=covariance_guidance,role_noise_context=role_noise_context)
        metadata.update(song_training_frames=[a,b],song_total_frames=len(song),adaptive_context=bool(adaptive_context))
    elif kind=='style':
        target=audio(reference,minimum=3*RATE)
        metadata=dict(source='isolated-reference',paired=False,character=profile(target))
    else:
        raise ValueError('unknown reference kind')
    raw,receipt=style_native(source,target,render_train,max_renders=max_renders,locked=locked,extra_sources=extra_sources)
    receipt.update(reference_kind=kind,reference_metadata=metadata,promotion=False)
    return raw,receipt
