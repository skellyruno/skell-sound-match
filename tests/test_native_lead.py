import base64
import numpy as np
import pytest
from skell_sound_match.native_lead import shorten_native_lead


def model(bases=3):
    a = np.arange(9 * bases * 2, dtype='<f4').reshape(9, bases, 2)
    return {'lead': 4, 'taps': 9, 'coefficients_f32le': base64.b64encode(a.tobytes()).decode(), 'extra': {'a': 1}}, a


@pytest.mark.parametrize('bases', [2, 3, 6])
@pytest.mark.parametrize('lead', [0, 2, 4])
def test_tap_major_geometry(bases, lead):
    m, a = model(bases)
    r = shorten_native_lead(m, lead, basis_count=bases)
    assert r['lead'] == lead and r['taps'] == 9 - (4 - lead)
    assert base64.b64decode(r['coefficients_f32le']) == a[4-lead:].tobytes()
    assert m['lead'] == 4 and m['taps'] == 9
    r['extra']['a'] = 2
    assert m['extra']['a'] == 1


@pytest.mark.parametrize('lead', [-1, 5, True, 2.0])
def test_bad_lead(lead):
    with pytest.raises(ValueError):
        shorten_native_lead(model()[0], lead, basis_count=3)


def test_bad_basis_or_payload():
    m, a = model()
    with pytest.raises(ValueError):
        shorten_native_lead(m, 2, basis_count=2)
    m['coefficients_f32le'] = '!' + m['coefficients_f32le'][1:]
    with pytest.raises(ValueError):
        shorten_native_lead(m, 2, basis_count=3)
    a[0, 0, 0] = np.nan
    m['coefficients_f32le'] = base64.b64encode(a.tobytes()).decode()
    with pytest.raises(ValueError):
        shorten_native_lead(m, 2, basis_count=3)
