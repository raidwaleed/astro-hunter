"""Offline tests for the transit-masked detrending shared by the hunters."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.signal import savgol_filter

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from discovery_pipeline.common import lc_detrend  # noqa: E402
from discovery_pipeline.common.lc_detrend import (  # noqa: E402
    bridge_masked,
    detrend_transit_masked,
    transit_mask,
)

PERIOD, T0, DUR = 10.87, 3.0, 2.78 / 24.0
DEPTH = 1750e-6
NOISE = 1500e-6


def two_point_bridge_detrend(t, f, period_d, t0, dur_d, pts_per_day=720.0):
    """The detrending used until 2026-12-13, kept here to show what the new one fixes."""
    f_norm = f / np.median(f)
    in_mask = transit_mask(t, period_d, t0, dur_d)
    win = int(round(min(1.5, max(0.5, 4.0 * dur_d)) * pts_per_day)) | 1
    bridged = np.interp(t, t[~in_mask], f_norm[~in_mask])
    return f_norm / savgol_filter(bridged, window_length=win, polyorder=2)


def synthetic_sector(rng, cadence_s=120.0, depth=DEPTH, noise=NOISE):
    t = np.arange(0.0, 27.0, cadence_s / 86400.0)
    t = t[(t < 12.8) | (t > 14.2)]            # the gap between the two orbits
    star = (1.0 + 2000e-6 * np.sin(2 * np.pi * t / rng.uniform(2, 6) + rng.uniform(0, 6.3))
            + 800e-6 * np.sin(2 * np.pi * t / rng.uniform(0.6, 1.5) + rng.uniform(0, 6.3)))
    f = star + rng.normal(0.0, noise, len(t))
    phase = ((t - T0 + 0.5 * PERIOD) % PERIOD) - 0.5 * PERIOD
    f[np.abs(phase) <= 0.5 * DUR] -= depth
    return t, f * 1000.0                        # arbitrary flux units


def transit_depths(t, flux):
    """Depth of each transit that the data cover (the middle one falls in the orbit gap)."""
    depths = []
    for cycle in (0, 1, 2):
        x = t - (T0 + cycle * PERIOD)
        intr = np.abs(x) <= 0.45 * DUR
        oot = (np.abs(x) > 1.2 * DUR) & (np.abs(x) <= 3.5 * DUR)
        if intr.sum() >= 3 and oot.sum() >= 6:
            depths.append(np.median(flux[oot]) - flux[intr].mean())
    return depths


class TestDetrendTransitMasked(unittest.TestCase):
    def test_single_transit_depths_are_unbiased_and_close_to_the_noise_limit(self):
        rng = np.random.default_rng(1)
        new, old = [], []
        for _ in range(60):
            t, f = synthetic_sector(rng)
            new += transit_depths(t, detrend_transit_masked(t, f, PERIOD, T0, DUR))
            old += transit_depths(t, two_point_bridge_detrend(t, f, PERIOD, T0, DUR))
        new, old = np.array(new) * 1e6, np.array(old) * 1e6
        white_noise_limit = NOISE * 1e6 / np.sqrt(0.9 * DUR * 720)      # 173 ppm
        self.assertAlmostEqual(new.mean(), DEPTH * 1e6, delta=100.0)
        self.assertLess(new.std(), 2.0 * white_noise_limit)
        # The two-sample bridge was unbiased too, but several times noisier.
        self.assertAlmostEqual(old.mean(), DEPTH * 1e6, delta=150.0)
        self.assertGreater(old.std(), 2.0 * new.std())

    def test_light_curve_without_transit_stays_flat(self):
        rng = np.random.default_rng(2)
        t, f = synthetic_sector(rng, depth=0.0)
        depths = np.array(transit_depths(t, detrend_transit_masked(t, f, PERIOD, T0, DUR))) * 1e6
        self.assertLess(np.abs(depths).max(), 900.0)       # 3 x the single-transit scatter

    def test_full_frame_cadence(self):
        rng = np.random.default_rng(3)
        depths = []
        for _ in range(40):
            t, f = synthetic_sector(rng, cadence_s=1800.0, noise=400e-6)
            depths += transit_depths(t, detrend_transit_masked(t, f, PERIOD, T0, DUR, pts_per_day=48.0))
        depths = np.array(depths) * 1e6
        self.assertAlmostEqual(depths.mean(), DEPTH * 1e6, delta=120.0)

    def test_short_light_curve_is_only_normalised(self):
        t = np.linspace(0.0, 0.05, 15)
        f = np.full(15, 500.0)
        f[7] = 499.0
        out = detrend_transit_masked(t, f, PERIOD, 0.025, DUR)
        np.testing.assert_allclose(out, f / 500.0)


class TestBridgeMasked(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(0.0, 2.0, 120 / 86400.0)
        self.flat = np.ones(len(self.t))

    def test_bridge_follows_a_curved_trend(self):
        trend = 1.0 + 0.004 * (self.t - 1.0) ** 2 + 0.002 * (self.t - 1.0)
        mask = np.abs(self.t - 1.0) <= 0.09
        f = trend.copy()
        f[mask] -= 0.002                                   # the transit
        out = bridge_masked(self.t, f, mask, 0.25)
        np.testing.assert_allclose(out[mask], trend[mask], atol=2e-6)
        np.testing.assert_array_equal(out[~mask], f[~mask])

    def test_transit_next_to_a_gap_takes_a_level_not_a_slope(self):
        keep = self.t >= 1.0                               # data start at mid-transit
        t = self.t[keep]
        f = 1.0 + 0.01 * (t - 1.0)                         # steep ramp after the gap
        mask = t <= 1.09
        out = bridge_masked(t, f, mask, 0.25)
        level = np.median(f[~mask][:30])
        np.testing.assert_allclose(out[mask], level)
        self.assertGreater(out[mask].min(), 1.0)           # an extrapolated line would go below

    def test_flare_beside_the_transit_does_not_bend_the_bridge(self):
        rng = np.random.default_rng(4)
        f = self.flat + rng.normal(0.0, 2e-4, len(self.t))
        mask = np.abs(self.t - 1.0) <= 0.09
        clean = bridge_masked(self.t, f, mask, 0.25)[mask]
        flare = (self.t > 1.10) & (self.t < 1.115)
        f_flare = f.copy()
        f_flare[flare] += 0.02
        with_flare = bridge_masked(self.t, f_flare, mask, 0.25)[mask]
        self.assertLess(np.abs(with_flare - clean).max(), 1e-4)

    def test_nothing_masked_and_everything_masked(self):
        none = np.zeros(len(self.t), bool)
        np.testing.assert_array_equal(bridge_masked(self.t, self.flat, none, 0.25), self.flat)
        np.testing.assert_array_equal(bridge_masked(self.t, self.flat, ~none, 0.25), self.flat)

    def test_too_few_neighbours_falls_back_to_interpolation(self):
        t = np.array([0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06])
        f = np.array([1.0, 1.0, 0.5, 0.5, 0.5, 2.0, 2.0])
        mask = np.array([False, False, True, True, True, False, False])
        out = bridge_masked(t, f, mask, 0.25)
        np.testing.assert_allclose(out[mask], [1.25, 1.5, 1.75])

    def test_input_is_not_modified(self):
        f = self.flat.copy()
        mask = np.abs(self.t - 1.0) <= 0.09
        f[mask] = 0.99
        before = f.copy()
        bridge_masked(self.t, f, mask, 0.25)
        np.testing.assert_array_equal(f, before)


class TestNullDepths(unittest.TestCase):
    """The error of one transit's depth, measured at epochs without a transit."""

    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(5)
        cls.recovered, cls.null_sigma, cls.shortcut_sigma = [], [], []
        for _ in range(12):
            t, f = synthetic_sector(rng)
            _, _, depths = lc_detrend.transit_depths(t, f, PERIOD, T0, DUR)
            cls.recovered += list(depths)
            cls.null_sigma.append(lc_detrend.robust_sigma(lc_detrend.null_depths(t, f, PERIOD, T0, DUR)))
            # The shortcut: fake boxes on the already detrended curve, where the filter ran through them.
            flat = detrend_transit_masked(t, f, PERIOD, T0, DUR)
            phase = ((t - T0 + 0.5 * PERIOD) % PERIOD) - 0.5 * PERIOD
            fake = [lc_detrend.box_depth(t, flat, tc, DUR, exclude=np.abs(phase) <= 0.6 * DUR)
                    for tc in np.arange(t.min() + 4 * DUR, t.max() - 4 * DUR, DUR / 2)
                    if abs(((tc - T0 + 0.5 * PERIOD) % PERIOD) - 0.5 * PERIOD) > 3 * DUR]
            cls.shortcut_sigma.append(lc_detrend.robust_sigma(fake))

    def test_null_scatter_matches_the_scatter_of_real_transit_depths(self):
        true_scatter = float(np.std(np.array(self.recovered) - DEPTH))
        ratio = float(np.mean(self.null_sigma)) / true_scatter
        self.assertGreater(ratio, 0.75, ratio)
        self.assertLess(ratio, 1.35, ratio)

    def test_fake_boxes_on_a_detrended_curve_underestimate_it(self):
        self.assertLess(float(np.mean(self.shortcut_sigma)), 0.7 * float(np.mean(self.null_sigma)))

    def test_recovered_depths_are_unbiased(self):
        self.assertAlmostEqual(float(np.mean(self.recovered)), DEPTH, delta=150e-6)

    def test_no_room_between_transits_gives_no_null_epochs(self):
        t, f = synthetic_sector(np.random.default_rng(1))
        self.assertEqual(len(lc_detrend.null_depths(t, f, 0.3, 0.1, 0.1)), 0)

    def test_robust_sigma_needs_a_sample(self):
        self.assertTrue(np.isnan(lc_detrend.robust_sigma([1.0, 2.0, 3.0])))
        self.assertAlmostEqual(lc_detrend.robust_sigma(np.arange(101.0)), 1.4826 * 25.0, places=6)


