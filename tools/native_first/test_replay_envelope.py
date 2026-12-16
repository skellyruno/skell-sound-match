"""Compare native replay to a small scalar reference, including lookahead edges."""
import os
import unittest

import numpy as np

from tools.native_first.replay_envelope import replay


class EnvelopeTests(unittest.TestCase):
    def setUp(self):
        self.bank = dict(sr=44100, scale=1., p=[.2, .05, 0., 0.],
                         h=np.zeros((70, 2)), gain=1.)
        self.bank["h"][64] = [1, -1]
        self.bank["h"][63] = [.5, 0]
        self.bank["h"][66] = [0, .2]

    def test_wrong_rate(self):
        with self.assertRaises(ValueError):
            replay("", self.bank, [1], 48000)

    def test_invalid_input(self):
        for samples in ([np.nan], [], [[1, 2]]):
            with self.assertRaises(ValueError):
                replay("", self.bank, samples, 44100)

    @unittest.skipUnless(os.getenv("MATCH_FIR_LIBRARY"), "Build native library first")
    def test_alignment(self):
        for n in (1, 64, 513):
            x = np.random.default_rng(17).normal(size=n)
            y = replay(os.environ["MATCH_FIR_LIBRARY"], self.bank, x, 44100)
            expected = np.column_stack([np.convolve(x, h)[64:64+n] for h in self.bank["h"].T])
            np.testing.assert_allclose(y, expected, atol=5e-7)
