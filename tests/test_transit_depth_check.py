"""tools/transit_depth_check.py on made-up sectors: no network."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for path in (str(ROOT), str(ROOT / "tools")):
    if path not in sys.path:
        sys.path.insert(0, path)

import transit_depth_check as tdc  # noqa: E402

PERIOD, T0, DUR = 3.1, 1.0, 2.4 / 24.0
DEPTH, NOISE = 1500e-6, 1000e-6


def sector(rng, sector_start=0.0, skip_odd=False):
    t = sector_start + np.arange(0.0, 27.0, 120.0 / 86400.0)
    t = t[(t - sector_start < 12.8) | (t - sector_start > 14.2)]
    f = 1.0 + 1500e-6 * np.sin(2 * np.pi * t / 4.3 + 1.0) + rng.normal(0.0, NOISE, len(t))
    cycle = np.round((t - T0) / PERIOD)
    in_transit = np.abs(t - (T0 + cycle * PERIOD)) <= 0.5 * DUR
    if skip_odd:
        in_transit &= cycle % 2 == 0
    f[in_transit] -= DEPTH
    return t, 5000.0 * f


class TestMeasureAndSummarise(unittest.TestCase):
    def rows(self, skip_odd=False):
        rng = np.random.default_rng(11)
        out = []
        for i, start in enumerate((0.0, 400.0)):
            t, f = sector(rng, start, skip_odd)
            out += tdc.measure_sector(t, f, PERIOD, T0, DUR, 720.0, sector=10 + i)
        return out

    def test_a_real_signal_is_there_every_time_at_one_depth(self):
        rows = self.rows()
        s = tdc.summarise(rows)
        self.assertGreaterEqual(s["n_transits"], 14)
        self.assertTrue(all(r["err_from"] == "null epochs" for r in rows))
        self.assertLess(abs(s["mean_depth_ppm"] - 1e6 * DEPTH), 4 * s["mean_err_ppm"])
        self.assertGreater(s["snr"], 10)
        self.assertLess(s["chi2"], 2.5 * s["dof"])
        self.assertEqual(s["n_missing_3sigma"], 0)
        self.assertLess(s["odd_even_sigma"], 3.0)

    def test_a_signal_at_twice_the_period_shows_in_odd_against_even(self):
        s = tdc.summarise(self.rows(skip_odd=True))
        self.assertGreater(s["odd_even_sigma"], 5.0)
        self.assertGreater(s["n_missing_3sigma"], 0)
        self.assertLess(abs(s["odd_ppm"]), 3 * s["odd_err_ppm"])

    def test_sector_means_cover_every_sector(self):
        means = tdc.sector_means(self.rows())
        self.assertEqual([m[0] for m in means], [10, 11])
        self.assertTrue(all(m[3] >= 6 for m in means))

    def test_sectors_without_the_dip_are_named(self):
        def rows(depths, err=40.0, n=8):
            return [{"sector": 10 + i, "cycle": 20 * i + k, "depth_ppm": d, "err_ppm": err * np.sqrt(n)}
                    for i, d in enumerate(depths) for k in range(n)]
        # the dip in three sectors, nothing in two: the mean still looks like a detection
        r = rows([350.0, 0.0, 380.0, -20.0, 330.0])
        self.assertGreater(tdc.summarise(r)["snr"], 10.0)
        self.assertEqual([g[0] for g in tdc.sectors_without_dip(r)], [11, 13])
        # the same depth everywhere, and a sector that is merely shallower: none
        self.assertEqual(tdc.sectors_without_dip(rows([350.0, 340.0, 380.0, 300.0, 330.0])), [])
        self.assertEqual(tdc.sectors_without_dip(rows([350.0, 250.0, 380.0, 330.0])), [])
        # a noisy sector without the dip proves nothing
        noisy = rows([350.0, 380.0, 330.0]) + [{"sector": 20, "cycle": 900 + k, "depth_ppm": 0.0, "err_ppm": 900.0} for k in range(8)]
        self.assertEqual(tdc.sectors_without_dip(noisy), [])
        # one sector only: nothing to compare with
        self.assertEqual(tdc.sectors_without_dip(rows([350.0])), [])

    def test_white_noise_fallback_when_transits_fill_the_orbit(self):
        rng = np.random.default_rng(3)
        t = np.arange(0.0, 10.0, 120.0 / 86400.0)
        f = 1.0 + rng.normal(0.0, NOISE, len(t))
        rows = tdc.measure_sector(t, f, 0.3, 0.1, 0.1, 720.0)
        self.assertTrue(rows)
        self.assertTrue(all(r["err_from"] == "white noise" and r["err_ppm"] > 0 for r in rows))

    def test_no_transit_covered(self):
        t = np.arange(0.0, 2.0, 120.0 / 86400.0)
        self.assertEqual(tdc.measure_sector(t, np.ones(len(t)), 50.0, 30.0, DUR, 720.0), [])
        self.assertEqual(tdc.summarise([]), {"n_transits": 0})


class TestPeriodScan(unittest.TestCase):
    """A period known from the first sector, with data again 700 and 1,400 days later."""

    TRUE_PERIOD = 3.1002   # the given 3.1 d predicts transits 2.2 h early in the last sector

    def sectors(self, only_first=False, seed=5):
        rng = np.random.default_rng(seed)
        out = []
        for start in (0.0, 700.0, 1400.0):
            t = start + np.arange(0.0, 27.0, 120.0 / 86400.0)
            f = 1.0 + 800e-6 * np.sin(2 * np.pi * t / 5.1) + rng.normal(0.0, NOISE, len(t))
            if start == 0.0 or not only_first:
                cycle = np.round((t - T0) / self.TRUE_PERIOD)
                f[np.abs(t - (T0 + cycle * self.TRUE_PERIOD)) <= 0.5 * DUR] -= DEPTH
            out.append((t, 3000.0 * f, 720.0))
        return out

    def test_a_drifted_but_persistent_signal_is_found_at_full_depth(self):
        scan = tdc.period_scan(self.sectors(), PERIOD, T0, DUR)
        given = min(scan, key=lambda r: abs(r["far_shift_d"]))
        best = max(scan, key=lambda r: r["snr"])
        self.assertLess(given["mean_depth_ppm"], 0.6e6 * DEPTH)             # the given period loses it
        self.assertLess(abs(best["period_d"] - self.TRUE_PERIOD), 3e-5)
        self.assertLess(abs(best["mean_depth_ppm"] - 1e6 * DEPTH), 4 * best["mean_err_ppm"])
        self.assertGreater(best["snr"], 15)
        self.assertGreater(best["n_transits"], 20)

    def test_a_signal_confined_to_its_first_sector_stays_shallow_at_every_period(self):
        scan = tdc.period_scan(self.sectors(only_first=True), PERIOD, T0, DUR)
        best = max(scan, key=lambda r: r["snr"])
        self.assertLess(best["mean_depth_ppm"], 0.55e6 * DEPTH)

    def test_trial_periods_bracket_the_given_one(self):
        scan = tdc.period_scan(self.sectors(), PERIOD, T0, DUR)
        periods = [r["period_d"] for r in scan]
        self.assertEqual(periods, sorted(periods))
        self.assertLess(periods[0], PERIOD)
        self.assertGreater(periods[-1], PERIOD)
        far = max(abs(r["far_shift_d"]) for r in scan)
        self.assertAlmostEqual(far, tdc.SCAN_MAX_SHIFT * DUR, places=6)

    def test_one_sector_holding_the_epoch_needs_no_scan(self):
        t = np.arange(0.0, 2.5, 120.0 / 86400.0)
        rng = np.random.default_rng(2)
        scan = tdc.period_scan([(t, 1.0 + rng.normal(0.0, NOISE, len(t)), 720.0)], 3.1, 1.0, DUR)
        self.assertLessEqual(len(scan), 1)

    def test_no_usable_sector(self):
        self.assertEqual(tdc.period_scan([], PERIOD, T0, DUR), [])


if __name__ == "__main__":
    unittest.main()
