"""Run the native R1 workflow on explicitly designated training audio only."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import numpy as np
import soundfile as sf
from unified_workflow import match, RATE


def read_audio(path):
    x,rate=sf.read(path,always_2d=True,dtype='float32')
    if rate!=RATE or x.shape[1] not in (1,2):raise ValueError('expected 44.1 kHz mono or stereo WAV')
    return np.broadcast_to(x,(len(x),2)).copy()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('reference',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--kind',choices=['paired','style','song'],required=True)
    p.add_argument('--renderer',type=Path,required=True);p.add_argument('--renderer-sha256',required=True)
    p.add_argument('--extra-source',type=Path,action='append',default=[],help='Additional unpaired training take (up to three)');p.add_argument('--physical-coordinates',action='store_true',help='Experimental native nonlinear and modulation coordinate proposals');p.add_argument('--phrase-balanced',action='store_true',help='Experimental paired phrase-balanced native proposal');p.add_argument('--same-take',action='store_true');p.add_argument('--locked',type=Path)
    p.add_argument('--role',choices=['all_vocals','lead','doubles','harmonies','adlibs'],default='all_vocals')
    p.add_argument('--song-window',nargs=2,type=float,metavar=('START_SEC','END_SEC'))
    p.add_argument('--separator-exe',type=Path);p.add_argument('--separator-sha256');p.add_argument('--separator-mode',choices=['classical','tiny'],default='classical');p.add_argument('--instrumental-context',type=Path);p.add_argument('--adaptive-context',action='store_true',help='Experimental context dictionary; requires instrumental context');p.add_argument('--budget',type=int,default=16);p.add_argument('--bpm',type=float,default=120.)
    p.add_argument('--role-reference',nargs=2,action='append',default=[],metavar=('ROLE','ISOLATED_WAV'),help='Optional separate labelled vocal reference for guided role estimates')
    p.add_argument('--spatial-guidance',action='store_true',help='Experimental reference-assisted stereo role filtering')
    p.add_argument('--formant-evidence',action='store_true',help='Experimental paired native formant proposals')
    p.add_argument('--covariance-guidance',action='store_true',help='Experimental joint spectral/spatial role-reference analysis')
    p.add_argument('--role-noise-context',type=Path,help='Separate confirmed instrumental-only WAV for experimental covariance nuisance evidence')
    p.add_argument('--structural-evidence',action='store_true',help='Experimental native structural ablations and pitch/room order proposals')
    a=p.parse_args();receipt_path=a.output.with_suffix(a.output.suffix+'.json')
    if a.output.exists() or receipt_path.exists():raise FileExistsError('refusing to overwrite output or receipt')
    renderer=a.renderer.resolve()
    with renderer.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
    if actual!=a.renderer_sha256:raise ValueError('renderer hash mismatch')
    if not 20<=a.bpm<=400:raise ValueError('invalid tempo')
    if a.adaptive_context and (a.kind!='song' or not a.instrumental_context):p.error('adaptive context requires song and instrumental context')
    if a.separator_exe and (a.kind!='song' or not a.separator_sha256 or a.instrumental_context):p.error('separator executable requires song, SHA-256 and no competing context backend')
    if a.separator_sha256 and not a.separator_exe:p.error('separator hash requires executable')
    if a.role_noise_context and (a.kind!='song' or not a.covariance_guidance or not a.separator_exe or not a.role_reference):p.error('role noise context requires song, covariance guidance, role references and a pinned separator')
    vocal_backend=None
    if a.separator_exe:
        from separator_backend import estimate_native
        vocal_backend=lambda x,r:estimate_native(x,r,a.separator_exe,a.separator_sha256,mode=a.separator_mode)
    if len({k for k,_ in a.role_reference})!=len(a.role_reference):p.error("duplicate role reference")
    if a.role_reference and a.kind!="song":p.error("role references require song mode")
    role_references={k:read_audio(Path(v)) for k,v in a.role_reference} or None
    source,reference=read_audio(a.source),read_audio(a.reference)
    if len(source)>30*RATE or (a.kind!='song' and len(reference)>30*RATE):raise ValueError('provide designated training-only excerpts, max 30s')
    with tempfile.TemporaryDirectory(prefix='skell-match-') as d:
        d=Path(d);pkg=d/'trial.skellpreset';inp=d/'source.wav';out=d/'render.wav'
        def render(raw,x):
            pkg.write_bytes(raw);sf.write(inp,x,RATE,subtype='FLOAT');out.unlink(missing_ok=True)
            r=subprocess.run([str(renderer),'--preview-preset',str(pkg),str(inp),str(out),'0',str(a.bpm)],capture_output=True,text=True,timeout=120)
            if r.returncode or not out.is_file():raise RuntimeError('native renderer failed: '+(r.stderr+r.stdout)[-500:])
            y=read_audio(out)
            if y.shape!=x.shape:raise ValueError('native output geometry mismatch')
            return y
        raw,receipt=match(source,reference,render,kind=a.kind,same_take=a.same_take,locked=a.locked.read_bytes() if a.locked else None,
                          max_renders=a.budget,role=a.role,song_window=tuple(round(v*RATE) for v in a.song_window) if a.song_window else None,
                          instrumental_context=read_audio(a.instrumental_context) if a.instrumental_context else None,extra_sources=tuple(read_audio(v) for v in a.extra_source),adaptive_context=a.adaptive_context,vocal_backend=vocal_backend,phrase_balanced=a.phrase_balanced,physical_coordinates=a.physical_coordinates,role_references=role_references,spatial_guidance=a.spatial_guidance,formant_evidence=a.formant_evidence,covariance_guidance=a.covariance_guidance,structural_evidence=a.structural_evidence,role_noise_context=read_audio(a.role_noise_context) if a.role_noise_context else None)
    receipt.update(separator_sha256=a.separator_sha256,separator_mode=a.separator_mode if a.separator_exe else None,renderer_sha256=actual,selected_sha256=hashlib.sha256(raw).hexdigest(),promotion=False)
    # Both files are created exclusively; no state in the existing bank is changed.
    with a.output.open('xb') as f:f.write(raw)
    with receipt_path.open('x') as f:json.dump(receipt,f,indent=2,allow_nan=False)


if __name__=='__main__':main()
