import hashlib
import json
import os
import numpy as np
import pytest
import soundfile as sf
from skell_sound_match.wav_only.native_spatial_style import NativeSpatialStyle
from tools.replay_vocal_style import replay


@pytest.fixture
def libraries():
    names = {'tone': 'SKELL_TONE_LIBRARY', 'flangus': 'SKELL_MATCH_FLANGUS_LIBRARY',
             'delay': 'SKELL_WET_DELAY_LIBRARY', 'room': 'SKELL_WET_ROOM_LIBRARY'}
    if not all(os.getenv(v) for v in names.values()):
        pytest.skip('Four recovered native research bridges required')
    return {k: os.environ[v] for k, v in names.items()}


def recipe():
    # Synthetic test controls; no original preset state or fitted owner settings.
    return dict(direct=dict(input_db=0., bells=[], compressor=[3., 90., -24., .3],
                            deess=.1, drive=.1),
                flangus=[3, 420, 530, 17, 90, -18, 76, 80],
                send_high_hz=5100, delay_s=.173, feedback=.27, offset_ms=19,
                delay_mod=.01, duck_depth=.5, duck_release_ms=180,
                motion_mix=.15, echo_mix=.1, room_mix=.2, output_db=-6,
                room_controls=[200, 80, 8, 45, 90, 8, 80, 100, 500, -30, 0, 70, 100, 400, 20])


def test_standalone_recipe_replay_and_source_only_calibration(libraries, tmp_path):
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    rate = 44100; t = np.arange(rate*2)/rate
    x = np.column_stack([.08*np.sin(2*np.pi*371*t), .07*np.sin(2*np.pi*379*t)]).astype('f')
    before = x.copy()
    engine = NativeSpatialStyle(*(libraries[k] for k in ('tone', 'flangus', 'delay', 'room')))
    a = engine.render(x, recipe())
    b = engine.render(x, recipe(), block=127)
    assert np.max(abs(a-b)) < 2e-6
    assert np.array_equal(before, x)
    wider = recipe(); wider['wet_width'] = 2.
    w = engine.render(x, wider)
    assert np.max(abs(w-a)) > 1e-6
    # The matrix adjusts side energy without moving the combined mid vocal.
    np.testing.assert_allclose(w.mean(1), a.mean(1), atol=2e-8, rtol=0)
    # Recovered filter denormal guards can leave a tiny DC floor (~1e-22).
    assert np.max(abs(engine.render(np.zeros_like(x), recipe()))) < 1e-15
    source = tmp_path/'dry.wav'; sf.write(source, x, rate, subtype='FLOAT')
    from pathlib import Path
    plan = dict(schema='skell.native-spatial-style.v1', recipe=recipe(),
                calibration=dict(max_seconds=3, fraction=.5, target_db=-24.),
                library_sha256={k: sha(Path(p)) for k, p in libraries.items()})
    path = tmp_path/'plan.json'; path.write_text(json.dumps(plan))
    receipt = replay(path, source, tmp_path/'out.flac', libraries, block=127)
    assert receipt['source_sha256'] == sha(source)
    assert receipt['frames'] == len(x)
    hot = recipe(); hot['direct']['input_db'] = 18.; hot['output_db'] = 18.
    plan['recipe'] = hot; path.write_text(json.dumps(plan))
    with pytest.raises(ValueError, match='dBTP'):
        replay(path, source, tmp_path/'clipped.flac', libraries)
    assert not (tmp_path/'clipped.flac').exists()
    plan['library_sha256']['tone'] = '0'*64; path.write_text(json.dumps(plan))
    with pytest.raises(ValueError, match='identity'):
        replay(path, source, tmp_path/'bad.flac', libraries)
    assert not (tmp_path/'bad.flac').exists()


def test_rejects_wet_controls_before_render(libraries):
    engine = NativeSpatialStyle(*(libraries[k] for k in ('tone', 'flangus', 'delay', 'room')))
    p = recipe(); p['feedback'] = .99
    with pytest.raises(ValueError, match='feedback'):
        engine.render(np.zeros((44100, 2), 'f'), p)
