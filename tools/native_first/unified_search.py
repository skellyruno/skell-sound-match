"""One bounded native matching tournament. Analysis only; render callback owns DSP.

Cold starts never accept existing preset bytes. Refinement accepts exactly one
locked preset. Whole-recording reference data must stay outside both searches.
"""
from dataclasses import dataclass
from compact_refine import append_correction, local_variants, earlier_variants
from character_refine import transient_proposals, room_variants
from joint_dynamics import joint_proposals
from evidence_route import route_root_limit, wants_joint, gate_variants
from root_coordinates import root_variants
from physical_coordinates import variants as physical_variants
from pitch_evidence import pitch_evidence, pitch_start, pitch_room_start, room_evidence
import copy
import hashlib
import json
import math
import time
import numpy as np
from scipy import signal
import pyloudnorm as ln
from native_package_io import encode, decode
from one_shot_pipeline import neutral, append_native, curve_node, band_node
from adaptive_gate import gate_proposals, staged_root_gain
from spectral_balance import proposal as spectrum
from fast_spectral_proposal import proposal as fast_spectrum
from temporal_fit import fit_temporal, envelope_node
from window_dynamics import fit_window_curve
from band_fit17 import propose_band
from coherent_residual import propose_residual
from skell_sound_match._shared_match.wet_evidence import propose_echo, native_echo_state

RATE=44100
IDENTITY=np.array([[1.,1.,1.,-1.]])

