import base64
import hashlib
import json
import os
import re

import numpy as np
import pytest
import soundfile as sf
from scipy import signal

from skell_sound_match.wav_only.dry_chain import DryChain
from skell_sound_match.wav_only.excerpt_battle import build


def test_exact_lossless_payload_and_blank_vote(tmp_path):
    rate = 44100
    t = np.arange(rate) / rate
    tracks = []
    for i, role in enumerate(("Dry", "Reference", "A")):
        path = tmp_path / (role + ".flac")
        sf.write(path, .2*np.sin(2*np.pi*(200+i*40)*t), rate)
        tracks.append(dict(path=path, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                           identity=role, role=role))
    group = dict(title="Take", note="Matched excerpt", tracks=tracks)
    out = tmp_path / "lab.html"
    session = build(out, [group])
    payload = json.loads(re.search(r'type="application/json">(.*?)</script>', out.read_text()).group(1))
    assert payload["session"] == session
    for clip in tracks:
        assert base64.b64decode(payload["assets"][clip["sha256"]]["data"]) == clip["path"].read_bytes()
    with pytest.raises(FileExistsError):
        build(out, [group])
    tracks[0]["sha256"] = "0"*64
    with pytest.raises(ValueError, match="identity"):
        build(tmp_path / "invalid.html", [group])


@pytest.mark.skipif(not all(os.getenv(k) for k in ("SKELL_MATCH_TONE_LIBRARY", "SKELL_MATCH_FLANGUS_LIBRARY")),
                    reason="requires built native offline bridges")
@pytest.mark.parametrize("rate", [32000, 44100, 48000, 96000, 192000])
def test_native_dry_replay_and_bell_impulse(rate):
    renderer = DryChain(os.environ["SKELL_MATCH_TONE_LIBRARY"], os.environ["SKELL_MATCH_FLANGUS_LIBRARY"])
    x = np.zeros((rate//2, 2), dtype=np.float32)
    x[0] = (.5, -.2)
    recipe = dict(bells=[[1700., 1., 4.]], compressor=[3., 60., -20., 0.],
                  input_db=0., output_db=0., deess=0., drive=0.)
    w = 2*np.pi*1700/rate
    a, alpha = 10**.1, np.sin(w)/2
    expected = signal.lfilter([1+alpha*a, -2*np.cos(w), 1-alpha*a],
                              [1+alpha/a, -2*np.cos(w), 1-alpha/a], x, axis=0)
    y = renderer.render(x,recipe,rate,127)
    np.testing.assert_allclose(y,expected,atol=1e-7)
    recipe.update(deess=.5, drive=1.1, compressor=[3.,60.,-24.,.45])
    x = np.random.default_rng(123).uniform(-.6,.6,x.shape).astype("f")
    np.testing.assert_array_equal(renderer.render(x,recipe,rate,1),renderer.render(x,recipe,rate,512))
    np.testing.assert_array_equal(renderer.render(np.zeros_like(x),recipe,rate),np.zeros_like(x))
    recipe.update(highpass_hz=145., bells=[], compressor=[3.,60.,-20.,0.], deess=0., drive=0.)
    filtered = signal.sosfilt(signal.butter(4,145.,fs=rate,btype="highpass",output="sos"),x,axis=0).astype("f")
    np.testing.assert_array_equal(renderer.render(x,recipe,rate),filtered)
    recipe["highpass_hz"] = float("nan")
    with pytest.raises(ValueError, match="cutoff"):
        renderer.render(x,recipe,rate)


@pytest.mark.skipif(not all(os.getenv(k) for k in ("SKELL_MATCH_TONE_LIBRARY", "SKELL_MATCH_FLANGUS_LIBRARY")),
                    reason="requires built native offline bridges")
@pytest.mark.parametrize("rate", [32000, 44100, 48000, 96000, 192000])
def test_full_native_compressor_matches_research_law(rate):
    from skell_sound_match.main_compressor import Compressor, render

    renderer = DryChain(os.environ["SKELL_MATCH_TONE_LIBRARY"], os.environ["SKELL_MATCH_FLANGUS_LIBRARY"])
    if renderer.full_comp is None:
        pytest.skip("requires v2 compressor bridge")
    x = np.random.default_rng(124).uniform(-.65, .65, (rate//2, 2)).astype("f")
    x[rate//4:] *= .03
    parameters = [1.7, 112., -27., .63, 3.5, .4, .72, 1.15]
    recipe = dict(bells=[], compressor=parameters, input_db=0., output_db=0., deess=0., drive=0.)
    expected = render(x, rate, Compressor(*parameters))
    y = renderer.render(x, recipe, rate, 127)
    np.testing.assert_allclose(y, expected, atol=1e-7, rtol=1e-6)
    np.testing.assert_array_equal(y, renderer.render(x, recipe, rate, 512))
    changed = x.copy()
    changed[rate//4:] = .5
    np.testing.assert_array_equal(y[:rate//4], renderer.render(changed, recipe, rate)[:rate//4])
    recipe["compressor"] = [3., 85., -20., .5]
    legacy = renderer.render(x, recipe, rate)
    recipe["compressor"] += [6., 0., 1., 1.]
    np.testing.assert_array_equal(legacy, renderer.render(x, recipe, rate))
