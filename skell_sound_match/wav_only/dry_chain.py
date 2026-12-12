"""Offline dry-take challenger. Design and replay are separate operations.

The native bell and compressor use planar PCM. Stereo sends remain offline.
All calibrated values, including input and output trim, freeze before replay.
"""
from ctypes import CDLL, c_double, c_int
from pathlib import Path
import numpy as np
from scipy import signal
from ..diffuse_room import room_basis
from . import cross_take_features98 as features
from .dry_style98 import fit_direct
from .native_flangus import NativeFlangusRenderer
from .owned_audio import planar_copy
from .qualification94 import validate_audio


class DryChain:
    def __init__(self, tone_library, flangus_library):
        library = CDLL(str(Path(tone_library).resolve(strict=True)))
        ptr = np.ctypeslib.ndpointer(dtype=np.float32, ndim=1, flags="C_CONTIGUOUS")
        self.comp = library.skell_compress_take
        self.comp.argtypes = [ptr, ptr, c_int, c_int, c_int] + [c_double] * 4
        self.comp.restype = c_int
        self.full_comp = getattr(library, "skell_compress_take_v2", None)
        if self.full_comp is not None:
            self.full_comp.argtypes = [ptr, ptr, c_int, c_int, c_int] + [c_double] * 8
            self.full_comp.restype = c_int
        self.bell = library.skell_bell_take
        self.bell.argtypes = [ptr, ptr, c_int, c_int] + [c_double] * 3
        self.bell.restype = c_int
        self.mod = NativeFlangusRenderer(flangus_library)

    def direct(self, x, recipe, rate, block):
        x = validate_audio(x)
        cutoff = recipe.get("highpass_hz")
        if cutoff is not None:
            if not np.isfinite(cutoff) or not 20 <= cutoff < min(1000, rate*.45):
                raise ValueError("Invalid high-pass cutoff")
            sos = signal.butter(4, cutoff, "highpass", fs=rate, output="sos")
            x = signal.sosfilt(sos, x, axis=0).astype("f")
        channels = planar_copy(x * 10**(recipe["input_db"]/20))
        left, right = channels
        for frequency, q, gain in recipe["bells"]:
            if not self.bell(left, right, len(left), rate, frequency, q, gain):
                raise ValueError("Invalid native bell settings")
        pre_comp_db = recipe.get("pre_comp_db", 0.)
        if not np.isfinite(pre_comp_db) or not -24 <= pre_comp_db <= 24:
            raise ValueError("Invalid pre-compression gain")
        if pre_comp_db:
            channels *= 10**(pre_comp_db/20)
        compressor = recipe["compressor"]
        if len(compressor) not in (4, 8):
            raise ValueError("Expected four or eight native compressor controls")
        processor = self.comp if len(compressor) == 4 else self.full_comp
        if processor is None:
            raise ValueError("Eight-control compressor requires the v2 native bridge")
        if not processor(left, right, len(left), rate, block, *compressor):
            raise ValueError("Invalid native compressor settings")
        x = channels.T
        if recipe["deess"] > 0:
            # Change only the compressed part of the high band. At unity the
            # split cancels sample-for-sample, leaving consonant attacks intact.
            sos = signal.butter(2, 5700, "highpass", fs=rate, output="sos")
            high = signal.sosfilt(sos, x, axis=0)
            reduced = np.ascontiguousarray(high.T, dtype="f")
            if not self.comp(*reduced, len(x), rate, block, 1.2, 42, -30, .58):
                raise ValueError("Invalid de-esser settings")
            x = x + recipe["deess"] * (reduced.T - high)
        if recipe["drive"] > 0:
            drive = recipe["drive"]
            over = signal.resample_poly(x, 2, 1, axis=0)
            difference = np.tanh(over * drive) / drive - over
            x = x + signal.resample_poly(difference, 1, 2, axis=0)[:len(x)]
        if recipe.get("post_bells"):
            channels = np.ascontiguousarray(x.T, dtype="f")
            for frequency, q, gain in recipe["post_bells"]:
                if not self.bell(*channels, len(x), rate, frequency, q, gain):
                    raise ValueError("Invalid native post-compression bell settings")
            x = channels.T
        return np.asarray(x, dtype="f")

    def render(self, dry, recipe, rate=44100, block=256):
        x = self.direct(dry, recipe, rate, block)
        if recipe.get("flangus") is not None:
            mod = self.mod.render(x, recipe["flangus"], rate, block)
            x = x + recipe["mod_mix"] * (mod-x)
        if recipe.get("osc_hz", 0):
            # A fitted moving-delay hypothesis, independent of the FL Flanger.
            pos = np.arange(len(x))
            phase = 2*np.pi*recipe["osc_hz"]*pos/rate
            for ch in range(2):
                lag = rate*.001*(2.8 + 1.7*np.sin(phase+ch*np.pi/2))
                x[:,ch] += .26*np.interp(pos-lag, pos, x[:,ch], left=0)
        if recipe.get("ir") is not None:
            ir = recipe["ir"]
            wet = signal.oaconvolve(x, ir, axes=0)[:len(x)]
            x = x + recipe["ir_mix"] * (wet-x)
        wet = np.zeros_like(x)
        if recipe.get("echo_mix", 0):
            hp = signal.butter(1, 220, "highpass", fs=rate, output="sos")
            lp = signal.butter(2, recipe["echo_hz"], fs=rate, output="sos")
            repeat = signal.sosfilt(hp, x, axis=0)
            delay = max(1, round(recipe["echo_s"] * rate))
            for i in range(1, 9):
                start = i * delay
                if start >= len(x):
                    break
                repeat = signal.sosfilt(lp, repeat, axis=0)[:, ::-1]
                wet[start:] += recipe["echo_mix"] * recipe["feedback"]**(i-1) * repeat[:-start]
        if recipe.get("room_mix", 0):
            wet += recipe["room_mix"] * room_basis(x, rate, *recipe["room"])
        y = (x+wet)*10**(recipe["output_db"]/20)
        return validate_audio(y)


def calibrate(source, reference, rate=44100):
    """Bound direct-stage controls using active frames from training recordings."""
    if rate != features.SR:
        raise ValueError("The calibration descriptors require 44.1 kHz")
    x, ref = map(validate_audio, (source, reference))
    p, q = [features.power(features.spec(v)) for v in (x, ref)]
    a, b = map(features.descriptors, (p, q))
    fit = fit_direct(p, q)
    gains = np.clip(fit["eq"]*.70, -7, 7)
    spread = a["level"][-1]-a["level"][0]
    target_spread = b["level"][-1]-b["level"][0]
    slope = float(np.clip(1-target_spread/max(spread, 1), .08, .65))
    return dict(input_db=float(np.clip(-25-a["median"], -12, 12)),
                bells=[[float(f), .95, float(g)] for f,g in zip(features.CENTERS, gains)],
                compressor=[3., 85., -20., slope],
                deess=float(np.clip((a["tone"][2,-2]-b["tone"][2,-2])/8., 0, .80)),
                drive=.75, output_db=-6.)
