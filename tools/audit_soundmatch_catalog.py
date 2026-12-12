"""Audit a complete offline listening export against its private master catalog.

Verifies lossless payload identities, original crops, rejected-audio ancestry,
approved-history retention and safe playback gains. Coverage is not sonic parity.
"""
import argparse
import base64
import copy
import hashlib
import io
import json
from pathlib import Path
import math
import numpy as np
import pyloudnorm
import soundfile as sf
from scipy.signal import resample_poly
from skell_sound_match.wav_only.master_catalog import load,coverage,verify_listening_audio


def audit(catalog_path,html_path):
    catalog=load(catalog_path);text=Path(html_path).read_text(encoding='utf8');marker='<script id="payload" type="application/json">'
    data=json.loads(text.split(marker,1)[1].split('</script>',1)[0]);raws={}
    for h,a in data['assets'].items():
        raw=base64.b64decode(a['data'],validate=True)
        if hashlib.sha256(raw).hexdigest()!=h:raise ValueError('Embedded audio identity differs')
        info=sf.info(io.BytesIO(raw))
        if info.format not in ('WAV','FLAC','WAVEX'):raise ValueError('Lossless audio required')
        if not all(math.isfinite(a[k])for k in ('peak_db','lufs')):raise ValueError('Nonfinite playback metadata')
        samples,rate=sf.read(io.BytesIO(raw),always_2d=True)
        measured_peak=float(20*np.log10(max(float(np.max(abs(resample_poly(samples,4,1,axis=0)))),1e-15)))
        measured_lufs=float(pyloudnorm.Meter(rate).integrated_loudness(samples))
        if abs(measured_peak-a['peak_db'])>1e-5 or abs(measured_lufs-a['lufs'])>1e-5:raise ValueError('Playback peak or loudness metadata differs from decoded audio')
        raws[h]=raw
    groups=copy.deepcopy(data['groups'])
    for g in groups:
        if sum(t['role']=='Reference'for t in g['tracks'])!=1:raise ValueError('Missing reference')
        for t in g['tracks']:
            a=data['assets'][t['sha256']]
            if not math.isfinite(g['target'])or a['peak_db']+g['target']-a['lufs']>-1+1e-6:raise ValueError('Unsafe playback gain')
            t['path']=io.BytesIO(raws[t['sha256']])
    result=coverage(catalog,groups)
    if data.get('catalog',{}).get('catalog_sha256')!=result['catalog_sha256']:raise ValueError('Lab names a different catalog revision; use its frozen snapshot')
    verify_listening_audio(catalog,groups)
    return dict(groups=len(groups),payloads=len(raws),required=result['required'],covered=result['covered'],missing_stages=result['missing_assets'],missing_checkpoints=len(result['missing_checkpoints']),catalog_sha256=result['catalog_sha256'],html_sha256=hashlib.sha256(Path(html_path).read_bytes()).hexdigest(),decoded_peaks_and_loudness_verified=True,scope='available-catalog coverage and signal identity; not perceptual approval')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('html',type=Path);p.add_argument('--report',type=Path);a=p.parse_args();result=audit(a.catalog,a.html)
    if a.report:
        with a.report.open('x',encoding='utf8')as f:json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
