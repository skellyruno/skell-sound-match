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


@pytest.fixture(autouse=True)
def isolated_listening_workspace(tmp_path,monkeypatch):
    # Unit examples are separate catalogs; never borrow private owner evidence.
    monkeypatch.chdir(tmp_path)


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
        asset = payload["assets"][clip["sha256"]]
        gain = payload["groups"][0]["target"]-asset["lufs"]
        assert asset["peak_db"]+gain <= -1+1e-8
    with pytest.raises(FileExistsError):
        build(out, [group])
    tracks[0]["sha256"] = "0"*64
    with pytest.raises(ValueError, match="identity"):
        build(tmp_path / "invalid.html", [group])


def test_comparison_gain_uses_safe_headroom_for_quiet_renders(tmp_path):
    t = np.arange(44100)/44100
    path = tmp_path/"quiet.flac"
    sf.write(path, .002*np.sin(2*np.pi*220*t), 44100, subtype="PCM_24")
    track = dict(path=path,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),identity="quiet")
    out = tmp_path/"quiet.html"
    build(out,[dict(title="Quiet",note="",tracks=[dict(track,role="Reference"),dict(track,role="A")])],round_name="R125")
    data = json.loads(re.search(r'type="application/json">(.*?)</script>',out.read_text()).group(1))
    assert data["round"] == "R125"
    assert data["groups"][0]["target"] == -18.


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


@pytest.mark.skipif(not all(os.getenv(k) for k in ("SKELL_MATCH_TONE_LIBRARY", "SKELL_MATCH_FLANGUS_LIBRARY")),
                    reason="requires built native offline bridges")
def test_post_compression_tone_preserves_effect_order():
    renderer = DryChain(os.environ["SKELL_MATCH_TONE_LIBRARY"], os.environ["SKELL_MATCH_FLANGUS_LIBRARY"])
    x = np.random.default_rng(129).normal(0,.2,(22050,2)).astype("f")
    recipe = dict(bells=[], compressor=[2.,90.,-24.,.7], input_db=0., output_db=0., deess=0., drive=0.)
    compressed = renderer.render(x,recipe)
    recipe["post_bells"] = [[3200.,.8,5.]]
    actual = renderer.render(x,recipe)
    tone = dict(recipe,bells=recipe["post_bells"],post_bells=[],compressor=[2.,90.,-24.,0.])
    np.testing.assert_array_equal(actual,renderer.render(compressed,tone))
    assert np.max(abs(actual-renderer.render(x,dict(recipe,bells=recipe["post_bells"],post_bells=[])))) > .001
    gain_recipe = dict(recipe, post_bells=[], pre_comp_db=6.)
    with_gain = renderer.render(x,gain_recipe)
    before_comp = renderer.render(x,dict(gain_recipe,pre_comp_db=0.,compressor=[2.,90.,-24.,0.]))
    expected = renderer.render(before_comp*10**(6./20),dict(recipe,post_bells=[]))
    np.testing.assert_allclose(with_gain,expected,atol=1e-7,rtol=1e-6)
    with pytest.raises(ValueError, match="pre-compression"):
        renderer.render(x,dict(recipe,pre_comp_db=float("nan")))