class RootEvidence:
    """Reuse target FFTs and normal equations for related root proposals."""
    def __init__(self,target):
        self.t=np.asarray(target,dtype=np.float32)
        self.target_fft={}
        self.fft_count=0
        self.fft_hits=0
    def _fft(self,a,n):
        self.fft_count+=1
        return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(a,n,axis=0)[::n//4].transpose(0,2,1)*np.hanning(n)[None,:,None],axis=1)
    def fit(self,x,kind,options):
        """Yield (taps,reg,weight,coefficients) using the proven balanced basis."""
        m=x.mean(1)
        if kind==0:b=np.column_stack((m,(x[:,0]-x[:,1])*.5))
        else:
            p=m.astype(float)**2 if kind>=3 else np.mean(x.astype(float)**2,axis=1)
            def detector(ms):
                q=-np.expm1(-1000/(RATE*ms))
                return np.sqrt(np.maximum(signal.lfilter([q],[1,q-1],p),1e-12))
            a=detector(3)
            slow=detector(85 if kind>=3 else 90)
            if kind in (2,4):
                v=slow if kind>=3 else detector(85)
                w=detector(350)
            g=slow
            g=np.clip(np.maximum(a,g)/.063,.03,30)
            b=np.column_stack((m,m*(np.clip(g**-.5,.2,4)-1),m*(np.clip(g**-.85,.1,6)-1)))
            if kind in (2,4):b=np.column_stack((b,m*(np.clip(a/(v+1e-6),.2,4)-1),m*(np.clip(v/(w+1e-6),.2,4)-1),m*np.abs(m)/(.08+np.abs(m))))
        grouped={}
        for taps,reg,weight in options:
            n=2048 if taps<=1025 else 8192 if taps<=4097 else 32768
            grouped.setdefault(n,[]).append((taps,reg,weight))
        for n,opts in grouped.items():
            X=self._fft(b,n)
            if n not in self.target_fft:self.target_fft[n]=self._fft(self.t,n)
            else:self.fft_hits+=1
            Y=self.target_fft[n];e=np.mean(np.abs(X[:,:,0])**2,axis=1);active=e>max(np.max(e)*1e-5,1e-12)
            if not active.any():continue
            normal={}
            responses={}
            from collections import Counter
            uses=Counter((reg,weight) for _,reg,weight in opts)
            for taps,reg,weight in opts:
                if weight not in normal:
                    w=np.clip((np.median(e[active])/np.maximum(e,1e-12))**weight,.15,6.);w[~active]=.05
                    Xw=X*np.sqrt(w)[:,None,None];Yw=Y*np.sqrt(w)[:,None,None]
                    cov=np.einsum('nfi,nfj->fij',Xw.conj(),Xw,optimize=True);cross=np.einsum('nfi,nfj->fij',Xw.conj(),Yw,optimize=True)
                    diag=np.maximum(np.diagonal(cov,axis1=1,axis2=2).real,0);floor=np.maximum(np.percentile(diag,75,axis=0)*.015,1e-10)
                    normal[weight]=(cov,cross,diag+floor)
                # Different tap lengths can share the same untapered impulse.
                key=(reg,weight)
                if key not in responses:
                    cov,cross,diag=normal[weight]
                    h=np.linalg.solve(cov+reg*diag[:,:,None]*np.eye(b.shape[1])[None],cross)
                    h*=np.minimum(1,8/np.maximum(abs(h),1e-12))
                    responses[key]=np.fft.irfft(h,n=n,axis=0)
                response=responses[key]
                uses[key]-=1
                if not uses[key]:del responses[key]
                z=np.concatenate([response[-128:],response[:taps-128]],axis=0)
                z[:128]*=np.sin(np.linspace(0,np.pi/2,128))[:,None,None]**2;tail=min(512,(taps-128)//4);z[-tail:]*=np.cos(np.linspace(0,np.pi/2,tail))[:,None,None]**2
                z*=min(1.,120/max(np.sum(abs(z),axis=(0,1))))
                yield taps,reg,weight,z.reshape(taps,-1)

@dataclass
class Candidate:
    raw: bytes
    label: str
    lineage: str
    pcm: np.ndarray
    rank: float
    lu: float
    metrics: dict

class Tournament:
    def __init__(self,target,render,features,score,window,max_renders):
        if np.iscomplexobj(target):raise ValueError('complex target')
        self.t=np.asarray(target,dtype=np.float32).copy()
        if self.t.ndim!=2 or self.t.shape[1]!=2 or not 2*RATE<=len(self.t)<=30*RATE or not np.isfinite(self.t).all() or np.mean(self.t.astype(float)**2)<1e-14:raise ValueError('invalid training target')
        if type(max_renders) is not int or not 8<=max_renders<=80:raise ValueError('invalid budget')
        self.t.setflags(write=False);self.render_cb=render;self.features=features;self.score=score;self.window=window;self.budget=max_renders
        cut=2*len(self.t)//3;self.windows={'all':(0,len(self.t)),'first':(0,cut),'last':(cut,len(self.t))}
        self.reference={k:features(self.t,RATE,window(a/RATE,b/RATE)) for k,(a,b) in self.windows.items()}
        self.meter=ln.Meter(RATE);self.tl=float(self.meter.integrated_loudness(self.t))
        if not math.isfinite(self.tl):raise ValueError('undefined reference loudness')
        self.calls=0;self.hits=0;self.seen=set();self.rows=[];self.survivors=[];self.rounds=[];self.neutrals={}
    def render(self,raw):
        if self.calls>=self.budget:raise RuntimeError('render budget exhausted')
        self.calls+=1;y=np.asarray(self.render_cb(raw))
        if y.shape!=self.t.shape or np.iscomplexobj(y) or not np.isfinite(y).all():raise ValueError('invalid native PCM')
        return y.copy()
    def offer(self,label,raw,lineage):
        sha=hashlib.sha256(raw).hexdigest()
        if sha in self.seen:self.hits+=1;return None
        self.seen.add(sha)
        if self.calls>=self.budget-1:return None # reserve exact final rerender
        y=self.render(raw);lu=float(self.meter.integrated_loudness(y)-self.tl)
        m={k:self.score(self.reference[k],self.features(y,RATE,self.window(a/RATE,b/RATE))) for k,(a,b) in self.windows.items()}
        rank=.7*m['all']['score']+.3*max(m['first']['score'],m['last']['score'])+.015*abs(lu)
        if not math.isfinite(rank):raise ValueError('nonfinite rank')
        q=Candidate(raw,label,lineage,y,rank,lu,m)
        self.rows.append(dict(label=label,lineage=lineage,sha256=sha,rank=rank,lu=lu,folds=m))
        # Always keep champion; second survivor is the next best distinct root
        # lineage where available. Neither is lost merely because a round starts.
        pool=sorted(self.survivors+[q],key=lambda z:(z.rank,hashlib.sha256(z.raw).hexdigest()))
        champion=pool[0];runner=next((v for v in pool[1:] if v.lineage!=champion.lineage),None)
        if runner is None and len(pool)>1:runner=pool[1]
        self.survivors=[champion]+([runner] if runner is not None else [])
        return q
    def propose(self,label,lineage,fn):
        if self.calls>=self.budget-1:return
        try:self.offer(label,encode(fn()),lineage)
        except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:self.rows.append(dict(label=label,error=str(e)[:180]))
    def round(self,name,proposer):
        before=self.survivors[0].rank;start=self.calls
        for q in tuple(self.survivors):
            if self.calls>=self.budget-1:break
            try:proposer(q)
            except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:self.rows.append(dict(label=name,error=str(e)[:180]))
        self.rounds.append(dict(name=name,before=before,after=self.survivors[0].rank,renders=self.calls-start))
    def finish(self):
        q=self.survivors[0];d=decode(q.raw);d['globals']['outputDb']=float(np.clip(d['globals']['outputDb']-q.lu,-24,24));raw=encode(d) if abs(q.lu)>.001 else q.raw
        y=self.render(raw);lu=float(self.meter.integrated_loudness(y)-self.tl)
        m={k:self.score(self.reference[k],self.features(y,RATE,self.window(a/RATE,b/RATE))) for k,(a,b) in self.windows.items()}
        rank=.7*m['all']['score']+.3*max(m['first']['score'],m['last']['score'])+.015*abs(lu)
        # Calibration is a new native candidate, not a free post-selection edit.
        # Preserve the exact previously rendered winner when calibration regresses.
        attempted_sha=hashlib.sha256(raw).hexdigest()
        accepted=math.isfinite(rank) and rank<=q.rank+1e-9
        if raw==q.raw and not np.array_equal(y,q.pcm):raise ValueError('nonrepeatable final native PCM')
        if not accepted:raw,y,lu,m,rank=q.raw,q.pcm,q.lu,q.metrics,q.rank
        return raw,dict(selected=q.label,selected_sha256=hashlib.sha256(raw).hexdigest(),rows=self.rows,rounds=self.rounds,native_training_renders=self.calls,deduplicated=self.hits,reference_feature_extractions=len(self.reference),train=m['all'],train_lu=lu,final_rank=rank,calibration_attempt_sha256=attempted_sha,calibration_accepted=bool(accepted),independent=False,promotion=False)

def _refine(pool,full=False):
    def gain(q):
        d=decode(q.raw)
        if abs(q.lu)>.05 and d['chain'][0]['type']==59:pool.propose(q.label+'+internal-gain',q.lineage,lambda:staged_root_gain(d,-q.lu))
    def tone(q):
        d=decode(q.raw);pool.propose(q.label+'+spectral',q.lineage,lambda:append_native(d,spectrum(q.pcm,pool.t,.8)))
    def fast_tone(q):
        d=decode(q.raw);pool.propose(q.label+'+power-domain-tone',q.lineage,lambda:append_native(d,fast_spectrum(q.pcm,pool.t)))
    def curve(q):
        d=decode(q.raw);g=d['globals']['outputDb'];ms=25.
        pool.propose(q.label+'+curve',q.lineage,lambda:append_correction(d,curve_node(*fit_window_curve(q.pcm,pool.t,g,ms),ms)))
    def temporal(q):
        d=decode(q.raw);g=d['globals']['outputDb'];ms=12.
        pool.propose(q.label+'+temporal',q.lineage,lambda:append_correction(d,envelope_node(fit_temporal(q.pcm,pool.t,g,ms),ms,.8)))
    def state_temporal(q):
        d=decode(q.raw);g=d['globals']['outputDb'];ms=12.
        pool.propose(q.label+'+vocal-state-balance',q.lineage,lambda:append_correction(d,envelope_node(fit_temporal(q.pcm,pool.t,g,ms,state_balanced=True,phrase_balanced=getattr(pool,'r1_phrase_balanced',False)),ms,.85)))
    def band(q):
        d=decode(q.raw);g=d['globals']['outputDb'];pool.propose(q.label+'+band',q.lineage,lambda:append_native(d,IDENTITY,node=band_node(propose_band(q.pcm,pool.t,g,10.),10.,.8)))
    def coherent(q):
        d=decode(q.raw);pool.propose(q.label+'+coherent',q.lineage,lambda:append_native(d,propose_residual(q.pcm,pool.t,.7,513),lead=128))
    def wet(q):
        if len(pool.t)<3*RATE:return
        evidence=propose_echo(q.pcm,pool.t)
        if evidence is None:return
        d=append_native(decode(q.raw),IDENTITY)
        slot=[s for s in d['chain'] if s['enabled']][-1]
        slot['nativeMatchState']=json.dumps(native_echo_state(evidence,.8),separators=(',',':'),allow_nan=False)
        pool.propose(q.label+'+echo',q.lineage,lambda:d)
    stages=[('gain',gain),('spectrum',tone),('curve',curve),('temporal',temporal),('wet',wet),('band',band),('coherent',coherent)]
    if getattr(pool,'r1_fast_spectral',False):stages.insert(2,('power-domain-tone',fast_tone))
    if getattr(pool,'r1_state_balanced',False) or getattr(pool,'r1_phrase_balanced',False):stages.insert(4,('vocal-state-balance',state_temporal))
    if full:stages.extend([('spectrum2',tone),('temporal2',temporal)])
    for name,fn in stages:
        if pool.calls>=pool.budget-1:break
        pool.round(name,fn)

def _formant(pool):
    from formant_evidence import formant_evidence, variants
    def propose(q):
        d=decode(q.raw)
        if not any(s['enabled'] and s['type']==30 for s in d['chain']):return
        evidence=formant_evidence(q.pcm,pool.t)
        for label,doc in variants(d,evidence):
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+'+label,q.lineage,lambda doc=doc:doc)
    if pool.calls<pool.budget-1:pool.round('voiced-formant-evidence',propose)

def _structural(pool,limit=9):
    """Native ablations compete inside the existing package budget."""
    from structural_ablation import variants
    q=pool.survivors[0];start=pool.calls;before=q.rank
    stop=min(pool.budget-1,start+limit)
    for label,d in variants(decode(q.raw)):
        if pool.calls>=stop:break
        try:
            candidate=pool.offer(q.label+'+'+label,encode(d),q.lineage+'/structure')
            if candidate is not None and pool.calls<stop:
                pool.propose(candidate.label+'+tone',candidate.lineage,
                             lambda d=d,candidate=candidate:append_native(d,fast_spectrum(candidate.pcm,pool.t)))
        except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:
            pool.rows.append(dict(label=label,error=str(e)[:180]))
    pool.rounds.append(dict(name='native-structural-evidence',before=before,after=pool.survivors[0].rank,renders=pool.calls-start))

def _physical(pool,limit=6):
    """Use existing candidate bytes and renderer, never a separate solver."""
    start=pool.calls
    def propose(q):
        for label,d in physical_variants(decode(q.raw)):
            if pool.calls>=min(pool.budget-1,start+limit):break
            pool.propose(q.label+'+'+label,q.lineage,lambda d=d:d)
    if pool.calls<pool.budget-1:pool.round('native-physical-coordinates',propose)

def _character(pool):
    def transients(q):
        d=decode(q.raw)
        for label,node in transient_proposals(q.pcm,pool.t,d['globals']['outputDb']):
            pool.propose(q.label+'+'+label,q.lineage,lambda node=node:append_correction(d,node))
    def room(q):
        d=decode(q.raw)
        for label,doc in room_variants(d):
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+'+label,q.lineage,lambda doc=doc:doc)
    # Compare both existing survivors. Keep the same global render budget.
    pool.round('native-transient-character',transients)
    if pool.calls<pool.budget-1:pool.round('native-room-coordinates',room)

def _joint(pool):
    def joint(q):
        d=decode(q.raw)
        for label,node in joint_proposals(q.pcm,pool.t,d['globals']['outputDb']):
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+'+label,q.lineage,lambda node=node:append_correction(d,node))
    if pool.calls<pool.budget-1:pool.round('joint-envelope-crest',joint)

def _gate(pool,threshold_only=False):
    def probe(q):
        for label,d in gate_variants(decode(q.raw)):
            if threshold_only and not label.startswith('gate-threshold-'):continue
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+'+label,q.lineage,lambda d=d:d)
    if pool.calls<pool.budget-1:pool.round('gate-coordinates',probe)

def _root_coordinates(pool):
    q=pool.survivors[0];start=pool.calls;before=q.rank
    for label,d in root_variants(decode(q.raw)):
        if pool.calls>=pool.budget-1:break
        pool.propose(q.label+'+root-'+label,q.lineage,lambda d=d:d)
    pool.rounds.append(dict(name='nonlinear-root-coordinates',before=before,after=pool.survivors[0].rank,renders=pool.calls-start))

def _extension(pool):
    def local(q):
        for label,d in local_variants(decode(q.raw)):
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+'+label,q.lineage,lambda d=d:d)
    def earlier(q):
        for label,d in earlier_variants(decode(q.raw)):
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+'+label,q.lineage,lambda d=d:d)
    pool.round('earlier-dynamics',earlier)
    pool.round('compact-local',local)
    def timing(q):
        d=decode(q.raw);g=d['globals']['outputDb']
        for ms in (5.,80.):
            if pool.calls>=pool.budget-1:break
            pool.propose(q.label+'+timing-'+str(ms),q.lineage,lambda:append_correction(d,curve_node(*fit_window_curve(q.pcm,pool.t,g,ms),ms)))
    pool.round('alternate-time',timing)

def search(dry,target,render_train,features,score,window,*,max_renders=40,experimental_joint=False,evidence_routing=False,experimental_root=False,r1_fast_spectral=False,r1_state_balanced=False,r1_phrase_balanced=False,r1_physical_coordinates=False,r1_formant_evidence=False,r1_structural_evidence=False):
    """Cold-start tournament. Only dry and complete designated training prefix."""
    if type(max_renders) is not int or not 8<=max_renders<=80:raise ValueError('invalid budget')
    x=np.asarray(dry)
    if x.shape!=np.shape(target) or np.iscomplexobj(x) or np.iscomplexobj(target) or not np.isfinite(x).all() or np.mean(x.astype(float)**2)<1e-14:raise ValueError('invalid aligned dry training')
    start=time.perf_counter();pool=Tournament(target,render_train,features,score,window,min(max_renders,30));roots=RootEvidence(pool.t)
    pool.r1_fast_spectral=bool(r1_fast_spectral);pool.r1_state_balanced=bool(r1_state_balanced);pool.r1_phrase_balanced=bool(r1_phrase_balanced)
    pitch=pitch_evidence(x,pool.t) if evidence_routing else None
    room=bool(pitch is not None and room_evidence(x,pool.t))
    root_limit=route_root_limit(pitch,room,max_renders) if evidence_routing else min(15,max_renders-3)
    settings=[dict(micGateOn=False),dict(micGateOn=True)]
    evidence=gate_proposals(x,pool.t)
    if evidence:settings.append(evidence[0])
    for i,params in enumerate(settings):
        if pool.calls>=root_limit:break
        d=neutral(params['micGateOn']);d['globals'].update(params);dry_pcm=pool.render(encode(d))
        # Preserve short and long nonlinear model families from earlier runs.
        menu=((0,[(1025,.012,.45)]),(2,[(1025,.006,.2),(4097,.015,.35)]),(4,[(4097,.012,.35)])) if i<2 else ((2,[(2049,.009,.25)]),(4,[(2049,.018,.5)]))
        for kind,options in menu:
            if pool.calls>=root_limit:break
            try:
                for taps,reg,weight,mat in roots.fit(dry_pcm,kind,options):
                    if pool.calls>=root_limit:break
                    lineage=f'gate-{i}/kind-{kind}';pool.propose(f'{lineage}/{taps}',lineage,lambda:append_native(d,mat,kind,128))
            except (ValueError,RuntimeError,np.linalg.LinAlgError) as e:pool.rows.append(dict(label=f'root-{i}-{kind}',error=str(e)[:180]))
    if not pool.survivors:raise RuntimeError('no valid cold-start roots')
    if not evidence_routing:pitch=pitch_evidence(x,pool.t)
    room=bool(pitch is not None and room_evidence(x,pool.t))
    if room:
        # Pitch-plus-room starts compete with the same existing root survivors.
        # These generic settings are not retrieved fitted presets.
        for formant in (0.,float(pitch['semitones']*.5)):
            for wet in (.65,.9):
                if pool.calls>=pool.budget-3:break
                d=pitch_room_start(neutral(False),pitch['semitones'],formant,wet);pcm=pool.render(encode(d));lineage='pitch-room/'+str(formant)+'/'+str(wet)
                pool.propose(lineage+'/spectrum',lineage,lambda:append_native(d,spectrum(pcm,pool.t,1.,10.)))
        def room_curve(q):
            if not q.lineage.startswith('pitch-room/'):return
            d=decode(q.raw);g=d['globals']['outputDb'];ms=25.
            pool.propose(q.label+'+room-curve',q.lineage,lambda:append_correction(d,curve_node(*fit_window_curve(q.pcm,pool.t,g,ms),ms)))
        pool.round('pitch-room-curve',room_curve)
    if pitch is not None and not (evidence_routing and room):
        # Strong paired pitch evidence opens a new lineage inside the same tournament.
        # Use spectral transfer first: phase mismatch in a shifted voice is expected.
        for formant in (0.,float(pitch['semitones']*.5)):
            if pool.calls>=pool.budget-3:break
            d=pitch_start(neutral(False),pitch['semitones'],formant);pcm=pool.render(encode(d));lineage='pitch/'+str(formant)
            pool.propose(lineage+'/spectrum',lineage,lambda:append_native(d,spectrum(pcm,pool.t,1.,10.)))
            for _,_,_,mat in roots.fit(pcm,0,[(1025,.03,.4)]):
                if pool.calls>=pool.budget-2:break
                pool.propose(lineage+'/coherent',lineage,lambda:append_native(d,mat,0,128))
    if r1_structural_evidence:_structural(pool)
    if r1_formant_evidence:_formant(pool)
    if r1_physical_coordinates:_physical(pool)
    if evidence_routing and room:
        pool.budget=max_renders
        _character(pool)
        _refine(pool,True)
    else:
        _refine(pool,True);pool.budget=max_renders;_character(pool)
    if experimental_joint or (evidence_routing and wants_joint(pool.survivors[0].metrics)):_joint(pool)
    if evidence_routing:_gate(pool,threshold_only=experimental_root)
    if experimental_root:_root_coordinates(pool)
    _extension(pool);raw,r=pool.finish();r.update(scope='neutral-start training-only tournament',pitch_evidence=pitch,room_evidence=room,experimental_joint=bool(experimental_joint),evidence_routing=bool(evidence_routing),experimental_root=bool(experimental_root),r1_fast_spectral=bool(r1_fast_spectral),r1_state_balanced=bool(r1_state_balanced),r1_phrase_balanced=bool(r1_phrase_balanced),r1_physical_coordinates=bool(r1_physical_coordinates),r1_formant_evidence=bool(r1_formant_evidence),r1_structural_evidence=bool(r1_structural_evidence),target_fft_cache_hits=roots.fft_hits,fft_count=roots.fft_count,elapsed_s=time.perf_counter()-start);return raw,r

def refine(raw,target,render_train,features,score,window,*,max_renders=14,experimental_joint=False,evidence_routing=False,experimental_root=False,r1_fast_spectral=False,r1_state_balanced=False,r1_phrase_balanced=False,r1_physical_coordinates=False,r1_formant_evidence=False,r1_structural_evidence=False):
    """Separate benchmark refinement using the same tournament and proposals."""
    start=time.perf_counter();decode(raw);pool=Tournament(target,render_train,features,score,window,max_renders);pool.r1_fast_spectral=bool(r1_fast_spectral);pool.r1_state_balanced=bool(r1_state_balanced);pool.r1_phrase_balanced=bool(r1_phrase_balanced);pool.offer('locked',raw,'benchmark')
    if r1_structural_evidence:_structural(pool)
    if r1_formant_evidence:_formant(pool)
    if r1_physical_coordinates:_physical(pool)
    _character(pool);_refine(pool)
    if experimental_joint or (evidence_routing and wants_joint(pool.survivors[0].metrics)):_joint(pool)
    if evidence_routing:_gate(pool,threshold_only=experimental_root)
    if experimental_root:_root_coordinates(pool)
    _extension(pool);out,r=pool.finish();r.update(scope='locked-preset training-only refinement',experimental_joint=bool(experimental_joint),evidence_routing=bool(evidence_routing),experimental_root=bool(experimental_root),r1_fast_spectral=bool(r1_fast_spectral),r1_state_balanced=bool(r1_state_balanced),r1_phrase_balanced=bool(r1_phrase_balanced),r1_physical_coordinates=bool(r1_physical_coordinates),r1_formant_evidence=bool(r1_formant_evidence),r1_structural_evidence=bool(r1_structural_evidence),elapsed_s=time.perf_counter()-start);return out,r
