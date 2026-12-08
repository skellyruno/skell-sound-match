"""Generate bounded, native-only package variants from an immutable preset bank.

No audio synthesis, scoring, recipe conversion, or production publication.
Use score_native_packages.py with an independently verified processor renderer.
"""
from __future__ import annotations
import argparse
import base64
import copy
import hashlib
import io
import json
import math
from pathlib import Path
import re
import tempfile
import zipfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(doc):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        z.writestr(zipfile.ZipInfo('preset.json', (2026, 12, 7, 0, 0, 0)),
                   json.dumps(doc, separators=(',', ':'), allow_nan=False),
                   compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return b.getvalue()


def decode(raw):
    if len(raw) > 8_000_000:
        raise ValueError('Oversized preset')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.namelist() != ['preset.json'] or z.getinfo('preset.json').file_size > 8_000_000:
            raise ValueError('Unexpected archive contents')
        d = json.loads(z.read('preset.json'))
    slots = d.get('chain', [])
    if d.get('schemaVersion') != 2 or len(slots) != 16 or [s.get('slotId') for s in slots] != list(range(16)):
        raise ValueError('Invalid rack identities')
    if any(type(s.get('type')) is not int or not 0 <= s['type'] < 60 or s['type'] in (12, 58) for s in slots):
        raise ValueError('Only native rack packages are eligible')
    if d.get('originalFlMixer') or any(s.get(k) for s in slots for k in ('hostBundle', 'hostClass', 'hostState', 'originalFLState', 'originalFLId')):
        raise ValueError('External/original-FL state is not eligible')
    return d


def number(v, lo, hi):
    if type(v) not in (float, int) or not math.isfinite(v) or not lo <= v <= hi:
        raise ValueError('Parameter outside declared bounds')
    return float(v)


def variants(raw):
    """Fixed grid, frozen before any evaluation. Never change topology or identity."""
    original = decode(raw)
    results = [('baseline', raw)]
    seen = {sha(raw)}
    def add(label, edits):
        d = copy.deepcopy(original)
        changed = False
        for path, delta, lo, hi in edits:
            obj = d
            for k in path[:-1]:
                obj = obj[k]
            old = number(obj[path[-1]], lo, hi)
            new = min(hi, max(lo, round(old + delta, 6)))
            if abs(new-old) > 1e-6:
                obj[path[-1]] = new
                changed = True
        if changed:
            data = encode(d)
            h = sha(data)
            if h not in seen:
                results.append((label, data))
                seen.add(h)
    # PresetPackage.cpp validates both global gains at +/-24 dB.
    for sign in (-1, 1):
        a = ('globals', 'inputDb'), sign*1.5, -24, 24
        b = ('globals', 'outputDb'), -sign*1.5, -24, 24
        add(f'drive-{sign:+d}', [a])
        add(f'trim-{sign:+d}', [b])
        add(f'compensated-drive-{sign:+d}', [a, b])
    # Processor mapping for module 2: threshold, ratio, attack, release, makeup.
    # Tune at most the first two compressors, never alter type, routing or bypass.
    compressors = [s for s in original['chain'] if s.get('enabled') is True and s['type'] == 2][:2]
    for s in compressors:
        i = s['slotId']
        for k, step, name in [(0, .035714, 'threshold'), (1, .03, 'ratio'), (2, .04, 'attack'), (3, .04, 'release'), (4, .04, 'makeup')]:
            for sign in (-1, 1):
                add(f'slot-{i}-{name}-{sign:+d}', [(('chain', i, 'params', k), sign*step, 0, 1)])
    # Wet returns are existing native rack controls, not new effects.
    for s in original['chain']:
        if s.get('enabled') is True and s['type'] in (6, 7, 10, 16, 18, 20, 21, 24, 25, 38, 47, 49, 50, 51, 52, 57):
            i = s['slotId']
            for sign in (-1, 1):
                add(f'slot-{i}-wet-{sign:+d}', [(('chain', i, 'wet'), sign*.05, 0, 1)])
    # Existing module 59 p0/p4 are input/output trim controls in NativeMatchedVocalDSP.cpp.
    for s in original['chain']:
        if s.get('enabled') is True and s['type'] == 59:
            i = s['slotId']
            for k, step, name in [(0, .04, 'input'), (4, .06, 'output')]:
                for sign in (-1, 1):
                    add(f'slot-{i}-{name}-{sign:+d}', [(('chain', i, 'params', k), sign*step, 0, 1)])
    return results


def stage(bank_path, output):
    """Verify every bank payload before staging; originals remain byte-identical."""
    bank_raw = Path(bank_path).read_bytes()
    if len(bank_raw) > 16_000_000:
        raise ValueError('Oversized bank')
    bank = json.loads(bank_raw)
    rows = bank['entries']
    if not 1 <= len(rows) <= 256:
        raise ValueError('Unexpected bank size')
    ids = set()
    all_rows = []
    for row in rows:
        key = row['id']
        if not re.fullmatch('[a-z0-9_-]{1,64}', key) or key in ids:
            raise ValueError('Unsafe/duplicate bank identity')
        ids.add(key)
        raw = base64.b64decode(row['payload'], validate=True)
        if sha(raw) != row['sha256']:
            raise ValueError('Bank payload hash mismatch')
        all_rows.append((key, row['title'], variants(raw)))
    out = Path(output).resolve()
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix='preset-sweep-') as tmp:
        dest = Path(tmp)/'stage'
        dest.mkdir()
        ledger = dict(schema='skell.native-preset-sweep.v1', generation=bank['generation'],
                      bank_sha256=sha(bank_raw), targets=[])
        for key, title, candidates in all_rows:
            (dest/key).mkdir()
            record = dict(id=key, title=title, baseline_sha256=sha(candidates[0][1]),
                          status='awaiting_verified_renderer_and_pair', candidates=[])
            for index, (label, raw) in enumerate(candidates):
                path = f'{key}/{index:03d}.skellpreset'
                (dest/path).write_bytes(raw)
                record['candidates'].append(dict(path=path, sha256=sha(raw), label=label))
            ledger['targets'].append(record)
        (dest/'ledger.json').write_text(json.dumps(ledger, indent=2, allow_nan=False)+'\n')
        dest.rename(out)
    return ledger


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('bank', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    result = stage(a.bank, a.output)
    print(f"Staged {len(result['targets'])} baselines and {sum(len(x['candidates'])-1 for x in result['targets'])} unscored native candidates")


if __name__ == '__main__':
    main()
