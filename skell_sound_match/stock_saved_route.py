"""Research-only assembly of supported native Main, modulation and Delay 2.

The input is a hydrated native package and original saved stage bytes. The
stock processor is the renderer and must validate the result. No DSP or
preset approval is performed here; the exact output must pass real A/B gates.
"""
from __future__ import annotations
import copy
import json
import struct

_FLANGUS_MIN = (1, 0, 0, 0, 0, -128, -128, -128)
_FLANGUS_MAX = (9, 1024, 1024, 128, 128, 128, 128, 128)
_ALPHABET = '.ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+'


def juce_memory_block(raw: bytes) -> str:
    """Encode a bounded native Delay 2 payload in JUCE MemoryBlock format."""
    if not isinstance(raw, bytes) or len(raw) != 32:
        raise ValueError('Expected a 32-byte saved native Delay 2 state')
    word = int.from_bytes(raw, 'little')
    return '32.' + ''.join(_ALPHABET[(word >> (6*i)) & 63] for i in range(43))


def build_saved_route(main: dict, *, mod_raw: bytes, mod_wet: int,
                      preroll: int, delay_raw: bytes | None = None,
                      delay_wet: int | None = None) -> dict:
    """Attach saved Flangus and optional Delay 2; preserve the original Main.

    Only a single fully wet native cascade.v1 in slot zero is supported. No
    existing active or disabled effect is overwritten. Fixed preroll and
    integer mixer wet controls come from the original stage evidence. Delay
    tempo is a separate host/render parameter, not silently stored here.
    """
    if not isinstance(mod_raw, bytes) or len(mod_raw) != 32:
        raise ValueError('Expected eight saved Flangus words')
    raw = struct.unpack('<8i', mod_raw)
    if any(not lo <= v <= hi for lo, v, hi in zip(_FLANGUS_MIN, raw, _FLANGUS_MAX)):
        raise ValueError('Invalid Flangus state')
    if type(mod_wet) is not int or not 0 <= mod_wet <= 12800:
        raise ValueError('Invalid modulation mixer wet')
    if type(preroll) is not int or not 0 <= preroll <= 8*44100:
        raise ValueError('Invalid modulation preroll')
    if delay_raw is not None:
        encoded_delay = juce_memory_block(delay_raw)
        if type(delay_wet) is not int or not 0 <= delay_wet <= 12800:
            raise ValueError('Invalid delay mixer wet')
    elif delay_wet is not None:
        raise ValueError('Delay wet supplied without delay state')
    d = copy.deepcopy(main)
    slots = d.get('chain')
    if (d.get('schemaVersion') not in (2, 3) or not isinstance(slots, list)
            or len(slots) != 16 or any(not isinstance(s, dict) or s.get('slotId') != i for i, s in enumerate(slots))
            or slots[0].get('type') != 59 or slots[0].get('enabled') is not True or slots[0].get('wet') != 1
            or any(s.get('type') != 0 or s.get('enabled') is not False for s in slots[1:])):
        raise ValueError('Expected a single native Main and fifteen empty slots')
    if d.get('globals', {}).get('mix') != 1 or d.get('globals', {}).get('outputDb') != 0:
        raise ValueError('Expected neutral global mix and post-chain output gain')
    if any(s.get(k) for s in slots for k in ('originalFLState','hostState','hostBundle','nativeFlState','nativeDelayState')):
        raise ValueError('Unexpected external or native effect state')
    q = json.loads(slots[0]['nativeMatchState'])
    if q.get('schema') != 'skell.native-vocal-cascade.v1' or set(q.get('recipe', {})) != {'root', 'nodes'}:
        raise ValueError('Expected unmodified cascade.v1 Main')
    q['schema'] = 'skell.native-vocal-cascade.v4'
    q['recipe']['post_wet'] = dict(legacy=False, eq=[], dynamics=[0]*6, trim_db=0,
                                  side_db=0, ceiling_db=-1, serial_trim_db=0, echo_trim_db=0,
                                  modulation=dict(raw=list(raw), wet=mod_wet/12800., preroll_frames=preroll))
    slots[0]['nativeMatchState'] = json.dumps(q, separators=(',', ':'), allow_nan=False)
    if delay_raw is not None:
        slots[1].update(type=50, enabled=True, wet=delay_wet/12800., nativeDelayState=encoded_delay)
    return d
