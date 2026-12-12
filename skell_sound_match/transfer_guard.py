"""Frozen-profile transfer checks; no fitting or reference-driven DSP."""
from __future__ import annotations
import math
import re


def digest(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None


def classify(profile, pair, metrics=None):
    """Separate replay, new-dry application, and owner-confirmed paired transfer.

    Pair identity is decoded PCM identity, not a file/container name. Known
    inputs and targets must cover the archived fitting/evaluation catalog.
    A fresh hash is necessary but not sufficient: owner attestation must
    establish same take, same Main processing and aligned export.
    A tolerance is a declared research criterion, not a release approval.
    """
    if not digest(profile.get('preset_sha256')) or pair.get('preset_sha256') != profile['preset_sha256']:
        raise ValueError('Frozen preset identity mismatch')
    if not digest(pair.get('dry_pcm_sha256')):
        raise ValueError('Missing dry PCM identity')
    known_dry = profile.get('known_dry_pcm_sha256', [])
    known_main = profile.get('known_main_pcm_sha256', [])
    if not known_dry or not known_main or not all(digest(x) for x in [*known_dry, *known_main]):
        raise ValueError('Missing historical PCM registry')
    target = pair.get('main_pcm_sha256')
    if target is None:
        if metrics is not None:
            raise ValueError('No Main reference: no matching score')
        return {'status': 'apply_only', 'score': None, 'independent': False}
    if not digest(target):
        raise ValueError('Invalid Main PCM identity')
    if target == pair['dry_pcm_sha256']:
        raise ValueError('Dry and processed Main have identical PCM; verify the export')
    if not all(pair.get(k) is True for k in ('same_take', 'same_main_preset', 'aligned')):
        return {'status': 'pairing_unverified', 'score': None, 'independent': False}
    if not isinstance(metrics, dict) or not all(type(metrics.get(k)) in (int, float) and math.isfinite(metrics[k]) for k in ('score', 'nominal_peak', 'stress_peak')) or metrics['score'] < 0:
        raise ValueError('Invalid measured metrics')
    if pair['dry_pcm_sha256'] in {*known_dry, *known_main} or target in {*known_dry, *known_main}:
        return {'status': 'archived_replay', 'score': metrics['score'], 'independent': False}
    anchor = profile.get('whole_main_error')
    if anchor is not None and (type(anchor) not in (int, float) or not math.isfinite(anchor) or anchor < 0):
        raise ValueError('Missing archived whole-Main score')
    if pair.get('fresh_take_confirmed') is not True:
        return {'status': 'freshness_unverified', 'score': metrics['score'], 'independent': False}
    tolerance = .05
    comparable = None if anchor is None else metrics['score'] <= anchor + tolerance
    safe = max(metrics['nominal_peak'], metrics['stress_peak']) <= -1 and metrics.get('repeat_exact') is True
    return {'status': 'transfer_measured', 'score': metrics['score'], 'independent': True,
            'delta': None if anchor is None else round(metrics['score'] - anchor, 6), 'within_archived_error_plus_0_05': comparable,
            'under_0_800': metrics['score'] <= .8, 'peak_and_repeat_pass': safe,
            'promotion_approved': False}
