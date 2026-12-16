"""Bounded mixer-FST event decoding for the observed legacy and FL 26 prefixes.

FL 26.1.6 stores three bytes in prefix event 172. Treating it as an ordinary
four-byte event consumes the following event tag and may skip an effect. Only
the verified prefix admits this exception. Opaque plugin payloads stay opaque.
"""
import struct


MAX_BYTES = 16 * 1024 * 1024


def mixer_events(raw):
    """Return ordered (event ID, payload) pairs, rejecting malformed extents."""
    if (not isinstance(raw, bytes) or not 22 <= len(raw) <= MAX_BYTES
            or raw[:4] != b'FLhd' or struct.unpack_from('<I', raw, 4)[0] != 6
            or struct.unpack_from('<H', raw, 8)[0] != 64
            or raw[14:18] != b'FLdt'
            or struct.unpack_from('<I', raw, 18)[0] != len(raw) - 22):
        raise ValueError('invalid mixer envelope')
    pos = 22
    result = []
    modern = [(199, b'26.1.6.5639\0'), (159, struct.pack('<I', 5639)),
              (169, struct.pack('<I', 15)), (28, b'\1')]
    while pos < len(raw):
        code = raw[pos]
        pos += 1
        if code == 172 and result == modern:
            if raw[pos:pos+4] != b'\1\1\0\xc0':
                raise ValueError('unsupported FL 26 prefix flag')
            size = 3
        elif code < 192:
            size = 1 if code < 64 else 2 if code < 128 else 4
        else:
            size = 0
            for j in range(5):
                if pos >= len(raw):
                    raise ValueError('truncated length')
                byte = raw[pos]
                pos += 1
                size |= (byte & 127) << (7*j)
                if byte < 128:
                    break
            else:
                raise ValueError('oversized length')
        if size > len(raw) - pos:
            raise ValueError('truncated event')
        result.append((code, raw[pos:pos+size]))
        pos += size
    return result
