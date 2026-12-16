"""Estimate relative spectral-envelope dilation from aligned voiced frames.
Evidence proposes native formant controls; it does not render or identify a singer.
"""
import copy
import numpy as np
from scipy import signal, ndimage
from pitch_evidence import _track, RATE


def formant_evidence(candidate, reference):
    x,t=(np.asarray(v) for v in (candidate,reference))
    if x.shape!=t.shape or x.ndim!=2 or x.shape[1]!=2 or not 2*RATE<=len(x)<=30*RATE or any(np.iscomplexobj(v) or not np.isfinite(v).all() for v in (x,t)):
        raise ValueError('aligned finite stereo training audio required')
    a,b=_track(x),_track(t); mask=np.isfinite(a)&np.isfinite(b)
    mask &= abs(12*np.log2(np.where(mask,b/a,1)))<.75
    if mask.sum()<16:return None
    # _track centers at 2048 + 880*i in original sample coordinates.
    ix=np.flatnonzero(mask);centers=2048+880*ix; valid=centers+1024<=len(x);centers=centers[valid]
    if len(centers)<16:return None
    fr=2048; grid=np.fft.rfftfreq(fr,1/RATE); f=np.geomspace(500,3500,80)
    def envelopes(v):
        y=v.mean(1); frames=y[centers[:,None]+np.arange(-1024,1024)]*np.hanning(fr)
        spec=20*np.log10(np.maximum(abs(np.fft.rfft(frames)),1e-8))
        # Smooth over adjacent harmonics and discard broad spectral tilt.
        sm=ndimage.gaussian_filter1d(spec,5.,axis=1)
        return sm
    sx,st=envelopes(x),envelopes(t)
    def sampled(s, freq):
        z=np.array([np.interp(freq,grid,row) for row in s]);return z-ndimage.gaussian_filter1d(z,12.,axis=1)
    ref=sampled(st,f);shifts=np.arange(-4.,4.01,.5); losses=[]
    for shift in shifts:
        v=sampled(sx,f*2**(-shift/12));err=np.mean(abs(v-ref),axis=1)
        losses.append([float(np.median(q)) for q in np.array_split(err,2)])
    L=np.array(losses);j=int(np.argmin(L.mean(1)));zero=int(np.where(shifts==0)[0][0]);base=L[zero];best=L[j]
    if j==zero or np.any(best>=base*.99):return None
    return dict(semitones=float(shifts[j]),frames=len(centers),baseline=base.tolist(),fit=best.tolist())


def variants(doc,evidence):
    if evidence is None:return
    delta=float(evidence['semitones'])
    if not np.isfinite(delta) or not .5<=abs(delta)<=4:raise ValueError('invalid envelope shift')
    for i,s in enumerate(doc['chain']):
        if not s['enabled'] or s['type']!=30 or s['wet']!=1 or len(s['params'])!=16:continue
        p=float(s['params'][1])
        if not 0<=p<=1:continue
        # Test both orientations because spectral dilation is only evidence,
        # not a calibrated physical mapping of the native formant parameter.
        for amount in (delta,delta*.5,-delta):
            d=copy.deepcopy(doc);q=float(np.clip(p+amount/24,0,1))
            if q==p:continue
            d['chain'][i]['params'][1]=q
            yield f'formant-{i}-{amount:+g}',d
