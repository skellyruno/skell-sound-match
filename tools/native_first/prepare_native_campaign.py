"""Bind a staged preset entry to a declared same-take pair and verified renderer.

The build receipt is supplied by the build/QA process, not produced here.
The resulting manifest is consumed by score_native_packages.py, with no fallback.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from score_native_packages import audio, digest, pinned, REV


def bind(stage_dir, entry_id, pair, build):
    root = Path(stage_dir).resolve(strict=True)
    ledger = json.loads((root/'ledger.json').read_text())
    if ledger.get('schema') != 'skell.native-preset-sweep.v1':
        raise ValueError('Unsupported sweep ledger')
    rows = [r for r in ledger['targets'] if r['id'] == entry_id]
    if len(rows) != 1:
        raise ValueError('Unknown or duplicate preset identity')
    row = rows[0]
    if build.get('schema') != 'skell.native-preview-build.v1' or build.get('target') != 'SkellPresetAlchemistRender':
        raise ValueError('A verified actual processor build receipt is required')
    for key in ('preset_revision', 'core_revision'):
        if not isinstance(build.get(key), str) or not REV.fullmatch(build[key]):
            raise ValueError('Exact build revisions required')
    renderer = pinned(build['renderer'], build['renderer_sha256'])
    if pair.get('entry_id') != entry_id or pair.get('same_take') is not True or not pair.get('take_id') or not pair.get('target_stage'):
        raise ValueError('Explicit pair identity must match the preset entry')
    dry = pinned(pair['dry'], pair['dry_sha256'])
    target = pinned(pair['target'], pair['target_sha256'])
    source, rate = audio(dry)
    audio(target, rate, len(source))
    if digest(dry) == digest(target):
        raise ValueError('Dry and target are identical')
    candidates = []
    for c in row['candidates']:
        path = (root/c['path']).resolve(strict=True)
        if not path.is_relative_to(root):
            raise ValueError('Preset path escapes sweep')
        pinned(path, c['sha256'])
        candidates.append(dict(path=str(path), sha256=c['sha256']))
    if sum(c['sha256'] == row['baseline_sha256'] for c in candidates) != 1:
        raise ValueError('Exactly one retained baseline required')
    return dict(schema='skell.native-package-campaign.v1', preset_revision=build['preset_revision'],
                core_revision=build['core_revision'], renderer=str(renderer), renderer_sha256=build['renderer_sha256'],
                dry=str(dry), dry_sha256=pair['dry_sha256'], target=str(target), target_sha256=pair['target_sha256'],
                same_take=True, take_id=pair['take_id'], target_stage=pair['target_stage'],
                bpm=pair.get('bpm', 120), windows=pair['windows'], baseline_sha256=row['baseline_sha256'], candidates=candidates)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage_dir', type=Path)
    p.add_argument('entry_id')
    p.add_argument('pair', type=Path)
    p.add_argument('build', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    m = bind(a.stage_dir, a.entry_id, json.loads(a.pair.read_text()), json.loads(a.build.read_text()))
    with a.output.open('x', encoding='utf-8') as f:
        json.dump(m, f, indent=2, allow_nan=False)
        f.write('\n')


if __name__ == '__main__':
    main()
