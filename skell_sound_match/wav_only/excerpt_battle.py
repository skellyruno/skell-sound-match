"""Offline blind comparison of exact lossless excerpts, including single trials."""
import base64
import hashlib
import io
import json
from pathlib import Path
import numpy as np
import pyloudnorm
import soundfile
from scipy.signal import resample_poly


def build(output, groups, *, round_name="R123", catalog=None):
    """Each track has a path, a required SHA-256 and a playback role."""
    from .master_catalog import coverage,load,verify_listening_audio
    authority=next((p/'private_workspace/master_catalog/catalog.json' for p in Path(output).resolve().parents if (p/'private_workspace/master_catalog/catalog.json').exists()),None)
    if authority is None and Path('private_workspace/master_catalog/catalog.json').exists():authority=Path('private_workspace/master_catalog/catalog.json')
    if catalog is None and authority is not None:catalog=load(authority)
    catalog_report=coverage(catalog,groups) if catalog is not None else None
    if catalog is not None:verify_listening_audio(catalog,groups)
    assets, rows = {}, []
    for group in groups:
        tracks = []
        letters = []
        for track in group["tracks"]:
            raw = Path(track["path"]).read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            if sha != track["sha256"]:
                raise ValueError("Listening clip identity mismatch")
            if sha not in assets:
                info = soundfile.info(io.BytesIO(raw))
                if info.format not in ("WAV", "FLAC", "WAVEX"):
                    raise ValueError("Expected lossless PCM or FLAC")
                x, sr = soundfile.read(io.BytesIO(raw), always_2d=True)
                loudness = pyloudnorm.Meter(sr).integrated_loudness(x)
                peak = float(np.max(abs(resample_poly(x, 4, 1, axis=0))))
                if not np.isfinite(loudness) or not np.isfinite(peak) or peak <= 0:
                    raise ValueError("Invalid listening clip")
                assets[sha] = dict(data=base64.b64encode(raw).decode("ascii"),
                                   lufs=float(loudness), peak_db=20*np.log10(peak))
            role = track["role"]
            if role not in ("Dry", "Reference"):
                letters.append(role)
            tracks.append(dict(role=role, sha256=sha, identity=track["identity"]))
        roles = [t["role"] for t in tracks]
        if (roles.count("Reference") != 1 or len(set(roles)) != len(roles)
                or letters != list("ABC"[:len(letters)]) or len(letters) > 3):
            raise ValueError("Invalid roles in battle")
        # A fixed safety trim in a recipe should not make the entire group quiet.
        # One shared loudness target may raise or lower playback gain, bounded
        # by the measured peak headroom of every track in the comparison.
        target = min(-18., min(assets[t["sha256"]]["lufs"]
                               - assets[t["sha256"]]["peak_db"] - 1.
                               for t in tracks))
        rows.append(dict(title=group["title"], note=group["note"], tracks=tracks, target=target,
                         family=group.get('family',''),stage=group.get('stage',''),category=group.get('category','unresolved'),catalog_stage_ids=group.get('catalog_stage_ids',[]),pairing=group.get('pairing',{}),
                         reviewable=group.get("reviewable", True)))
    session = hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
    payload = json.dumps(dict(round=round_name,session=session,groups=rows,assets=assets,catalog=catalog_report),allow_nan=False).replace("<","\\u003c")
    with Path(output).open("x",encoding="utf-8") as f:
        f.write(PAGE.replace("/*DATA*/",payload))
    return session


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Skell Sound Match · R123</title><style>body{font:17px system-ui;background:#17181a;color:#f7f7f7;max-width:48rem;margin:4vh auto;padding:1rem}button,select,textarea,input{font:inherit;padding:.45rem;margin:.25rem}button[aria-pressed=true]{background:#edff86}textarea{width:90%}#pos{width:80%}</style>
<h1>Skell Sound Match · R123</h1><select id="group" aria-label="Comparison"></select><p id="note"></p><div id="tracks"></div>
<p id="coverage"></p><label>Search <input id="search" type="search"></label><label>Family <select id="family"></select></label><label>Stage <select id="stage"></select></label><label>Status <select id="category"></select></label>
<button id="pause">Pause / resume</button><button id="reset">Reset</button><label><input id="match" type="checkbox" checked>Match loudness</label>
<p><input id="pos" type="range" min="0" max="10" step=".01" value="0" aria-label="Playback position"><output id="time">0.00 s</output></p>
<label>Closest to reference <select id="vote"></select></label><p><textarea id="notes" aria-label="Listening notes" placeholder="Listening notes"></textarea></p><button id="export">Export feedback</button><p id="status" role="status"></p>
<script id="payload" type="application/json">/*DATA*/</script><script>
const lab=JSON.parse(document.getElementById('payload').textContent), el=id=>document.getElementById(id);
document.title='Skell Sound Match · '+lab.round;document.querySelector('h1').textContent=document.title; const key='skell-'+lab.round+'-'+lab.session;let votes={};try{votes=JSON.parse(localStorage.getItem(key)||'{}')}catch{}
let index=0, ctx, node, gain, track=null, buffer=null, offset=0, started=0, epoch=0;const cache=new Map();
const group=()=>lab.groups[index], position=()=>node?Math.min(buffer.duration,offset+ctx.currentTime-started):offset;
function halt(){offset=position();++epoch;if(node){node.onended=null;node.stop();node.disconnect();node=null}}
function level(){if(!track||!gain)return;const asset=lab.assets[track.sha256];gain.gain.value=10**((el('match').checked?group().target-asset.lufs:Math.min(0,-1-asset.peak_db))/20)}
async function start(t, at){halt();const id=epoch;try{ctx??=new AudioContext();await ctx.resume();if(id!==epoch)return;
if(!gain){gain=ctx.createGain();gain.connect(ctx.destination)}let b=cache.get(t.sha256);
if(!b){const data=Uint8Array.from(atob(lab.assets[t.sha256].data),c=>c.charCodeAt(0));b=await ctx.decodeAudioData(data.buffer);if(id!==epoch)return;cache.set(t.sha256,b)}
buffer=b;track=t;offset=Math.min(at,Math.max(0,b.duration-.001));el('pos').max=b.duration;level();node=ctx.createBufferSource();node.buffer=b;node.connect(gain);started=ctx.currentTime;node.start(0,offset);node.onended=()=>{if(epoch===id){node.disconnect();node=null;offset=0}};for(const btn of el('tracks').children)btn.setAttribute('aria-pressed',String(btn.textContent===t.role));el('status').textContent=''}catch(e){if(id===epoch)el('status').textContent='Playback failed: '+e.message}}
function option(select,value,label){const o=new Option(label,value);select.add(o)}
function show(){halt();offset=0;track=null;buffer=null;cache.clear();const g=group();el('note').textContent=g.note;el('tracks').replaceChildren();el('vote').replaceChildren();option(el('vote'),'','No vote');
for(const t of g.tracks){const b=document.createElement('button');b.textContent=t.role;b.onclick=()=>start(t,position());el('tracks').append(b);if(!['Dry','Reference'].includes(t.role))option(el('vote'),t.role,t.role)}
if(el('vote').length>1)option(el('vote'),'none','None sound close');el('vote').disabled=!g.reviewable||el('vote').length===1;el('vote').value=votes[index]?.preferred||'';el('notes').value=votes[index]?.notes||'';el('status').textContent=''}
function save(){votes[index]={preferred:el('vote').value,notes:el('notes').value};try{localStorage.setItem(key,JSON.stringify(votes))}catch{}}
for(const k of ['family','stage','category']){option(el(k),'','All');[...new Set(lab.groups.map(g=>g[k]||'unspecified'))].sort().forEach(v=>option(el(k),v,v));el(k).onchange=filter}
el('coverage').textContent=lab.catalog?'Catalog coverage: '+lab.catalog.covered+'/'+lab.catalog.required+' available stages; '+lab.catalog.missing_assets.length+' missing stage entries; '+(lab.catalog.missing_checkpoints||[]).length+' missing historical checkpoints; '+(lab.catalog.approved_presets||[]).length+' owner-approved presets. '+(lab.catalog.missing_assets.length?'Missing: '+lab.catalog.missing_assets.join(', '):''):'Legacy lab: master catalog not attached';
function filter(){const normalize=s=>s.toLowerCase().replace(/[_-]/g,' ');const query=normalize(el('search').value);const indices=[];el('group').replaceChildren();lab.groups.forEach((g,i)=>{if(normalize(g.title+' '+g.note+' '+(g.family||'')+' '+(g.stage||'')).includes(query)&&['family','stage','category'].every(k=>!el(k).value||(g[k]||'unspecified')===el(k).value)){option(el('group'),i,g.title);indices.push(i)}});if(indices.length){index=indices.includes(index)?index:indices[0];el('group').value=index;show()}else{halt();track=null;buffer=null;el('tracks').replaceChildren();el('vote').disabled=true;el('note').textContent='No comparisons match these filters.'}}
el('search').oninput=filter;filter();el('group').onchange=()=>{index=Number(el('group').value);show()};
el('pause').onclick=()=>{if(node)halt();else if(track)start(track,offset)};el('reset').onclick=()=>{halt();offset=0};
el('match').onchange=level;el('pos').oninput=()=>{const at=Number(el('pos').value);if(node)start(track,at);else offset=at};
el('vote').onchange=el('notes').oninput=save;el('export').onclick=()=>{save();const results=lab.groups.map((g,i)=>({title:g.title,tracks:g.tracks,catalog_stage_ids:g.catalog_stage_ids,pairing:g.pairing,family:g.family,stage:g.stage,category:g.category,reviewable:g.reviewable,...(votes[i]||{preferred:'',notes:''})}));
const url=URL.createObjectURL(new Blob([JSON.stringify({round:lab.round,session:lab.session,catalog_sha256:lab.catalog?.catalog_sha256,results},null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='SKELL_'+lab.round+'_FEEDBACK.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000)};
setInterval(()=>{const p=position();el('pos').value=p;el('time').textContent=p.toFixed(2)+' s'},100);show();</script></html>"""
