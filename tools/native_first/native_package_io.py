"""Bounded native preset I/O, using Skell Preset's existing schema-3 resources.

The actual processor remains the authority for DSP and rack semantics.
No external plugin state, unreferenced ZIP members, or DSP conversion.
"""
from __future__ import annotations
import copy
import hashlib
import io
import json
import stat
import zipfile

MAX_ARCHIVE = 8_000_000  # Existing Sound Match campaign policy.
MAX_JSON = 256 * 1024
MAX_MEMBER = 3 * 1024 * 1024
MAX_TOTAL = 48 * 1024 * 1024
MAX_ENTRIES = 82
FIELDS = ('nativeFlState', 'nativeMatchState', 'nativeDelayState')
STAMP = (2026, 12, 7, 0, 0, 0)


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _json(doc):
    return json.dumps(doc, separators=(',', ':'), allow_nan=False).encode('utf-8')


def _unique(pairs):
    doc = {}
    for key, value in pairs:
        if key in doc:
            raise ValueError('Duplicate JSON key')
        doc[key] = value
    return doc


def _constant(_):
    raise ValueError('Nonfinite JSON constant')


def _slots(doc):
    if not isinstance(doc, dict) or type(doc.get('schemaVersion')) is not int or doc['schemaVersion'] not in (2, 3):
        raise ValueError('Unsupported native preset schema')
    slots = doc.get('chain')
    if not isinstance(slots, list) or len(slots) != 16 or any(not isinstance(s, dict) or type(s.get('slotId')) is not int or s['slotId'] != i for i, s in enumerate(slots)):
        raise ValueError('Invalid rack identities')
    return slots


def _native_only(doc, slots):
    if any(type(s.get('type')) is not int or not 0 <= s['type'] < 60 or s['type'] in (12, 58) for s in slots):
        raise ValueError('Only native rack packages are eligible')
    if doc.get('originalFlMixer') or 'originalFlMixerResource' in doc or any(s.get(k) for s in slots for k in ('hostBundle', 'hostClass', 'hostState', 'originalFLState', 'originalFLId')) or any(k in s for s in slots for k in ('hostStateResource', 'originalFLStateResource')):
        raise ValueError('External/original-FL state is not eligible')


def _state_bytes(value):
    if not isinstance(value, str) or '\0' in value:
        raise ValueError('Invalid state text')
    raw = value.encode('utf-8')
    if len(raw) > MAX_MEMBER:
        raise ValueError('State resource exceeds size limit')
    return raw


def encode(doc):
    """Serialize edited logical state; keep small schema-2 packages unchanged."""
    d = copy.deepcopy(doc)
    slots = _slots(d)
    if any(k.endswith('Resource') for s in slots for k in s) or 'originalFlMixerResource' in d:
        raise ValueError('Encode requires hydrated state, not resource references')
    j = _json(d)
    members = []
    if len(j) > MAX_JSON or d['schemaVersion'] == 3:
        # Same canonical resource names, lengths and hashes as PresetStateResources.h.
        d['schemaVersion'] = 3
        for slot in slots:
            for field in FIELDS:
                if field not in slot:
                    continue
                raw = _state_bytes(slot[field])
                if not raw:
                    continue
                name = f"states/{slot['slotId']}.{field}.utf8"
                del slot[field]
                slot[field + 'Resource'] = dict(file=name, bytes=len(raw), sha256=_sha(raw))
                members.append((name, raw))
        j = _json(d)
    if len(j) > MAX_JSON or sum(len(raw) for _, raw in members) > MAX_TOTAL:
        raise ValueError('Preset expansion budget exceeded')
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        for name, raw in [('preset.json', j), *members]:
            z.writestr(zipfile.ZipInfo(name, STAMP), raw,
                       compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    data = b.getvalue()
    if len(data) > MAX_ARCHIVE:
        raise ValueError('Oversized preset')
    return data


def decode(raw):
    """Validate ZIP/resource integrity and hydrate native-only state for editing.

    Never rewrites the baseline package bytes; preserve the caller's original ZIP.
    """
    if not 0 < len(raw) <= MAX_ARCHIVE:
        raise ValueError('Oversized or empty preset')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries = z.infolist()
        names = {i.filename for i in entries}
        if not 1 <= len(entries) <= MAX_ENTRIES or len(names) != len(entries) or 'preset.json' not in names:
            raise ValueError('Invalid preset archive members')
        for info in entries:
            limit = MAX_JSON if info.filename == 'preset.json' else MAX_MEMBER
            if not 0 < info.file_size <= limit or info.is_dir() or stat.S_ISLNK(info.external_attr >> 16) or info.flag_bits & 1:
                raise ValueError('Invalid or oversized archive member')
        if sum(i.file_size for i in entries) > MAX_TOTAL + MAX_JSON:
            raise ValueError('Preset expansion budget exceeded')
        d = json.loads(z.read('preset.json').decode('utf-8'), object_pairs_hook=_unique, parse_constant=_constant)
        slots = _slots(d)
        _native_only(d, slots)
        used = {'preset.json'}
        for slot in slots:
            for field in FIELDS:
                key = field + 'Resource'
                if key not in slot:
                    if field in slot:
                        _state_bytes(slot[field])
                    continue
                ref = slot[key]
                expected = f"states/{slot['slotId']}.{field}.utf8"
                if d['schemaVersion'] != 3 or field in slot or not isinstance(ref, dict) or set(ref) != {'file', 'bytes', 'sha256'} or ref['file'] != expected or expected not in names or expected in used or type(ref['bytes']) is not int or not 1 <= ref['bytes'] <= MAX_MEMBER or z.getinfo(expected).file_size != ref['bytes']:
                    raise ValueError('Invalid or conflicting state resource')
                payload = z.read(expected)
                if len(payload) != ref['bytes'] or _sha(payload) != ref['sha256']:
                    raise ValueError('State resource integrity check failed')
                value = payload.decode('utf-8')
                _state_bytes(value)
                del slot[key]
                slot[field] = value
                used.add(expected)
            if any(k.endswith('Resource') for k in slot):
                raise ValueError('Unknown state resource')
        if used != names:
            raise ValueError('Unreferenced preset archive member')
    return d
