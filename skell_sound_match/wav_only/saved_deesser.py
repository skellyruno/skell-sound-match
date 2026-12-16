"""Read explicit saved DeEsser XML controls and map a bounded native approximation.

No proprietary DSP or undocumented flag interpretation. The pinned rack has a
shared first-order split/detector corner, not the original separate detector
and audio split. Preserve the original controls in the caller's receipts.
"""
from dataclasses import dataclass
import cmath
import math
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class SavedDeEsser:
    frequency_hz: float
    threshold_db: float
    active_setup: str
    detector_flag: int
    audio_flag: int


def read_saved_controls(raw):
    if type(raw) is not bytes or not 1 <= len(raw) <= 16 * 1024 * 1024:
        raise ValueError('Invalid wrapper payload')
    start, end = b'<PresetChunkXMLTree', b'</PresetChunkXMLTree>'
    if raw.count(start) != 1 or raw.count(end) != 1:
        raise ValueError('Expected one saved XML chunk')
    i = raw.index(start)
    j = raw.index(end) + len(end)
    if not i < j <= i + 65536:
        raise ValueError('Invalid XML chunk extent')
    chunk = raw[i:j]
    if b'<!' in chunk or b'\x00' in chunk:
        raise ValueError('Unsupported XML markup')
    try:
        tree = ET.fromstring(chunk)
    except ET.ParseError as e:
        raise ValueError('Invalid saved XML') from e
    if tree.tag != 'PresetChunkXMLTree' or tree.attrib.get('version') != '3':
        raise ValueError('Unsupported XML state version')
    presets = tree.findall('Preset')
    if len(presets) != 1 or presets[0].attrib.get('GenericType') != 'DESR':
        raise ValueError('Not a unique DeEsser state')
    p = presets[0]
    headers = p.findall('PresetHeader')
    if len(headers) != 1 or headers[0].findtext('PluginName') != 'DeEsser':
        raise ValueError('Unrecognized DeEsser identity')
    active = headers[0].findtext('ActiveSetup')
    if active not in ('SETUP_A', 'SETUP_B'):
        raise ValueError('Missing active setup')
    setups = [s for s in p.findall('PresetData') if s.attrib.get('Setup') == active]
    if len(setups) != 1:
        raise ValueError('Ambiguous active setup')
    values = setups[0].findall('Parameters')
    if len(values) != 1 or values[0].attrib.get('Type') != 'RealWorld':
        raise ValueError('Expected RealWorld controls')
    v = (values[0].text or '').split()
    if len(v) != 15 or v[13] not in ('0', '1', '2') or v[14] not in ('0', '1'):
        raise ValueError('Unsupported control layout')
    try:
        f, t = float(v[0]), float(v[2])
    except ValueError as e:
        raise ValueError('Invalid frequency or threshold') from e
    if not (math.isfinite(f) and 2000 <= f <= 16000 and math.isfinite(t) and -80 <= t <= 0):
        raise ValueError('Out-of-range saved controls')
    return SavedDeEsser(f, t, active, int(v[13]), int(v[14]))


def native_split_approximation(saved, *, compensate_rms=False, range_db=12., release_ms=65.):
    """Map a saved split-mode state to rack type 11 at 44.1 kHz.

    The f/pi audio corner is an independent documented hypothesis. The rack
    cannot set corners below 3500 Hz, nor independently reproduce the detector
    mode. Compensate its shared one-pole detector at the original frequency;
    optionally include the sine peak/RMS conversion. No audio fitting.
    """
    if not isinstance(saved, SavedDeEsser) or saved.audio_flag != 0:
        raise ValueError('Only saved split-mode states are supported')
    f, t = saved.frequency_hz, saved.threshold_db
    if not (math.isfinite(f) and 2000 <= f <= 16000 and math.isfinite(t) and -80 <= t <= 0
            and math.isfinite(range_db) and 2 <= range_db <= 22
            and math.isfinite(release_ms) and 35 <= release_ms <= 280):
        raise ValueError('Out-of-range controls')
    low = max(3500., f / math.pi)
    z = cmath.exp(-2j * math.pi * f / 44100)

    def mag(fc):
        pole = math.exp(-2 * math.pi * fc / 44100)
        return abs(pole * (1 - z) / (1 - pole * z))

    threshold = t + 20 * math.log10(mag(low) / mag(f))
    if compensate_rms:
        threshold += 3.01029995664
    if not (3500 <= low <= 11500 and -53 <= threshold <= -14):
        raise ValueError('Native controls cannot represent this approximation')
    return [(low - 3500) / 8000, (threshold + 53) / 39,
            (range_db - 2) / 20, (release_ms - 35) / 245] + [.5] * 12