class TestBoxDepth(unittest.TestCase):
    def setUp(self):
        self.t = np.arange(0.0, 6.0, 120.0 / 86400.0)
        self.f = np.ones(len(self.t))
        self.f[np.abs(self.t - 3.0) <= 0.5 * DUR] -= 1e-3

    def test_measures_a_box(self):
        self.assertAlmostEqual(lc_detrend.box_depth(self.t, self.f, 3.0, DUR), 1e-3, places=9)

    def test_uncovered_transit_is_nan(self):
        gap = np.abs(self.t - 3.0) > 0.3 * DUR          # most of the transit missing
        self.assertTrue(np.isnan(lc_detrend.box_depth(self.t[gap], self.f[gap], 3.0, DUR)))
        self.assertTrue(np.isnan(lc_detrend.box_depth(self.t, self.f, 30.0, DUR)))

    def test_excluded_points_are_not_used_as_reference(self):
        f = self.f.copy()
        # Another signal's dip over most of the reference window: the median follows it.
        other = (self.t > 3.0 + 2.0 * DUR) | (self.t < 2.64)
        f[other] -= 0.05
        self.assertGreater(abs(lc_detrend.box_depth(self.t, f, 3.0, DUR) - 1e-3), 1e-5)
        self.assertAlmostEqual(lc_detrend.box_depth(self.t, f, 3.0, DUR, exclude=other), 1e-3, places=9)

    def test_transit_with_reference_points_on_one_side_only_is_nan(self):
        # The data begin just before the transit (start of a sector, or the end of a gap).
        late = self.t >= 3.0 - 0.8 * DUR
        self.assertTrue(np.isnan(lc_detrend.box_depth(self.t[late], self.f[late], 3.0, DUR)))
        early = self.t <= 3.0 + 0.8 * DUR
        self.assertTrue(np.isnan(lc_detrend.box_depth(self.t[early], self.f[early], 3.0, DUR)))
        # A gap that swallows one side's nearby points counts the same, however much data lies beyond it.
        gap = (self.t < 3.0 - 3.6 * DUR) | (self.t > 3.0 - 0.8 * DUR)
        self.assertTrue(np.isnan(lc_detrend.box_depth(self.t[gap], self.f[gap], 3.0, DUR)))
        # ... and so does a side whose points may not serve as reference.
        after = self.t > 3.0 + 1.2 * DUR
        self.assertTrue(np.isnan(lc_detrend.box_depth(self.t, self.f, 3.0, DUR, exclude=after)))
        # Half of one side missing is still enough.
        part = (self.t < 3.0 + 2.3 * DUR) | (self.t > 3.0 + 3.5 * DUR)
        self.assertAlmostEqual(lc_detrend.box_depth(self.t[part], self.f[part], 3.0, DUR), 1e-3, places=9)


if __name__ == "__main__":
    unittest.main()
