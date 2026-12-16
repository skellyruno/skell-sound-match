"""Adapter to Skell Separator's existing 48 kHz offline C++ renderer contract.

Use a caller-supplied pinned executable built from skell-separator-vst's
render_classical.cpp or render_tiny.cpp. No model is bundled or downloaded.
The returned vocal estimate includes Voice + Voice Reverb, not Ambience.
"""
import hashlib
from pathlib import Path
import subprocess
import tempfile
import numpy as np
from scipy import signal
from reference_preparation import audio,RATE


def estimate_native(mix,rate,executable,expected_sha256,*,mode='classical',strength=.65):
    x=audio(mix)
    if rate!=RATE or len(x)>30*RATE or mode not in ('classical','tiny') or not np.isfinite(strength) or not 0<=strength<=1:
        raise ValueError('invalid separator input')
    exe=Path(executable).resolve()
    with exe.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
    if actual!=expected_sha256:raise ValueError('separator executable hash mismatch')
    # Up/downsampling uses exact rational factors and an explicit length contract.
    src=signal.resample_poly(x,160,147,axis=0).astype('<f4')
    latency=1024 if mode=='classical' else 2880
    padded=np.pad(src,((0,latency),(0,0))) if mode=='classical' else src
    with tempfile.TemporaryDirectory(prefix='skell-separator-') as folder:
        p=Path(folder);inp=p/'input.f32';paths=[p/(k+'.f32') for k in ('voice','ambience','reverb')]
        inp.write_bytes(np.ascontiguousarray(padded,dtype='<f4').tobytes())
        args=[str(exe),str(inp),*map(str,paths)]
        if mode=='tiny':args.append(str(strength))
        result=subprocess.run(args,capture_output=True,text=True,timeout=120)
        if result.returncode:raise RuntimeError('separator renderer failed: '+(result.stdout+result.stderr)[-500:])
        stems=[]
        for f in paths:
            if not f.is_file() or f.stat().st_size!=8*(len(src)+latency):raise ValueError('unexpected separator output geometry')
            a=np.fromfile(f,dtype='<f4').reshape(-1,2)[latency:latency+len(src)]
            if not np.isfinite(a).all():raise ValueError('nonfinite separator output')
            stems.append(a)
        if np.max(abs(sum(stems)-src))>max(2e-5,float(np.max(abs(src)))*2e-5):
            raise ValueError('separator reconstruction failed')
        y=signal.resample_poly(stems[0]+stems[2],147,160,axis=0)[:len(x)]
        if y.shape!=x.shape:raise ValueError('separator resampling geometry mismatch')
        return audio(y)
