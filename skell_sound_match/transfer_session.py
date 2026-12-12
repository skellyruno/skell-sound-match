"""Freeze a bank of native vocal renders before receiving any paired Main files.

No fitting, normalization, profile selection or reference audio in preparation.
Evaluation replays the exact frozen profile through the established evaluator.
Keep the returned receipt SHA separately when handing off the render session.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import tempfile

from .frozen_main import apply, pcm, read, sha
from .transfer_guard import digest

SCHEMA = 'skell.blind-transfer-session.v1'


def _encode(value):
    return json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n'


def _identities(manifest, renderer, dry):
    return dict(manifest_sha256=sha(manifest), renderer_sha256=sha(renderer),
                dry_pcm_sha256=pcm(read(dry)))


def prepare(manifest, renderer, dry, session, bpm, profiles=None):
    """Render the requested profiles, or the whole bank, without Main audio."""
    manifest, renderer, dry, session = map(Path, (manifest, renderer, dry, session))
    bank = json.loads(manifest.read_text())
    if bank.get('schema') != 'skell.frozen-main-profiles.v1':
        raise ValueError('Unsupported profile manifest')
    names = sorted(bank['profiles']) if profiles is None else list(profiles)
    if not names or len(set(names)) != len(names) or any(n not in bank['profiles'] for n in names):
        raise ValueError('Select unique known profiles')
    if not math.isfinite(bpm) or not 20 <= bpm <= 400:
        raise ValueError('Specify actual tempo in BPM')
    identity = _identities(manifest, renderer, dry)
    if identity['renderer_sha256'] != bank['renderer_sha256']:
        raise ValueError('Renderer identity mismatch')
    # A new directory only; incomplete sessions cannot be evaluated without a receipt.
    session.mkdir(parents=False, exist_ok=False)
    rows = {}
    for i, name in enumerate(names):
        output = session / f'{i:03d}.wav'
        report = apply(manifest, name, renderer, dry, output, bpm)
        if (report['assessment']['status'] != 'apply_only'
                or report['assessment']['score'] is not None
                or report['dry_pcm_sha256'] != identity['dry_pcm_sha256']
                or report['preset_sha256'] != bank['profiles'][name]['preset_sha256']):
            raise ValueError('Unexpected dry-only render receipt')
        rows[name] = dict(file=output.name, wav_sha256=sha(output),
                          output_pcm_sha256=pcm(read(output)),
                          preset_sha256=report['preset_sha256'],
                          frames=report['frames'], nominal_peak=report['nominal_peak'])
    if _identities(manifest, renderer, dry) != identity:
        raise ValueError('Input identities changed during preparation')
    receipt = dict(schema=SCHEMA, **identity, bpm=bpm, profiles=rows)
    path = session / 'receipt.json'
    with path.open('x', encoding='utf-8') as f:
        f.write(_encode(receipt))
    return dict(receipt_sha256=sha(path), rendered=len(rows), reference_files_read=0,
                profiles=rows)


def evaluate(manifest, renderer, dry, session, receipt_sha256, mains,
             *, confirmed_pair=False, fresh_take=False):
    """Measure explicitly paired Mains; verify the pre-reference audio first."""
    manifest, renderer, dry, session = map(Path, (manifest, renderer, dry, session))
    if confirmed_pair is not True:
        raise ValueError('Confirm each Main is the aligned same-take, same-original-preset export')
    path = session / 'receipt.json'
    if not digest(receipt_sha256) or sha(path) != receipt_sha256:
        raise ValueError('Preparation receipt identity mismatch')
    receipt = json.loads(path.read_text())
    if receipt.get('schema') != SCHEMA:
        raise ValueError('Unsupported preparation receipt')
    identity = _identities(manifest, renderer, dry)
    if any(receipt.get(k) != v for k, v in identity.items()):
        raise ValueError('Prepared manifest, renderer or dry PCM changed')
    rows = receipt['profiles']
    if not mains or any(n not in rows for n in mains):
        raise ValueError('Every Main must name a previously prepared profile')
    bank = json.loads(manifest.read_text())
    # Check all requested prepared outputs before reading any Main.
    for name in mains:
        r = rows[name]
        if Path(r['file']).name != r['file'] or not r['file'].endswith('.wav'):
            raise ValueError('Invalid prepared WAV filename')
        wav = session / r['file']
        if (sha(wav) != r['wav_sha256'] or pcm(read(wav)) != r['output_pcm_sha256']
                or r['preset_sha256'] != bank['profiles'][name]['preset_sha256']):
            raise ValueError('Prepared audio or profile changed')
    results = {}
    with tempfile.TemporaryDirectory(prefix='skell-transfer-eval-') as tmp:
        for i, (name, target) in enumerate(mains.items()):
            out = Path(tmp) / f'{i:03d}.wav'
            report = apply(manifest, name, renderer, dry, out, receipt['bpm'],
                           main=target, confirmed_pair=True, fresh_take=fresh_take)
            r = rows[name]
            if (pcm(read(out)) != r['output_pcm_sha256']
                    or report['preset_sha256'] != r['preset_sha256']
                    or report['dry_pcm_sha256'] != identity['dry_pcm_sha256']
                    or report['frames'] != r['frames']):
                raise ValueError('Paired replay does not reproduce the frozen audio')
            # A mistakenly supplied Skelly render is not an independent original Main.
            if report['main_pcm_sha256'] in {v['output_pcm_sha256'] for v in rows.values()}:
                raise ValueError('Main is identical to a prepared candidate; verify original export')
            results[name] = report
    if sha(path) != receipt_sha256 or _identities(manifest, renderer, dry) != identity:
        raise ValueError('Session identities changed during evaluation')
    return dict(receipt_sha256=receipt_sha256, results=results, refit=False,
                frozen_replay_exact=True, promotion_approved=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='command', required=True)
    prep = subs.add_parser('prepare')
    ev = subs.add_parser('evaluate')
    for p in (prep, ev):
        for flag in ('manifest', 'renderer', 'dry', 'session'):
            p.add_argument('--' + flag, required=True)
    prep.add_argument('--bpm', required=True, type=float)
    prep.add_argument('--profile', action='append')
    ev.add_argument('--receipt-sha256', required=True)
    ev.add_argument('--pair', action='append', nargs=2, metavar=('PROFILE', 'MAIN'), required=True)
    ev.add_argument('--confirmed-pair', action='store_true')
    ev.add_argument('--fresh-take', action='store_true')
    a = parser.parse_args()
    common = (a.manifest, a.renderer, a.dry, a.session)
    if a.command == 'prepare':
        result = prepare(*common, a.bpm, a.profile)
    else:
        if len(dict(a.pair)) != len(a.pair):
            parser.error('Duplicate profile in --pair')
        result = evaluate(*common, a.receipt_sha256, dict(a.pair),
                          confirmed_pair=a.confirmed_pair, fresh_take=a.fresh_take)
    print(_encode(result), end='')


if __name__ == '__main__':
    main()
