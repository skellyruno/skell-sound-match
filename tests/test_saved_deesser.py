import math
from dataclasses import replace

import pytest

from skell_sound_match.wav_only.saved_deesser import (
    SavedDeEsser, read_saved_controls, native_split_approximation,
)


def fixture(active='SETUP_A', f=6000, threshold=-30, flag=1, audio=0):
    def values(freq, thresh):
        return f'{freq} 2 {thresh} 7 0.5 10 * * * * 0 3.98 32 {flag} {audio}'
    return ('prefix<PresetChunkXMLTree version="3"><Preset GenericType="DESR">'
            '<PresetHeader><PluginName>DeEsser</PluginName>'
            f'<ActiveSetup>{active}</ActiveSetup></PresetHeader>'
            f'<PresetData Setup="SETUP_A"><Parameters Type="RealWorld">{values(f, threshold)}</Parameters></PresetData>'
            f'<PresetData Setup="SETUP_B"><Parameters Type="RealWorld">{values(7200, -32)}</Parameters></PresetData>'
            '</Preset></PresetChunkXMLTree>suffix').encode()


def test_active_setup():
    assert read_saved_controls(fixture()) == SavedDeEsser(6000., -30., 'SETUP_A', 1, 0)
    assert read_saved_controls(fixture('SETUP_B')).frequency_hz == 7200


def test_native_bounds_and_compensation():
    s = read_saved_controls(fixture())
    a = native_split_approximation(s)
    b = native_split_approximation(s, compensate_rms=True)
    assert len(a) == len(b) == 16 and all(0 <= x <= 1 for x in a+b)
    assert a[0] == 0 and a[2] == .5
    assert math.isclose((b[1] - a[1]) * 39, 3.01029995664)
    assert a == native_split_approximation(s)


@pytest.mark.parametrize('raw', [b'', b'bad', fixture('SETUP_C'), fixture(f='nan'), fixture(f=1),
                                fixture(threshold='inf'), fixture(threshold=-81), fixture(flag=7),
                                fixture(audio=2), fixture().replace(b'DeEsser', b'Other'),
                                fixture().replace(b'GenericType="DESR"', b'GenericType="NO"'),
                                fixture().replace(b'Type="RealWorld"', b'Type="Other"'),
                                fixture().replace(b'version="3"', b'version="4"'),
                                fixture()+fixture(), fixture().replace(b'</Preset>', b'<!DOCTYPE x></Preset>'),
                                fixture().replace(b'7200', b'\x007200')])
def test_reject_invalid_state(raw):
    with pytest.raises(ValueError):
        read_saved_controls(raw)


def test_wide_mode_refused():
    with pytest.raises(ValueError):
        native_split_approximation(read_saved_controls(fixture(audio=1)))


@pytest.mark.parametrize('field,value', [('frequency_hz', float('inf')), ('threshold_db', -80),
                                          ('threshold_db', 0)])
def test_native_unrepresentable(field, value):
    with pytest.raises(ValueError):
        native_split_approximation(replace(read_saved_controls(fixture()), **{field: value}))


@pytest.mark.parametrize('kwargs', [{'range_db': 0}, {'release_ms': 10}, {'range_db': float('nan')}])
def test_bad_native_controls(kwargs):
    with pytest.raises(ValueError):
        native_split_approximation(read_saved_controls(fixture()), **kwargs)
