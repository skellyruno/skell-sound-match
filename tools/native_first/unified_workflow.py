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


def style_native(source, target, render_train, *, max_renders=16, locked=None):
    """Use the same Tournament selection and package calibration as paired search."""
    from unified_search import Tournament
    source,target=audio(source,minimum=3*RATE),audio(target,minimum=3*RATE)
    n=min(len(source),len(target),30*RATE)
    x,t=source[:n],target[:n]
    # Equal computational windows, not alignment. Every source fold compares to
    # the full independently measured training reference distribution.
    descriptor=style_features(t,RATE,Window(0,n/RATE))
    score=lambda ignored,b:style_score(descriptor,b)
    pool=Tournament(t,lambda raw:render_train(raw,x),style_features,score,Window,max_renders)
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
        pool.propose(q.label+'+power-tone',q.lineage,lambda:append_native(decode(q.raw),fast_spectrum(q.pcm,t,1.,9.)))
    def phrase(q):
        d=decode(q.raw)
        pool.propose(q.label+'+phrase',q.lineage,lambda:append_correction(d,curve_node(*style_curve(q.pcm,t,d['globals']['outputDb'],.85),25.)))
    for name,fn in [('power-domain-tone',tone),('phrase-distribution',phrase),('tone-refine',tone)]:
        if pool.calls<pool.budget-1:
            pool.round(name,fn)
    raw,receipt=pool.finish()
    receipt.update(metric='style-distribution-v1',paired=False,training_frames=n,scope='native unpaired training research',promotion=False)
    return raw,receipt


def match(source, reference, render_train, *, kind, same_take=False, locked=None,
          max_renders=16, role='all_vocals', separator=None, vocal_backend=None,
          instrumental_context=None, song_window=None):
    """One entry, three input preparations, no competing production renderers."""
    source=audio(source,minimum=3*RATE)
    if kind=='paired':
        from unified_search import search,refine
        from skell_sound_match.wav_only.vocal_knob_search import _features,_score,Window as PairWindow
        target=audio(reference,minimum=3*RATE)
        if same_take is not True or source.shape!=target.shape or len(source)>30*RATE:
            raise ValueError('explicit aligned same-take training pair required')
        callback=lambda raw:render_train(raw,source)
        options=dict(max_renders=max_renders,r1_fast_spectral=True,r1_state_balanced=True,evidence_routing=True)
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
            from guided_vocal import estimate_vocals
            vocal_backend=lambda x,r:estimate_vocals(x,r,instrumental_context)
        target,_,metadata=prepare_song(song[a:b],RATE,role,separator=separator,vocal_backend=vocal_backend)
        metadata.update(song_training_frames=[a,b],song_total_frames=len(song))
    elif kind=='style':
        target=audio(reference,minimum=3*RATE)
        metadata=dict(source='isolated-reference',paired=False,character=profile(target))
    else:
        raise ValueError('unknown reference kind')
    raw,receipt=style_native(source,target,render_train,max_renders=max_renders,locked=locked)
    receipt.update(reference_kind=kind,reference_metadata=metadata,promotion=False)
    return raw,receipt
