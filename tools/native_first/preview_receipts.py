"""Prepare a private append-only preview from exact native render receipts.

No production promotion. The consumer's native cache validator remains mandatory.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import tempfile

from latency_policy import require_low_latency


def prepare(base, specs, output):
    out = Path(output).resolve()
    if out.exists():
        raise FileExistsError(out)
    bank = json.loads(Path(base).read_text())
    if not isinstance(specs, list) or not 1 <= len(specs) <= 64:
        raise ValueError('Invalid bounded preview list')
    rows = []
    used = {r['id'] for r in bank['entries']}
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        work = Path(tmp)/'preview'
        work.mkdir()
        for spec in specs:
            receipt_path = Path(spec['receipt']).resolve(strict=True)
            receipt = json.loads(receipt_path.read_text())
            if (receipt.get('schema') != 'skell.native-package-research-receipt.v1'
                    or receipt.get('status') != 'research_candidate_only'
                    or receipt.get('production_approved') is not False):
                raise ValueError('Expected selected research-only receipt')
            h = receipt['selected_sha256']
            records = [r for r in receipt['candidates'] if r['sha256'] == h]
            if len(records) != 1 or records[0]['status'] != 'safe_research':
                raise ValueError('Missing selected safe candidate')
            if any(not math.isfinite(records[0][k]) or records[0][k] > -1
                   for k in ('nominal_peak_dbtp','stress_peak_dbtp')):
                raise ValueError('Peak gate failed')
            require_low_latency(records[0].get('latency_frames'), receipt.get('sample_rate'))
            if not math.isfinite(receipt['selected_late']['score']):
                raise ValueError('Missing late score')
            key = spec['id']
            if (not isinstance(key, str) or not 1 <= len(key) <= 64
                    or not key.endswith('_research') or key in used
                    or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789_-' for c in key)):
                raise ValueError('Invalid or duplicate research identity')
            used.add(key)
            package = receipt_path.parent/'winner.skellpreset'
            if package.is_symlink() or not package.is_file() or package.stat().st_size > 256000:
                raise ValueError('Invalid winner package')
            raw = package.read_bytes()
            if hashlib.sha256(raw).hexdigest() != h:
                raise ValueError('Winner bytes changed')
            name = key+'.skellpreset'
            (work/name).write_bytes(raw)
            rows.append({**{k:spec[k] for k in ('id','artistId','artist','title','type','pair')},
                         'file':name,'sha256':h,'status':'research_only'})
        manifest = dict(schema='skell.native-cache-preview.v1',base_generation=bank['generation'],
                        generation=bank['generation']+1,entries=rows)
        (work/'manifest.json').write_text(json.dumps(manifest,indent=2,allow_nan=False)+'\n')
        work.rename(out)
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('base','specs','output'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    prepare(a.base,json.loads(a.specs.read_text()),a.output)


if __name__=='__main__':
    main()
