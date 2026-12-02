"""Opt-in native fine-alignment diagnostic; never alters audio or proves identity."""
from dataclasses import dataclass
from pathlib import Path
import subprocess
import numpy as np


@dataclass(frozen=True)
class FineAlignment:
    offset_samples: float
    accepted_windows: int
    spread_samples: float
    valid: bool


def fine_alignment(source, candidate, sample_rate: int, coarse_offset_samples: int, *, executable, method: str = 'gcc_phat') -> FineAlignment:
    """Refine a known coarse alignment within +/- 63 samples using independent windows.

    Positive offset means candidate content is later. Stereo is downmixed for this
    diagnostic only; ambiguous, silent, antiphase or inconsistent windows abstain.
    Caller chooses an explicitly built native executable; no auto-download or writes.
    The optional refined method uses fixed-overlap waveform correlation instead
    of GCC-PHAT; both retain the multi-window consensus and abstention policy.
    """
    if method not in ('gcc_phat', 'refined'):
        raise ValueError('invalid alignment method')
    if type(sample_rate) is not int or not 8000 <= sample_rate <= 192000:
        raise ValueError('invalid sample rate')
    if type(coarse_offset_samples) is not int or abs(coarse_offset_samples)>10*sample_rate:
        raise ValueError('invalid coarse offset')
    signals=[]
    for signal in (source,candidate):
        x=np.asarray(signal,dtype=np.float64)
        if x.ndim!=2 or x.shape[1] not in (1,2) or not np.isfinite(x).all():
            raise ValueError('invalid audio')
        signals.append(x.mean(axis=1))
    a,b=signals
    ia=max(0,-coarse_offset_samples);ib=max(0,coarse_offset_samples)
    length=min(len(a)-ia,len(b)-ib)
    if length<8192:return FineAlignment(float(coarse_offset_samples),0,0.,False)
    count=min(12,length//1024)
    starts=np.linspace(0,length-1024,count,dtype=int)
    rows=[]
    for i in starts:
        pair=np.column_stack((a[ia+i:ia+i+1024],b[ib+i:ib+i+1024]))
        rms=np.sqrt(np.mean(pair**2,axis=0))
        if not np.isfinite(rms).all() or np.min(rms)<1e-7:continue
        rows.append((pair/rms).astype(np.float32))
    if len(rows)<5:return FineAlignment(float(coarse_offset_samples),0,0.,False)
    exe=Path(executable).expanduser().resolve(strict=True)
    command=[str(exe)] + (['--refined'] if method == 'refined' else [])
    peak_floor, margin_floor = (.65, .06) if method == 'refined' else (.15, .08)
    result=subprocess.run(command,input=np.stack(rows).tobytes(),capture_output=True,check=True,timeout=15)
    lines=result.stdout.decode('ascii').splitlines()
    if len(lines)!=len(rows):raise ValueError('invalid native probe output')
    lags=[]
    for line in lines:
        fields=line.split()
        if len(fields)!=4 or fields[0] not in ('0','1'):raise ValueError('invalid native probe output')
        lag,peak,margin=map(float,fields[1:])
        if not np.isfinite([lag,peak,margin]).all() or abs(lag)>64.5:raise ValueError('invalid native probe values')
        if fields[0]=='1' and peak>peak_floor and margin>margin_floor:lags.append(lag)
    if len(lags)<5:return FineAlignment(float(coarse_offset_samples),len(lags),0.,False)
    center=float(np.median(lags));inliers=np.asarray(lags)[np.abs(np.asarray(lags)-center)<=.5]
    spread=float(np.ptp(inliers)) if len(inliers) else 0.
    if len(inliers)<5 or len(inliers)<.75*len(rows):return FineAlignment(float(coarse_offset_samples),len(inliers),spread,False)
    return FineAlignment(coarse_offset_samples+float(np.median(inliers)),len(inliers),spread,True)
