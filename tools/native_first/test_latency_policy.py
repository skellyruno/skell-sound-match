import unittest
from latency_policy import require_low_latency


class LatencyPolicyTests(unittest.TestCase):
    def test_strict_boundaries(self):
        for rate in (32000, 44100, 48000, 88200, 96000, 176400, 192000):
            first_invalid = (3 * rate + 999) // 1000
            with self.subTest(rate=rate):
                self.assertEqual(require_low_latency(0, rate), 0)
                self.assertLess(require_low_latency(first_invalid - 1, rate), 3)
                with self.assertRaises(ValueError):
                    require_low_latency(first_invalid, rate)

    def test_invalid_evidence(self):
        for frames, rate in ((-1, 44100), (True, 44100), (1.0, 44100),
                             (None, 44100), ('128', 44100), (0, None),
                             (0, True), (0, 44100.0), (0, 31999), (0, 192001)):
            with self.subTest(frames=frames, rate=rate):
                with self.assertRaises(ValueError):
                    require_low_latency(frames, rate)

    def test_r175_receipt_values(self):
        self.assertAlmostEqual(require_low_latency(128, 44100), 2.9024943310657596)
        self.assertAlmostEqual(require_low_latency(64, 44100), 1.4512471655328798)
        with self.assertRaises(ValueError):
            require_low_latency(128, 32000)


if __name__ == '__main__':
    unittest.main()
