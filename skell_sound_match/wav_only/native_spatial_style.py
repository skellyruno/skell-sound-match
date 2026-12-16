"""Frozen offline direct vocal and native parallel wet-send recreation.

The original source is the only audio input. This hybrid offline chain uses
native bell/compression, Flangus, delay, ducking and room engines; filtering,
de-essing and oversampled coloration retain DryChain's offline implementation.
"""
import numpy as np
from scipy import signal
from .dry_chain import DryChain
from .native_wet_sends import NativeWetSends
from . import dynamic_band


class NativeSpatialStyle:
    def __init__(self, tone_library, flangus_library, delay_library, room_library):
        self.direct = DryChain(tone_library, flangus_library)
        self.wet = NativeWetSends(delay_library, room_library)

    def render(self, source, recipe, *, rate=44100, block=512):
        # The frozen research recipe uses 44.1 kHz filter/control calibration.
        if rate != 44100:
            raise ValueError('Frozen style replay requires 44100 Hz')
        ranges = {'send_high_hz': (1000, 12000), 'delay_s': (.025, 2.),
                  'feedback': (0, .8), 'offset_ms': (0, 50), 'delay_mod': (0, .25),
                  'duck_depth': (0, 1), 'duck_release_ms': (5, 2000),
                  'motion_mix': (0, 1), 'echo_mix': (0, 1), 'room_mix': (0, 1),
                  'output_db': (-48, 18)}
        for key, (lo, hi) in ranges.items():
            v = recipe[key]
            if not isinstance(v, (int, float)) or not np.isfinite(v) or not lo <= v <= hi:
                raise ValueError('Invalid spatial style control: '+key)
        width = recipe.get('wet_width', 1.)
        if not isinstance(width, (int, float)) or not np.isfinite(width) or not .25 <= width <= 4:
            raise ValueError('Invalid wet stereo width')
        # NativeWetSends validates geometry before any native direct invocation.
        x = self.wet._input(source, rate, block)
        y = self.direct.direct(x, recipe['direct'], rate, block)
        if 'direct_model' in recipe:
            model = recipe['direct_model']
            if not isinstance(model, dict) or set(model) != {'recipe', 'strength'}:
                raise ValueError('Invalid frozen direct tone model')
            y = dynamic_band.replay(y, model['recipe'], model['strength'])
        bp = signal.sosfilt(signal.butter(2, [220, recipe['send_high_hz']],
                            'bandpass', fs=rate, output='sos'), y, axis=0).astype('f')
        m = self.direct.mod.render(bp, recipe['flangus'], rate, block)
        mid, side = m.mean(1), (m[:, 0]-m[:, 1])*.5
        motion = np.column_stack([.12*mid+side, .12*mid-side]).astype('f')
        p = np.zeros(16, 'f')
        p[0] = np.log(recipe['delay_s']/.025)/np.log(80)
        p[1] = recipe['feedback']/.94
        p[2], p[3] = .6, recipe['offset_ms']/50
        p[4] = np.sqrt((220-12)/1600)
        p[5] = np.log(recipe['send_high_hz']/400)/np.log(45)
        p[8], p[9], p[14] = .035, recipe['delay_mod'], .1
        echo = self.wet.delay(bp, p, route=1, rate=rate, block=block)
        room = self.wet.room(bp, recipe['room_controls'], rate=rate, block=block)
        duck = self.wet.duck(y, depth=recipe['duck_depth'], threshold_db=-29.,
                             release_ms=recipe['duck_release_ms'], attack_ms=7., rate=rate)[:, None]
        sends = (recipe['motion_mix']*motion+recipe['echo_mix']*echo*duck
                 +recipe['room_mix']*room*duck)
        # Change only the parallel sends' stereo matrix, preserving the direct.
        if width != 1:
            center = sends.mean(1, keepdims=True)
            sends = center+width*(sends-center)
        out = np.asarray((y+sends)*10**(recipe['output_db']/20), dtype='f')
        if not np.isfinite(out).all():
            raise ValueError('Nonfinite spatial style output')
        return out
