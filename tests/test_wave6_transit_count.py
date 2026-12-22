"""Wave 6: every transit counts, whatever the sampling of the sector it falls in."""
import sys
import unittest
from pathlib import Path

import numpy as np

HUNT = Path(__file__).resolve().parents[1] / "swarm_tess_planets" / "wave6_hunt_2026_12"
PERIOD, T0, DUR = 3.0, 1.5, 2.0 / 24


def sector(number, start, step_min):
    """24 days of flat light curve with a 1 % box transit of two hours."""
    t = np.arange(start, start + 24.0, step_min / 1440.0)
    rng = np.random.default_rng(number)
    f = 1 + rng.normal(0, 5e-4, len(t))
    f[np.abs((t - T0 + PERIOD / 2) % PERIOD - PERIOD / 2) < DUR / 2] -= 0.01
    return {"sector": number, "t": t, "det": f}


class TestTransitCount(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(HUNT))
        try:
            import measure
        except ImportError as exc:
            raise unittest.SkipTest(f"wave 6 dependencies missing: {exc}")
        finally:
            sys.path.remove(str(HUNT))
        cls.measure = measure

    def count(self, *segs):
        return self.measure.measure(list(segs), PERIOD, T0, DUR)["ntr"]

    def test_thirty_minute_sector_counts_like_a_ten_minute_one(self):
        old, new = self.count(sector(5, 0.0, 30)), self.count(sector(60, 0.0, 10))
        self.assertEqual(old, new)
        self.assertGreaterEqual(old, 7)

    def test_mixed_sampling_counts_both_sectors(self):
        both = self.count(sector(5, 0.0, 30), sector(60, 1500.0, 10))
        self.assertEqual(both, self.count(sector(5, 0.0, 30)) + self.count(sector(60, 1500.0, 10)))

    def test_sample_step(self):
        self.assertAlmostEqual(self.measure.sample_step(np.arange(0, 5, 30 / 1440)) * 1440, 30)
        self.assertAlmostEqual(self.measure.sample_step(np.arange(0, 5, 10 / 1440)) * 1440, 10)


if __name__ == "__main__":
    unittest.main()
