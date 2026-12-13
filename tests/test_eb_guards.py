"""Offline regression tests for the eclipsing-binary / contamination guards.

The SPOC rows below are copied verbatim from the MAST multi-sector
``*_dvr-tcestats.csv`` releases that produced the Wave 3 false positives.
"""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from discovery_pipeline.common.eb_guards import (  # noqa: E402
    CentroidResult,
    centroid_from_stack,
    max_transit_duration_hr,
    odd_even_test,
    odd_even_timing_test,
    cmd_excess,
    per_transit_times,
    centroid_with_uncertainty,
    resample_to_sky_grid,
    sky_grid_offset_arcsec,
    stack_mean_and_snr,
    offset_significance,
    STACK_MIN_PEAK_SNR,
    STACK_MIN_PEAK_SNR_ON_TARGET,
    diff_image_centroid,
    btjd_to_year,
    gaia_at_epoch,
    transit_diff_stack,
    ffi_transit_diff_stack,
    subtract_frame_sky,
    quiet_transits,
    remove_plane,
    classify_against_siblings,
    dv_centroid_flag,
    flag_eb_siblings,
    least_excluded_neighbour,
    localize_host,
    scan_secondary_eclipse,
    secondary_reject_reason,
    tpf_verdict,
    weak_secondary_flag,
    central_transit_duration_hr,
    duration_ratio,
    duration_reject_reason,
    gaia_rv_binary_flag,
    max_occultation_ppm,
    secondary_recurrence,
    secondary_verdict,
    other_sectors_depth,
    persistence_verdict,
    lone_event_verdict,
    SecondaryScan,
    SecondaryRecurrence,
)


def _tces(rows):
    return pd.DataFrame(rows, columns=["tic", "plnt_num", "span", "period", "epoch", "duration_hr", "depth_ppm"])


# TIC 365356389, s0001-s0046: TCE 1 is the 13.8% primary, TCE 2 (kept by Wave 3) the secondary.
TIC365 = _tces([
    (365356389, 1, "s0001-s0046", 7.87416, 2148.70, 3.33408, 137779.0),
    (365356389, 2, "s0001-s0046", 7.87413, 2145.58, 2.92083, 21518.7),
])
# TIC 198366673, s0014-s0055: kept 0.88 d TCE is half of the 9.5%-deep 1.76 d primary.
TIC198 = _tces([
    (198366673, 1, "s0014-s0055", 1.759930, 1956.11, 3.24851, 94926.6),
    (198366673, 2, "s0014-s0055", 0.879969, 1956.11, 3.21637, 8384.92),
    (198366673, 3, "s0014-s0055", 0.879967, 1955.88, 2.63381, 818.223),
    (198366673, 4, "s0014-s0055", 1.759960, 1957.22, 2.13630, 805.172),
])


class TestSiblingCheck(unittest.TestCase):
    def test_tic365356389_secondary_is_rejected(self) -> None:
        flagged = flag_eb_siblings(TIC365)
        kept = flagged[flagged.plnt_num == 2].iloc[0]
        self.assertTrue(kept.eb_reject)
        self.assertIn("primary", kept.eb_reason)
        # The deep primary is also part of the EB.
        self.assertTrue(flagged[flagged.plnt_num == 1].iloc[0].eb_reject)

    def test_tic198366673_half_period_alias_is_rejected(self) -> None:
        flagged = flag_eb_siblings(TIC198).set_index("plnt_num")
        self.assertTrue(flagged.loc[2, "eb_reject"])
        self.assertIn("EB_ALIAS", flagged.loc[2, "eb_reason"])

    def test_repeat_detection_across_spans_is_not_a_sibling(self) -> None:
        same = _tces([
            (1, 1, "s0001-s0013", 3.0000, 1400.00, 2.0, 1500.0),
            (1, 1, "s0001-s0046", 3.0001, 2000.02, 2.0, 1650.0),  # 200 cycles later, same phase
        ])
        self.assertFalse(flag_eb_siblings(same).eb_reject.any())

    def test_unreliable_cross_span_phase_is_not_used(self) -> None:
        # Same signal, periods differ by 0.1% and epochs ~300 cycles apart: phase is meaningless.
        drift = _tces([
            (4, 1, "s0001-s0003", 5.000, 1330.0, 2.0, 2000.0),
            (4, 1, "s0001-s0096", 5.005, 2830.0, 2.0, 2100.0),
        ])
        self.assertFalse(flag_eb_siblings(drift).eb_reject.any())

    def test_resonant_planet_pair_is_not_an_alias(self) -> None:
        # TOI-1136 (all confirmed planets), SPOC s0014-s0016: 12.5184 d / 6.25757 d = 2.0005.
        toi1136 = _tces([
            (142276270, 1, "s0014-s0016", 12.51840, 1686.07, 4.0, 2126.82),
            (142276270, 2, "s0014-s0016", 6.25757, 1688.72, 3.5, 850.665),
            (142276270, 3, "s0014-s0016", 26.32190, 1699.39, 5.0, 1596.13),
        ])
        self.assertFalse(flag_eb_siblings(toi1136).eb_reject.any())

    def test_planet_redetected_at_double_period_is_kept(self) -> None:
        same = _tces([
            (5, 1, "s0001-s0013", 10.5740, 1400.00, 4.0, 4851.0),
            (5, 1, "s0014-s0026", 21.1482, 1760.12, 4.0, 4851.0),
        ])
        self.assertFalse(flag_eb_siblings(same).eb_reject.any())

    def test_two_planet_system_is_not_rejected(self) -> None:
        sys2 = _tces([
            (2, 1, "s", 3.7, 1500.0, 2.5, 900.0),
            (2, 2, "s", 11.2, 1501.3, 3.6, 700.0),
        ])
        self.assertFalse(flag_eb_siblings(sys2).eb_reject.any())

    def test_planet_occultation_does_not_reject_planet(self) -> None:
        cand = {"period": 2.0, "epoch": 1500.0, "duration_hr": 2.5, "depth_ppm": 10000.0}
        others = _tces([(3, 2, "s", 2.0, 1501.0, 2.5, 150.0)])  # 1.5% of transit at phase 0.5
        self.assertFalse(classify_against_siblings(cand, others).reject)


class TestCatalogFlags(unittest.TestCase):
    def test_weak_secondary(self) -> None:
        # SPOC's own weak-secondary on TIC 365356389 TCE 1.
        self.assertTrue(weak_secondary_flag(137779.0, 19209.95, 68.2))
        self.assertEqual(weak_secondary_flag(1718.54, 283.87, 2.94), "")

    def test_dv_centroid_uses_significance_and_missing_errors(self) -> None:
        self.assertEqual(dv_centroid_flag(0.0, -1.0), "")
        self.assertTrue(dv_centroid_flag(6.0, 1.5))  # 4 sigma, small in arcsec
        self.assertEqual(dv_centroid_flag(2.6, 2.9), "")
        self.assertTrue(dv_centroid_flag(15.0, 20.0))


def _synthetic_eb(sec_phase: float, sec_depth: float, seed: int = 1):
    rng = np.random.default_rng(seed)
    t = np.arange(0.0, 108.0, 2.0 / 1440.0)
    p, t0, dur = 7.87, 1.3, 3.0 / 24.0
    f = 1.0 + rng.normal(0, 1e-3, t.size)
    ph = ((t - t0) / p) % 1.0
    f[np.abs((ph + 0.5) % 1.0 - 0.5) * p < dur / 2] -= 0.02
    f[np.abs(((ph - sec_phase) + 0.5) % 1.0 - 0.5) * p < dur / 2] -= sec_depth
    return t, f, p, t0, dur


class TestSecondaryScan(unittest.TestCase):
    def test_finds_eccentric_secondary_far_from_half_phase(self) -> None:
        t, f, p, t0, dur = _synthetic_eb(0.40, 0.006)
        scan = scan_secondary_eclipse(t, f, p, t0, dur, primary_depth=0.02)
        self.assertAlmostEqual(scan.phase, 0.40, delta=0.01)
        self.assertTrue(secondary_reject_reason(scan))

    def test_clean_planet_passes(self) -> None:
        t, f, p, t0, dur = _synthetic_eb(0.5, 0.0)
        scan = scan_secondary_eclipse(t, f, p, t0, dur, primary_depth=0.02)
        self.assertEqual(secondary_reject_reason(scan), "")

    def test_hot_jupiter_occultation_passes(self) -> None:
        t, f, p, t0, dur = _synthetic_eb(0.5, 0.0002)  # 1% of transit depth
        scan = scan_secondary_eclipse(t, f, p, t0, dur, primary_depth=0.02)
        self.assertEqual(secondary_reject_reason(scan), "")


class TestSecondaryRecurrence(unittest.TestCase):
    """The whole-orbit dip must come back every orbit before it counts as a secondary eclipse."""

    @staticmethod
    def _judge(t, f, p, t0, dur, **kwargs):
        scan = scan_secondary_eclipse(t, f, p, t0, dur, primary_depth=0.02)
        rec = secondary_recurrence(t, f, p, t0, dur, scan)
        return scan, rec, secondary_verdict(scan, rec, **kwargs)

    def test_eccentric_binary_secondary_recurs_and_is_rejected(self) -> None:
        scan, rec, reason = self._judge(*_synthetic_eb(0.40, 0.006))
        self.assertTrue(rec.recurs)
        self.assertGreaterEqual(rec.n_orbits_dip, rec.n_orbits - 1)
        self.assertTrue(reason.startswith("SECONDARY_ANY_PHASE"), reason)

    def test_clean_planet_passes(self) -> None:
        self.assertEqual(self._judge(*_synthetic_eb(0.5, 0.0))[2], "")

    def test_dip_in_a_single_orbit_is_not_a_secondary(self) -> None:
        # One transit of another planet (or a momentum dump) at phase 0.3 of orbit 5: the
        # stacked dip is 20% of the primary's depth at high significance, in one orbit only.
        t, f, p, t0, dur = _synthetic_eb(0.5, 0.0)
        f[np.abs(t - (t0 + 5.3 * p)) < dur / 2] -= 0.06
        scan, rec, reason = self._judge(t, f, p, t0, dur)
        self.assertGreater(scan.snr, 5.0)
        self.assertGreater(scan.ratio, 0.10)
        self.assertFalse(rec.recurs)
        self.assertEqual(reason, "")

    def test_dip_in_every_other_orbit_is_another_planet_not_a_secondary(self) -> None:
        # A planet in a 2:1 resonance transits at a fixed phase of every second orbit.
        t, f, p, t0, dur = _synthetic_eb(0.5, 0.0)
        for k in range(0, 14, 2):
            f[np.abs(t - (t0 + (k + 0.3) * p)) < dur / 2] -= 0.008
        scan, rec, reason = self._judge(t, f, p, t0, dur)
        self.assertGreater(scan.snr, 5.0)
        self.assertFalse(rec.recurs)
        self.assertEqual(reason, "")

    def test_shallow_recurring_dip_is_rejected_only_when_no_planet_could_cause_it(self) -> None:
        # 600 ppm at phase 0.5: 3% of the primary, under the 10% ratio.  A hot Jupiter could
        # show it; a planet whose occultation cannot exceed 80 ppm could not.
        t, f, p, t0, dur = _synthetic_eb(0.5, 0.0006)
        scan, rec, reason = self._judge(t, f, p, t0, dur)
        self.assertTrue(rec.recurs)
        self.assertEqual(reason, "")
        self.assertEqual(self._judge(t, f, p, t0, dur, max_planet_ppm=1500.0)[2], "")
        self.assertTrue(self._judge(t, f, p, t0, dur, max_planet_ppm=80.0)[2].startswith("SECONDARY_TOO_DEEP"))


class TestOtherSectors(unittest.TestCase):
    """Sectors that were not picked for showing the dip say whether the signal persists."""

    def test_signal_absent_from_the_other_sectors(self) -> None:
        # TIC 198241258: 171 ppm in the two confirming sectors, nothing in the others.
        o = other_sectors_depth([-8.0, 33.0, 5.0], [16.0, 14.0, 17.0], 171.0)
        self.assertEqual(o.n, 3)
        self.assertLess(abs(o.depth_ppm), 25.0)
        self.assertGreater(o.missing_sig, 5.0)

    def test_signal_present_but_too_noisy_to_confirm(self) -> None:
        # Three sectors at 2.5 sigma each: none confirms, together they show the full depth.
        o = other_sectors_depth([300.0, 260.0, 340.0], [120.0, 110.0, 125.0], 310.0)
        self.assertAlmostEqual(o.depth_ppm, 297.0, delta=15.0)
        self.assertLess(o.missing_sig, 0.0)

    def test_weights_follow_the_errors(self) -> None:
        o = other_sectors_depth([0.0, 400.0], [10.0, 1000.0], 400.0)
        self.assertLess(o.depth_ppm, 1.0)
        self.assertAlmostEqual(o.err_ppm, 10.0, delta=0.01)

    def test_no_usable_sector(self) -> None:
        for o in (other_sectors_depth([], [], 300.0), other_sectors_depth([np.nan, 50.0], [20.0, 0.0], 300.0)):
            self.assertEqual(o.n, 0)
            self.assertTrue(np.isnan(o.missing_sig))
            self.assertEqual(persistence_verdict(o), "")

    def test_verdict(self) -> None:
        gone = other_sectors_depth([-8.0, 33.0, 5.0], [16.0, 14.0, 17.0], 400.0)
        self.assertTrue(persistence_verdict(gone).startswith("NOT_PERSISTENT(3 other sectors"), persistence_verdict(gone))
        # The same sectors say nothing about a signal they could not have shown.
        self.assertEqual(persistence_verdict(other_sectors_depth([-8.0, 33.0, 5.0], [160.0, 140.0, 170.0], 400.0)), "")
        # Present at reduced depth, or simply noisy: not a rejection.
        self.assertEqual(persistence_verdict(other_sectors_depth([521.0, 727.0], [134.0, 191.0], 1036.0)), "")
        self.assertEqual(persistence_verdict(gone, min_sig=50.0), "")


class TestSecondaryAtHalfPhase(unittest.TestCase):
    """At phase 0.5 the scan is one trial fixed in advance, so 4 sigma is enough; elsewhere 5."""

    RECURS = SecondaryRecurrence(n_orbits=24, n_orbits_dip=19, snr_without_deepest=4.2, snr_odd=3.1, snr_even=3.0)

    @staticmethod
    def _scan(phase: float, snr: float, depth: float, ratio: float) -> SecondaryScan:
        return SecondaryScan(phase=phase, depth=depth, snr=snr, n_points=400, ratio=ratio)

    def test_deep_dip_at_half_phase_is_rejected_from_four_sigma(self) -> None:
        self.assertTrue(self.RECURS.recurs)
        reason = secondary_verdict(self._scan(0.5, 4.6, 400e-6, 0.23), self.RECURS)
        self.assertTrue(reason.startswith("SECONDARY_ANY_PHASE"), reason)
        self.assertEqual(secondary_verdict(self._scan(0.5, 3.9, 400e-6, 0.23), self.RECURS), "")

    def test_same_dip_away_from_half_phase_still_needs_five_sigma(self) -> None:
        self.assertEqual(secondary_verdict(self._scan(0.40, 4.6, 400e-6, 0.23), self.RECURS), "")
        self.assertEqual(secondary_verdict(self._scan(0.53, 4.6, 400e-6, 0.23), self.RECURS), "")
        self.assertTrue(secondary_verdict(self._scan(0.40, 5.1, 400e-6, 0.23), self.RECURS))
        self.assertTrue(secondary_verdict(self._scan(0.515, 4.6, 400e-6, 0.23), self.RECURS))

    def test_tic220479919_case(self) -> None:
        # 773 ppm at phase 0.500 and 4.8 sigma, 4% of the primary; a planet could show 86 ppm.
        scan = self._scan(0.500, 4.77, 773e-6, 0.045)
        reason = secondary_verdict(scan, self.RECURS, max_planet_ppm=86.0)
        self.assertTrue(reason.startswith("SECONDARY_TOO_DEEP"), reason)
        # The same dip is no evidence when a hot Jupiter could produce it, or when it does not recur.
        self.assertEqual(secondary_verdict(scan, self.RECURS, max_planet_ppm=700.0), "")
        self.assertEqual(secondary_verdict(scan, SecondaryRecurrence(n_orbits=24, n_orbits_dip=1), max_planet_ppm=86.0), "")

    def test_thresholds_can_be_set(self) -> None:
        scan = self._scan(0.5, 4.6, 400e-6, 0.23)
        self.assertEqual(secondary_verdict(scan, self.RECURS, half_phase_min_snr=5.0), "")
        self.assertTrue(secondary_verdict(self._scan(0.53, 4.6, 400e-6, 0.23), self.RECURS, half_phase_window=0.05))


class TestLoneEvent(unittest.TestCase):
    """One isolated event as deep as the transit means the transits are not unique."""

    @staticmethod
    def _two_transit_signal(extra_depth: float, seed: int = 3):
        # 25 days of data, P = 11 d: two transits of 0.4%, plus one event at phase 0.37.
        rng = np.random.default_rng(seed)
        t = np.arange(0.0, 25.0, 2.0 / 1440.0)
        p, t0, dur = 11.0, 2.0, 3.0 / 24.0
        f = 1.0 + rng.normal(0, 8e-4, t.size)
        f[np.abs(((t - t0) / p + 0.5) % 1.0 - 0.5) * p < dur / 2] -= 0.004
        f[np.abs(t - (t0 + 0.37 * p)) < dur / 2] -= extra_depth
        scan = scan_secondary_eclipse(t, f, p, t0, dur, primary_depth=0.004)
        return scan, secondary_recurrence(t, f, p, t0, dur, scan)

    def test_lone_event_as_deep_as_the_transit_is_rejected(self) -> None:
        scan, rec = self._two_transit_signal(0.006)
        self.assertEqual(rec.n_orbits_dip, 1)
        self.assertEqual(secondary_verdict(scan, rec), "")  # not a recurring secondary
        self.assertTrue(lone_event_verdict(scan, rec).startswith("NOT_UNIQUE"), lone_event_verdict(scan, rec))

    def test_clean_signal_passes(self) -> None:
        scan, rec = self._two_transit_signal(0.0)
        self.assertEqual(lone_event_verdict(scan, rec), "")

    def test_recurring_secondary_is_left_to_the_secondary_test(self) -> None:
        t, f, p, t0, dur = _synthetic_eb(0.40, 0.012)
        scan = scan_secondary_eclipse(t, f, p, t0, dur, primary_depth=0.02)
        rec = secondary_recurrence(t, f, p, t0, dur, scan)
        self.assertGreaterEqual(scan.ratio, 0.5)
        self.assertGreater(rec.n_orbits_dip, 1)
        self.assertEqual(lone_event_verdict(scan, rec), "")
        self.assertTrue(secondary_verdict(scan, rec).startswith("SECONDARY_ANY_PHASE"))

    def test_thresholds(self) -> None:
        one = SecondaryRecurrence(n_orbits=3, n_orbits_dip=1, snr_without_deepest=0.2)
        self.assertTrue(lone_event_verdict(SecondaryScan(phase=0.3, depth=2e-3, snr=8.0, n_points=40, ratio=0.8), one))
        # too shallow against the transit, or not significant
        self.assertEqual(lone_event_verdict(SecondaryScan(phase=0.3, depth=2e-3, snr=8.0, n_points=40, ratio=0.3), one), "")
        self.assertEqual(lone_event_verdict(SecondaryScan(phase=0.3, depth=2e-3, snr=4.0, n_points=40, ratio=0.8), one), "")
        # spread over several orbits: correlated noise in a faint star's light curve, not a lone event
        many = SecondaryRecurrence(n_orbits=43, n_orbits_dip=12, snr_without_deepest=2.5)
        self.assertEqual(lone_event_verdict(SecondaryScan(phase=0.68, depth=2e-3, snr=14.2, n_points=400, ratio=1.17), many), "")
        # nothing measured
        self.assertEqual(lone_event_verdict(SecondaryScan(), SecondaryRecurrence()), "")


class TestMaxOccultation(unittest.TestCase):
    def test_bound_is_above_what_the_hottest_planets_show(self) -> None:
        # WASP-18 b: 0.94 d, 9,400 ppm transit, F6 host; observed TESS occultation ~340 ppm.
        bound = max_occultation_ppm(9400.0, 0.9415, 1.26, 6400.0)
        self.assertGreater(bound, 340.0)
        self.assertLess(bound, 3000.0)

    def test_small_temperate_planet_shows_next_to_nothing(self) -> None:
        self.assertLess(max_occultation_ppm(300.0, 10.0, 1.0, 5700.0), 5.0)

    def test_unknown_host_gives_no_bound(self) -> None:
        self.assertTrue(np.isnan(max_occultation_ppm(1000.0, 3.0, float("nan"), 5700.0)))
        self.assertTrue(np.isnan(max_occultation_ppm(1000.0, 3.0, 1.0, float("nan"))))


class TestQlpCopyInSync(unittest.TestCase):
    def test_qlp_eb_scan_matches_shared_module(self) -> None:
        from qlp_exoplanet_hunt import eb_scan

        for sec_phase, sec_depth in ((0.40, 0.006), (0.5, 0.0), (0.23, 0.003)):
            t, f, p, t0, dur = _synthetic_eb(sec_phase, sec_depth, seed=7)
            a = scan_secondary_eclipse(t, f, p, t0, dur, primary_depth=0.02)
            b = eb_scan.scan_secondary_eclipse(t, f, p, t0, dur, primary_depth=0.02)
            self.assertEqual((a.phase, a.snr, a.n_points), (b.phase, b.snr, b.n_points))
            self.assertEqual(secondary_reject_reason(a), eb_scan.secondary_reject_reason(b))


class TestOddEven(unittest.TestCase):
    @staticmethod
    def _lc(depth_odd, depth_even, red=0.0, seed=1):
        rng = np.random.default_rng(seed)
        t = np.arange(0, 54.0, 2.0 / 1440.0)
        p, t0, dur = 0.5239, 0.2, 0.07
        ep = np.round((t - t0) / p)
        inn = np.abs(t - (t0 + ep * p)) < dur / 2
        depth = np.where(ep % 2 == 1, depth_odd, depth_even)
        # Red noise: a per-transit wander that a white-noise error bar does not see.
        wander = rng.normal(0, red, int(ep.max()) + 2)[ep.astype(int)]
        f = 1.0 - inn * depth * (1 + wander) + rng.normal(0, 1e-3, t.size)
        return t, f, p, t0, dur

    def test_eb_with_unequal_eclipses_is_caught(self) -> None:
        r = odd_even_test(*self._lc(0.0078, 0.0066, red=0.05))
        self.assertGreater(r.sig, 4.0)

    def test_planet_with_red_noise_is_not_flagged(self) -> None:
        r = odd_even_test(*self._lc(0.0078, 0.0078, red=0.08))
        self.assertLess(r.sig, 3.0)


class TestOddEvenTiming(unittest.TestCase):
    """Twin stars found at half their period: equal depths, mid-times that alternate."""

    @staticmethod
    def _lc(shift_min: float, n_days: float = 54.0, noise: float = 4e-3, seed: int = 2):
        # V-shaped 2% dips of 2 h every 3.25 d (2-min cadence); the odd ones arrive shift_min late.
        rng = np.random.default_rng(seed)
        t = np.arange(0.0, n_days, 2.0 / 1440.0)
        p, t0, dur = 3.25, 1.1, 2.0 / 24.0
        ep = np.round((t - t0) / p)
        x = t - (t0 + ep * p) - np.where(ep % 2 == 1, shift_min / 1440.0, 0.0)
        f = 1.0 - 0.02 * np.clip(1.0 - np.abs(x) / (dur / 2), 0.0, None) + rng.normal(0, noise, t.size)
        return t, f, p, t0, dur

    def test_alternating_mid_times_are_caught(self) -> None:
        t, f, p, t0, dur = self._lc(9.0)
        r = odd_even_timing_test(t, f, p, t0, dur)
        self.assertGreater(r.sig, 4.0)
        self.assertAlmostEqual(r.offset_min, 9.0, delta=2.0)
        self.assertGreaterEqual(min(r.n_odd, r.n_even), 6)
        # equal depths: the depth test sees nothing
        self.assertLess(odd_even_test(t, f, p, t0, dur).sig, 4.0)

    def test_strictly_periodic_transits_are_not_flagged(self) -> None:
        for seed in range(6):
            r = odd_even_timing_test(*self._lc(0.0, seed=seed))
            self.assertLess(r.sig, 3.0, (seed, r))
            self.assertLess(abs(r.offset_min), 3.0, (seed, r))

    def test_timing_wander_shared_by_both_parities_is_not_flagged(self) -> None:
        # Transit-timing variations move odd and even transits alike.
        t, f, p, t0, dur = self._lc(0.0)
        ep = np.round((t - t0) / p)
        f2 = np.interp(t - 10.0 / 1440.0 * np.sin(ep / 3.0), t, f)
        self.assertLess(odd_even_timing_test(t, f2, p, t0, dur).sig, 3.0)

    def test_too_few_transits_gives_no_verdict(self) -> None:
        r = odd_even_timing_test(*self._lc(9.0, n_days=10.0))   # 3 transits, one of them odd
        self.assertTrue(np.isnan(r.sig))
        self.assertTrue(np.isnan(odd_even_timing_test(np.array([]), np.array([]), 3.25, 1.1, 0.08).sig))

    def test_transit_cut_by_a_gap_is_left_out(self) -> None:
        t, f, p, t0, dur = self._lc(0.0)
        keep = ~((t > t0 + 2 * p) & (t < t0 + 2 * p + 0.5))   # egress and everything after it missing
        ep, off = per_transit_times(t[keep], f[keep], p, t0, dur)
        self.assertNotIn(2, ep.tolist())
        self.assertIn(3, ep.tolist())
        self.assertLess(np.max(np.abs(off)) * 1440.0, 6.0)


class TestCmdExcess(unittest.TestCase):
    """Brightness above the main sequence at a dwarf's Gaia colour."""

    def test_star_on_the_main_sequence_has_no_excess(self) -> None:
        # absolute G 8.342 at BP-RP 1.95 is the median sequence; at 100 pc that is G = 13.342
        r = cmd_excess(13.342, 1.95, 10.0)
        self.assertAlmostEqual(r.mag, 0.0, places=3)
        self.assertAlmostEqual(r.dist_pc, 100.0, places=6)

    def test_two_equal_stars_are_three_quarters_of_a_magnitude_too_bright(self) -> None:
        r = cmd_excess(13.342 - 2.5 * np.log10(2.0), 1.95, 10.0)
        self.assertAlmostEqual(r.mag, 0.753, places=3)
        self.assertGreater(r.sigma, 3.0)     # K dwarfs: the sequence is narrow
        wide = cmd_excess(9.790 + 5.0 - 2.5 * np.log10(2.0), 2.35, 10.0)
        self.assertAlmostEqual(wide.mag, 0.753, places=3)
        self.assertLess(wide.sigma, 2.0)     # mid-M dwarfs: it is not

    def test_colour_between_bins_is_interpolated(self) -> None:
        self.assertAlmostEqual(cmd_excess(5.0 + 0.5 * (8.342 + 8.626), 2.00, 10.0).mag, 0.0, places=3)

    def test_no_verdict_outside_the_calibrated_range(self) -> None:
        self.assertTrue(np.isnan(cmd_excess(10.0, 0.80, 10.0).mag))    # too hot: evolution, not binarity
        self.assertTrue(np.isnan(cmd_excess(15.0, 3.60, 10.0).mag))
        self.assertTrue(np.isnan(cmd_excess(10.0, 1.95, -0.2).mag))    # no usable parallax
        self.assertTrue(np.isnan(cmd_excess(None, 1.95, 10.0).mag))
        self.assertTrue(np.isnan(cmd_excess(10.0, float("nan"), 10.0).mag))
        self.assertAlmostEqual(cmd_excess(10.0, 0.80, 10.0).dist_pc, 100.0, places=6)


class TestDuration(unittest.TestCase):
    def test_m_dwarf_cannot_host_a_four_hour_transit_at_0p68_days(self) -> None:
        self.assertLess(max_transit_duration_hr(0.679812, 0.275), 2.0)  # TIC 32068898 shows 4.0 h

    def test_f_star_usp_candidate_duration_is_possible(self) -> None:
        self.assertGreater(max_transit_duration_hr(0.691883, 1.449), 2.14 / 1.2)  # TIC 139694163

    def test_sun_like_hot_jupiter(self) -> None:
        self.assertAlmostEqual(max_transit_duration_hr(3.0, 1.0), 2.9, delta=0.4)


class TestDurationRatio(unittest.TestCase):
    def test_grazing_binary_is_too_short(self) -> None:
        # TIC 189349514: 0.70 h where a central transit of the 1.33 Rsun host lasts 3.2 h.
        self.assertLess(duration_ratio(0.695, 2.51451, 1.328), 0.30)
        self.assertTrue(duration_reject_reason(0.695, 2.51451, 1.328).startswith("DURATION_TOO_SHORT"))

    def test_eclipse_of_a_larger_blended_star_is_too_long(self) -> None:
        # TIC 32068898: 4.0 h on a 0.275 Rsun M dwarf at 0.68 d.
        self.assertTrue(duration_reject_reason(4.0, 0.679812, 0.275).startswith("DURATION_TOO_LONG"))

    def test_plausible_durations_pass(self) -> None:
        self.assertEqual(duration_reject_reason(2.14, 0.691883, 1.449), "")  # TIC 139694163
        self.assertEqual(duration_reject_reason(2.5, 5.0, 1.0), "")

    def test_unknown_or_giant_host_is_not_judged(self) -> None:
        self.assertEqual(duration_reject_reason(2.0, 3.0, float("nan")), "")
        self.assertEqual(duration_reject_reason(2.0, 3.0, 6.0), "")

    def test_array_version_matches_the_scalar_one(self) -> None:
        periods = np.array([0.7, 3.0, 20.0, np.nan, 5.0])
        radii = np.array([0.3, 1.0, 2.2, 1.0, 9.0])
        out = central_transit_duration_hr(periods, radii)
        for i in range(3):
            self.assertAlmostEqual(out[i], max_transit_duration_hr(periods[i], radii[i]), places=9)
        self.assertTrue(np.isnan(out[3]) and np.isnan(out[4]))


class TestGaiaRV(unittest.TestCase):
    def test_large_amplitude_variable_is_a_spectroscopic_binary(self) -> None:
        # Amplitude and goodness of fit of TIC 189349514 in Gaia DR3.
        verdict = gaia_rv_binary_flag(123.5, 0.0, 91.4, 20, 6250.0)
        self.assertEqual(verdict.status, "SB")
        self.assertTrue(verdict.reject)

    def test_quiet_star_passes(self) -> None:
        verdict = gaia_rv_binary_flag(4.2, 0.67, 0.4, 25, 7500.0)  # as TIC 139694163
        self.assertEqual(verdict.status, "OK")
        self.assertFalse(verdict.reject)

    def test_missing_statistics_are_not_a_pass(self) -> None:
        self.assertEqual(gaia_rv_binary_flag(np.nan, np.nan, np.nan, np.nan).status, "NO_DATA")
        self.assertEqual(gaia_rv_binary_flag(60.0, 0.0, 30.0, 6, 5800.0).status, "NO_DATA")  # too few visits
        self.assertEqual(gaia_rv_binary_flag(None, "", None, None).status, "NO_DATA")

    def test_variable_below_stellar_amplitudes_is_flagged_not_rejected(self) -> None:
        verdict = gaia_rv_binary_flag(8.0, 1e-5, 6.0, 20, 5500.0)
        self.assertEqual(verdict.status, "RV_VARIABLE")
        self.assertFalse(verdict.reject)

    def test_amplitude_is_not_trusted_outside_the_validated_templates(self) -> None:
        self.assertEqual(gaia_rv_binary_flag(60.0, 0.0, 30.0, 15, 9500.0).status, "RV_VARIABLE")
        self.assertEqual(gaia_rv_binary_flag(60.0, 0.0, 30.0, 15, np.nan).status, "RV_VARIABLE")


class TestTpfCentroid(unittest.TestCase):
    @staticmethod
    def _cube(src_rc, n=600, seed=3):
        rng = np.random.default_rng(seed)
        rr, cc = np.mgrid[0:11, 0:11]
        star = lambda r, c, a: a * np.exp(-((rr - r) ** 2 + (cc - c) ** 2) / (2 * 0.8 ** 2))  # noqa: E731
        base = star(5.0, 5.0, 1e4) + star(*src_rc, 2e3)
        cube = np.repeat(base[None], n, axis=0) + rng.normal(0, 5.0, (n, 11, 11))
        in_mask = np.zeros(n, bool)
        tid = np.full(n, -1)
        for k, s in enumerate(range(20, n, 120)):
            in_mask[s:s + 15] = True
            tid[s:s + 15] = k
        cube[in_mask] -= 0.3 * star(*src_rc, 2e3)  # the eclipsing source dims
        return cube, in_mask, ~in_mask, tid

    def test_on_target_signal(self) -> None:
        cube, inm, oot, tid = self._cube((5.0, 5.0))
        res = centroid_with_uncertainty(cube, inm, oot, tid, 5.0, 5.0, n_boot=60)
        self.assertLess(res.offset_px, 0.15)
        self.assertEqual(tpf_verdict(res, "TARGET"), "ON-TARGET")

    def test_neighbour_signal_inside_half_pixel_is_caught(self) -> None:
        cube, inm, oot, tid = self._cube((5.0, 5.4))
        res = centroid_with_uncertainty(cube, inm, oot, tid, 5.0, 5.0, n_boot=60)
        self.assertLess(res.offset_px, 0.5)  # old fixed threshold called this ON-TARGET
        self.assertGreater(res.offset_sigma, 3.0)
        self.assertEqual(tpf_verdict(res, "TARGET"), "NEB")

    def test_localize_host_prefers_neighbour(self) -> None:
        # TIC 140889464-like geometry: centroid 24" from target, near a 29"-away neighbour.
        ra0, dec0 = 277.199445, -19.177972
        cosd = np.cos(np.radians(dec0))
        gaia = pd.DataFrame({
            "source_id": [1, 4093079235917853184],
            "ra": [ra0, ra0 + 29.0 / 3600.0 / cosd],
            "dec": [dec0, dec0],
            "phot_g_mean_mag": [9.1, 13.5],
        })
        flag, detail = localize_host(ra0 + 24.0 / 3600.0 / cosd, dec0, ra0, dec0, 9.1, gaia, 800.0)
        self.assertEqual(flag, "NEIGHBOUR_CLOSER")
        self.assertIn("4093079235917853184", detail)
        self.assertEqual(tpf_verdict(CentroidResult(offset_px=1.1, offset_sigma=2.5), flag), "NEB")
        # The same geometry measured too noisily is not evidence either way.
        self.assertEqual(tpf_verdict(CentroidResult(offset_px=1.1, offset_sigma=1.0), flag), "INCONCLUSIVE")

    def test_large_but_insignificant_offset_is_inconclusive(self) -> None:
        self.assertEqual(tpf_verdict(CentroidResult(offset_px=0.9, offset_sigma=0.9), "TARGET"), "INCONCLUSIVE")
        self.assertEqual(tpf_verdict(CentroidResult(offset_px=0.3, offset_sigma=1.2), "TARGET"), "ON-TARGET")
        self.assertEqual(tpf_verdict(CentroidResult(offset_px=0.3, offset_sigma=2.4), "TARGET"), "INCONCLUSIVE")
        # No significant offset, but a 1.4 px error bar: that excludes nothing.
        imprecise = CentroidResult(offset_px=0.26, offset_sigma=0.18, sigma_row=1.0, sigma_col=1.0)
        self.assertEqual(tpf_verdict(imprecise, "TARGET"), "INCONCLUSIVE")
        precise = CentroidResult(offset_px=0.26, offset_sigma=1.3, sigma_row=0.14, sigma_col=0.14)
        self.assertEqual(tpf_verdict(precise, "TARGET"), "ON-TARGET")

    def test_variable_bright_neighbour_does_not_capture_the_centroid(self) -> None:
        # HATS-4-like stamp: transit on the target, plus a 10x brighter star at the
        # stamp edge whose flux jitters by 5% frame to frame (pointing jitter on a
        # star cut by the edge).  Its absolute difference beats the transit's, but it
        # is not repeatable transit to transit.
        rng = np.random.default_rng(5)  # a realisation where the old estimator fails
        n, rr, cc = 3000, *np.mgrid[0:11, 0:11]
        star = lambda r, c, a: a * np.exp(-((rr - r) ** 2 + (cc - c) ** 2) / (2 * 0.8 ** 2))  # noqa: E731
        tgt, nb = star(4.4, 4.8, 1e3), star(10.0, 7.0, 1e4)
        t = np.arange(n) * (2.0 / 1440.0)
        p, t0, dur = 0.5, 0.25, 0.1
        ph = ((t - t0 + p / 2) % p) - p / 2
        wander = rng.normal(0, 0.05, n)
        cube = (tgt[None] * (1 - 0.0145 * (np.abs(ph) < dur / 2))[:, None, None]
                + nb[None] * (1 + wander)[:, None, None] + rng.normal(0, 2.0, (n, 11, 11)))
        inn = np.abs(ph) <= 0.45 * dur
        oot = (np.abs(ph) > 1.2 * dur) & (np.abs(ph) <= 0.6)
        old = centroid_with_uncertainty(cube, inn, oot, np.round((t - t0) / p), 4.4, 4.8, n_boot=40)
        self.assertGreater(old.offset_px, 3.0)  # the folded estimator latches onto the neighbour
        stack = transit_diff_stack(cube, t, p, t0, dur)
        self.assertGreaterEqual(stack.shape[0], 3)
        res = centroid_from_stack(stack, 4.4, 4.8, n_boot=80)
        self.assertLess(res.offset_px, 0.3)
        self.assertEqual(tpf_verdict(res, "TARGET"), "ON-TARGET")

    def test_high_proper_motion_target_is_matched_and_moved(self) -> None:
        # GJ 436-like: ~1.2"/yr, J2000 input coordinates, a field star 20" away at 2016.
        ra0, dec0 = 175.55, 26.70
        cosd = np.cos(np.radians(dec0))
        pmra, pmdec = 896.0, -813.0
        ra16 = ra0 + pmra * 16 / 3.6e6 / cosd
        dec16 = dec0 + pmdec * 16 / 3.6e6
        gaia = pd.DataFrame({"source_id": [1, 2], "ra": [ra0 + 3.0 / 3600 / cosd, ra16],
                             "dec": [dec0 + 2.0 / 3600, dec16], "phot_g_mean_mag": [14.0, 9.6],
                             "pmra": [0.0, pmra], "pmdec": [0.0, pmdec]})
        g, lab = gaia_at_epoch(gaia, ra0, dec0, btjd_to_year(3700.0))
        self.assertEqual(g.loc[lab, "source_id"], 2)
        moved = np.hypot((g.loc[lab, "ra"] - ra0) * cosd, g.loc[lab, "dec"] - dec0) * 3600
        self.assertGreater(moved, 25.0)  # >1 TESS pixel since J2000


class _ToyWcs:
    """A flat pixel grid at a roll angle: 21 arcsec pixels, target at (row0, col0)."""

    def __init__(self, ra0, dec0, roll_deg, row0, col0):
        self.ra0, self.dec0, self.row0, self.col0 = ra0, dec0, row0, col0
        self.c, self.s = np.cos(np.radians(roll_deg)), np.sin(np.radians(roll_deg))

    def world2pix(self, ra, dec):
        east = (np.asarray(ra) - self.ra0) * np.cos(np.radians(self.dec0)) * 3600.0 / 21.0
        north = (np.asarray(dec) - self.dec0) * 3600.0 / 21.0
        return self.col0 + self.c * east + self.s * north, self.row0 - self.s * east + self.c * north

    def image(self, east_arcsec, north_arcsec, shape=(13, 13), fwhm_px=1.6):
        """A Gaussian source at a sky offset from the target, as this grid sees it."""
        col, row = self.world2pix(self.ra0 + east_arcsec / 3600.0 / np.cos(np.radians(self.dec0)),
                                  self.dec0 + north_arcsec / 3600.0)
        rr, cc = np.mgrid[0:shape[0], 0:shape[1]]
        return np.exp(-((rr - row) ** 2 + (cc - col) ** 2) / (2 * (fwhm_px / 2.355) ** 2))


class TestLeastExcludedNeighbour(unittest.TestCase):
    """How firmly the position of the dip rules out the stars next to the target."""

    RA0, DEC0 = 150.0, -80.0

    def _gaia(self, seps, gmags):
        cosd = np.cos(np.radians(self.DEC0))
        return pd.DataFrame({
            "source_id": np.arange(len(seps) + 1),
            "ra": [self.RA0] + [self.RA0 + s / 3600.0 / cosd for s in seps],
            "dec": [self.DEC0] * (len(seps) + 1),
            "phot_g_mean_mag": [11.0] + list(gmags),
        })

    def test_distance_is_counted_from_the_centroid_in_errors(self) -> None:
        # Centroid at the star, neighbour 12" east, error 4" per axis: 3 errors away.
        res = least_excluded_neighbour(self.RA0, self.DEC0, 4.0, self.RA0, self.DEC0, 11.0, self._gaia([12.0], [18.0]), 300.0)
        self.assertAlmostEqual(res["sigma"], 3.0, places=2)
        self.assertAlmostEqual(res["sep_arcsec"], 12.0, places=2)
        self.assertAlmostEqual(res["gmag"], 18.0)

    def test_centroid_part_of_the_way_to_the_neighbour_does_not_rule_it_out(self) -> None:
        cosd = np.cos(np.radians(self.DEC0))
        res = least_excluded_neighbour(self.RA0 + 7.0 / 3600.0 / cosd, self.DEC0, 4.0, self.RA0, self.DEC0, 11.0,
                                       self._gaia([12.0], [18.0]), 300.0)
        self.assertAlmostEqual(res["sigma"], 1.25, places=2)

    def test_neighbour_too_faint_to_make_the_dip_does_not_count(self) -> None:
        # 300 ppm needs a neighbour within 8.8 mag of the target: G 20.5 next to G 11 cannot.
        gaia = self._gaia([12.0, 30.0], [20.5, 15.0])
        res = least_excluded_neighbour(self.RA0, self.DEC0, 4.0, self.RA0, self.DEC0, 11.0, gaia, 300.0)
        self.assertAlmostEqual(res["sep_arcsec"], 30.0, places=2)
        self.assertEqual(least_excluded_neighbour(self.RA0, self.DEC0, 4.0, self.RA0, self.DEC0, 11.0,
                                                  self._gaia([12.0], [20.5]), 300.0), {})

    def test_the_least_excluded_one_is_reported_not_the_nearest_to_the_star(self) -> None:
        cosd = np.cos(np.radians(self.DEC0))
        gaia = self._gaia([-10.0, 20.0], [17.0, 17.0])
        res = least_excluded_neighbour(self.RA0 + 12.0 / 3600.0 / cosd, self.DEC0, 4.0, self.RA0, self.DEC0, 11.0, gaia, 300.0)
        self.assertAlmostEqual(res["sep_arcsec"], 20.0, places=2)
        self.assertAlmostEqual(res["sigma"], 2.0, places=2)

    def test_without_an_error_nothing_is_ruled_out(self) -> None:
        res = least_excluded_neighbour(self.RA0, self.DEC0, np.nan, self.RA0, self.DEC0, 11.0, self._gaia([12.0], [18.0]), 300.0)
        self.assertTrue(np.isnan(res["sigma"]))
        self.assertEqual(least_excluded_neighbour(self.RA0, self.DEC0, 4.0, self.RA0, self.DEC0, 11.0, None, 300.0), {})


class TestSkyGrid(unittest.TestCase):
    RA0, DEC0 = 160.1, 84.8          # near the pole, where a degree of RA is short

    def test_source_keeps_its_sky_offset_whatever_the_roll(self):
        for roll in (0.0, 37.0, 141.0, -95.0):
            wcs = _ToyWcs(self.RA0, self.DEC0, roll, row0=6.3, col0=5.6)
            grid = resample_to_sky_grid(wcs.image(+30.0, -12.0), wcs.world2pix, self.RA0, self.DEC0, half=5)
            self.assertEqual(grid.shape, (11, 11))
            east, north = sky_grid_offset_arcsec(*diff_image_centroid(grid), half=5)
            self.assertAlmostEqual(east, 30.0, delta=3.0, msg=f"roll {roll}")
            self.assertAlmostEqual(north, -12.0, delta=3.0, msg=f"roll {roll}")

    def test_target_lands_on_the_centre_element(self):
        wcs = _ToyWcs(self.RA0, self.DEC0, 63.0, row0=5.2, col0=6.9)
        grid = resample_to_sky_grid(wcs.image(0.0, 0.0), wcs.world2pix, self.RA0, self.DEC0, half=4)
        self.assertEqual(np.unravel_index(np.nanargmax(grid), grid.shape), (4, 4))

    def test_outside_the_image_is_nan(self):
        wcs = _ToyWcs(self.RA0, self.DEC0, 0.0, row0=1.0, col0=1.0)   # target in a corner
        grid = resample_to_sky_grid(wcs.image(0.0, 0.0), wcs.world2pix, self.RA0, self.DEC0, half=5)
        self.assertTrue(np.isnan(grid).any())
        self.assertTrue(np.isfinite(grid[5, 5]))

    def test_transits_from_two_sectors_stack_into_one_centroid(self):
        # One or two transits per sector, different rolls and pixel phases: on the sky
        # grid they form one stack of five, and the source 1.5 px east of the star is found.
        rng = np.random.default_rng(4)
        stack = []
        for roll, row0, col0, n in ((12.0, 6.2, 6.4, 2), (-48.0, 5.7, 6.1, 1), (171.0, 6.5, 5.5, 2)):
            wcs = _ToyWcs(self.RA0, self.DEC0, roll, row0, col0)
            for _ in range(n):
                img = wcs.image(31.5, 0.0) + rng.normal(0.0, 0.03, (13, 13))
                stack.append(resample_to_sky_grid(img, wcs.world2pix, self.RA0, self.DEC0, half=5))
        res = centroid_from_stack(np.stack(stack), 5.0, 5.0)
        self.assertEqual(res.n_transits, 5)
        east, north = sky_grid_offset_arcsec(res.cent_row, res.cent_col, half=5)
        self.assertAlmostEqual(east, 31.5, delta=4.0)
        self.assertAlmostEqual(north, 0.0, delta=4.0)
        self.assertGreater(res.offset_sigma, 3.0)


class TestStackSnr(unittest.TestCase):
    """Peak selection on a stack of a few per-transit difference images."""

    @staticmethod
    def _stack(n=4, seed=2):
        rng = np.random.default_rng(seed)
        rr, cc = np.mgrid[0:11, 0:11]
        source = 3.0 * np.exp(-((rr - 5.0) ** 2 + (cc - 5.0) ** 2) / (2 * 0.8 ** 2))
        return np.stack([source * rng.normal(1.0, 0.15) + rng.normal(0.0, 0.05, (11, 11)) for _ in range(n)])

    @staticmethod
    def _peak_on_source(snr):
        """The most significant pixel is the source's centre or one next to it."""
        row, col = np.unravel_index(np.argmax(snr), snr.shape)
        return max(abs(row - 5), abs(col - 5)) <= 1

    def test_pixel_where_few_transits_happen_to_agree_does_not_win(self):
        st = self._stack()
        st[:, 9, 1] = 0.2 + np.array([1e-7, -1e-7, 2e-7, 0.0])   # tiny flux, tiny variance
        mean, snr, _ = stack_mean_and_snr(st)
        self.assertGreater(mean[9, 1] / (np.std(st[:, 9, 1], ddof=1) / 2.0), 1e5)   # the naive ratio
        self.assertTrue(self._peak_on_source(snr))
        res = centroid_from_stack(st, 5.0, 5.0)
        self.assertLess(res.offset_px, 0.3)

    def test_pixel_covered_by_too_few_transits_cannot_be_the_peak(self):
        st = self._stack(n=8)
        st[2:, 10, 0] = np.nan            # a corner of the sky grid that two transits reach
        st[:2, 10, 0] = 5.0
        mean, snr, _ = stack_mean_and_snr(st)
        self.assertEqual(snr[10, 0], -np.inf)
        self.assertAlmostEqual(mean[10, 0], 5.0)
        self.assertTrue(self._peak_on_source(snr))
        self.assertLess(centroid_from_stack(st, 5.0, 5.0).offset_px, 0.3)

    def test_one_transit_repeated_keeps_a_finite_significance(self):
        st = self._stack(n=3)
        _, _, prior = stack_mean_and_snr(st)
        _, snr, _ = stack_mean_and_snr(st[[0, 0, 0]], prior)
        self.assertTrue(np.isfinite(snr).all())
        self.assertTrue(self._peak_on_source(snr))

    def test_real_off_target_source_is_still_found(self):
        rng = np.random.default_rng(8)
        rr, cc = np.mgrid[0:11, 0:11]
        source = 3.0 * np.exp(-((rr - 5.0) ** 2 + (cc - 7.5) ** 2) / (2 * 0.8 ** 2))
        st = np.stack([source + rng.normal(0.0, 0.05, (11, 11)) for _ in range(5)])
        res = centroid_from_stack(st, 5.0, 5.0)
        self.assertAlmostEqual(res.cent_col, 7.5, delta=0.2)
        self.assertGreater(res.offset_sigma, 5.0)


class TestOffsetSignificance(unittest.TestCase):
    """A significance of 3 has to mean 3 sigma, also for three transits and two axes."""

    def test_two_axes_are_not_one(self):
        # 3 sigma along one axis with a well-known error: once in 90 by chance, not once in 370.
        sr, sc, sig = offset_significance(0.45, 0.0, 0.0, 0.0, 50)
        self.assertAlmostEqual(sr, 0.15)
        self.assertAlmostEqual(sc, 0.15)
        self.assertAlmostEqual(sig, 2.54, delta=0.02)

    def test_few_transits_lower_the_significance(self):
        few = offset_significance(1.0, 0.0, 0.18, 0.18, 3)[2]
        many = offset_significance(1.0, 0.0, 0.18, 0.18, 12)[2]
        self.assertLess(few, 2.0)
        self.assertGreater(many, 3.0)
        # the resampled error itself grows by sqrt(n / (n - 1))
        self.assertAlmostEqual(offset_significance(1.0, 0.0, 0.18, 0.18, 3)[0],
                               np.hypot(0.18 * np.sqrt(1.5), 0.15), places=6)

    def test_fixed_floor_does_not_count_as_few_transits(self):
        # When the floor dominates, three transits are as good as thirty.
        a = offset_significance(2.0, 0.0, 0.001, 0.001, 3)[2]
        b = offset_significance(2.0, 0.0, 0.001, 0.001, 30)[2]
        self.assertAlmostEqual(a, b, delta=0.05)
        self.assertGreater(a, 10.0)

    def test_no_offset_and_bad_input(self):
        self.assertEqual(offset_significance(0.0, 0.0, 0.1, 0.1, 6)[2], 0.0)
        self.assertTrue(np.isnan(offset_significance(0.3, 0.1, np.nan, 0.1, 6)[2]))

    @staticmethod
    def _on_target_stacks(n_transits, n_stacks, peak_snr, seed):
        rng = np.random.default_rng(seed)
        rr, cc = np.mgrid[0:11, 0:11]
        for _ in range(n_stacks):
            r0, c0 = 5 + rng.uniform(-0.5, 0.5), 5 + rng.uniform(-0.5, 0.5)
            source = peak_snr * np.exp(-((rr - r0) ** 2 + (cc - c0) ** 2) / (2 * 0.75 ** 2))
            yield r0, c0, np.stack([source + rng.normal(0.0, 1.0, (11, 11)) for _ in range(n_transits)])

    def test_false_alarm_rate_with_three_faint_transits(self):
        # A source exactly on the target, barely visible in one transit.  The plain
        # quadrature sum of the two axes calls many of these significant offsets.
        plain = corrected = neb = 0
        n_stacks = 150
        for k, (r0, c0, st) in enumerate(self._on_target_stacks(3, n_stacks, 2.0, seed=21)):
            res = centroid_from_stack(st, r0, c0, n_boot=80, seed=k)
            floor = 0.15
            boot = [np.sqrt(max(s ** 2 - floor ** 2, 0.0)) / np.sqrt(1.5) for s in (res.sigma_row, res.sigma_col)]
            plain += np.hypot((res.cent_row - r0) / np.hypot(boot[0], floor),
                              (res.cent_col - c0) / np.hypot(boot[1], floor)) >= 3.0
            corrected += res.offset_sigma >= 3.0
            neb += tpf_verdict(res, "TARGET") == "NEB"
        self.assertGreaterEqual(plain, 8)          # more than 5% of the stacks
        self.assertLessEqual(corrected, plain // 2)
        self.assertLessEqual(neb, 2)               # about 1%

    def test_real_offset_is_still_found_with_five_transits(self):
        rng = np.random.default_rng(5)
        rr, cc = np.mgrid[0:11, 0:11]
        found = 0
        for k in range(40):
            source = 4.0 * np.exp(-((rr - 5.0) ** 2 + (cc - 6.0) ** 2) / (2 * 0.75 ** 2))
            st = np.stack([source + rng.normal(0.0, 1.0, (11, 11)) for _ in range(5)])
            found += tpf_verdict(centroid_from_stack(st, 5.0, 5.0, n_boot=80, seed=k), "TARGET") == "NEB"
        self.assertGreaterEqual(found, 36)         # a source one pixel away: at least 90% caught


class TestVerdictLimits(unittest.TestCase):
    def test_undetected_peak_is_inconclusive_wherever_it_sits(self):
        on = CentroidResult(offset_px=0.05, offset_sigma=0.3, sigma_row=0.15, sigma_col=0.15,
                            n_transits=6, method="stack", peak_snr=STACK_MIN_PEAK_SNR_ON_TARGET - 0.5)
        off = CentroidResult(offset_px=2.0, offset_sigma=6.0, sigma_row=0.2, sigma_col=0.2,
                             n_transits=6, method="stack", peak_snr=STACK_MIN_PEAK_SNR_ON_TARGET - 0.5)
        self.assertEqual(tpf_verdict(on, "TARGET"), "INCONCLUSIVE")
        self.assertEqual(tpf_verdict(off, "NEIGHBOUR_CLOSER"), "INCONCLUSIVE")
        on.peak_snr = off.peak_snr = STACK_MIN_PEAK_SNR + 3.0
        self.assertEqual(tpf_verdict(on, "TARGET"), "ON-TARGET")
        self.assertEqual(tpf_verdict(off, "NEIGHBOUR_CLOSER"), "NEB")

    def test_faint_peak_can_pass_at_the_target_but_cannot_reject(self):
        # Between the two thresholds: enough for the place a source was expected,
        # not enough for a source found blind somewhere else.
        mid = 0.5 * (STACK_MIN_PEAK_SNR + STACK_MIN_PEAK_SNR_ON_TARGET)
        on = CentroidResult(offset_px=0.05, offset_sigma=0.3, sigma_row=0.2, sigma_col=0.2,
                            n_transits=8, method="stack", peak_snr=mid)
        off = CentroidResult(offset_px=2.0, offset_sigma=6.0, sigma_row=0.2, sigma_col=0.2,
                             n_transits=8, method="stack", peak_snr=mid)
        self.assertEqual(tpf_verdict(on, "TARGET"), "ON-TARGET")
        self.assertEqual(tpf_verdict(off, "TARGET"), "INCONCLUSIVE")
        self.assertEqual(tpf_verdict(off, "NEIGHBOUR_CLOSER"), "INCONCLUSIVE")

    def test_folded_estimate_from_two_transits_cannot_say_neb(self):
        two = CentroidResult(offset_px=0.8, offset_sigma=4.7, sigma_row=0.1, sigma_col=0.1,
                             n_transits=2, method="folded")
        self.assertEqual(tpf_verdict(two, "TARGET"), "INCONCLUSIVE")
        self.assertEqual(tpf_verdict(two, "NEIGHBOUR_CLOSER"), "INCONCLUSIVE")
        four = CentroidResult(offset_px=0.8, offset_sigma=4.7, sigma_row=0.1, sigma_col=0.1,
                              n_transits=4, method="folded")
        self.assertEqual(tpf_verdict(four, "TARGET"), "NEB")

    def test_folded_estimate_from_two_transits_can_still_pass(self):
        two = CentroidResult(offset_px=0.1, offset_sigma=0.8, sigma_row=0.1, sigma_col=0.1,
                             n_transits=2, method="folded")
        self.assertEqual(tpf_verdict(two, "TARGET"), "ON-TARGET")


class TestFfiDiffStack(unittest.TestCase):
    """Difference images from a cutout whose sky is not subtracted (full-frame images)."""

    PERIOD, T0, DUR = 0.72, 0.36, 0.06   # days; a 1.4-hour transit every 17 hours
    SRC = (6, 8)                         # the dip comes from here, two pixels east of the centre

    @classmethod
    def _cube(cls, sky_amp=40.0, seed=5):
        """13x13 cutout, 200-s frames, 14 days: a star, a 0.8 e-/s dip at SRC, and a sky that swings."""
        rng = np.random.default_rng(seed)
        t = np.arange(0.0, 14.0, 200.0 / 86400.0)
        rr, cc = np.mgrid[0:13, 0:13]
        star = 2000.0 * np.exp(-((rr - 6.0) ** 2 + (cc - 6.0) ** 2) / (2 * 0.8 ** 2))
        dip = 0.8 * np.exp(-((rr - cls.SRC[0]) ** 2 + (cc - cls.SRC[1]) ** 2) / (2 * 0.6 ** 2))
        in_tr = np.abs((t - cls.T0 + 0.5 * cls.PERIOD) % cls.PERIOD - 0.5 * cls.PERIOD) < 0.5 * cls.DUR
        # Scattered light: a level that swings on the timescale of a transit, with a slope across the image.
        level = sky_amp * (np.sin(2 * np.pi * t / 0.31) + 0.6 * np.sin(2 * np.pi * t / 1.9 + 1.0))
        slope = 0.05 * sky_amp * np.sin(2 * np.pi * t / 0.47)
        cube = (star[None] + 120.0 + level[:, None, None] + slope[:, None, None] * (cc[None] - 6.0)
                - in_tr[:, None, None] * dip[None] + rng.normal(0.0, 1.5, (t.size, 13, 13)))
        return t, cube

    def test_frame_sky_is_removed_and_the_median_image_kept(self):
        t, cube = self._cube()
        out = subtract_frame_sky(cube)
        self.assertEqual(out.shape, cube.shape)
        # Corner pixels swung by tens of e-/s; what is left is the white noise put in (1.5).
        self.assertGreater(float(np.std(cube[:, 0, 12])), 20.0)
        self.assertLess(float(np.std(out[:, 0, 12])), 2.0)
        self.assertLess(float(np.std(out[:, 12, 0])), 2.0)
        self.assertLess(float(np.max(np.abs(np.median(out, axis=0) - np.median(cube, axis=0)))), 1.0)
        # A frame with a missing sky pixel still loses its level.
        cube2 = cube[:200].copy()
        cube2[7, 0, 0] = np.nan
        self.assertLess(abs(float(np.nanmedian(subtract_frame_sky(cube2)[7]) - np.nanmedian(np.median(cube2, axis=0)))), 3.0)

    def test_remove_plane_keeps_a_point_source_in_place(self):
        rr, cc = np.mgrid[0:13, 0:13]
        src = 5.0 * np.exp(-((rr - 3.0) ** 2 + (cc - 9.0) ** 2) / (2 * 0.7 ** 2))
        img = src + 7.0 + 0.4 * (rr - 6.0) - 0.9 * (cc - 6.0)
        img[0, 0] = np.nan
        out = remove_plane(img)
        self.assertTrue(np.isnan(out[0, 0]))
        self.assertEqual(np.unravel_index(np.nanargmax(out), out.shape), (3, 9))
        self.assertAlmostEqual(float(out[3, 9]), 5.0, delta=0.1)
        self.assertLess(abs(float(np.nanmedian(out))), 0.05)

    def test_swinging_sky_hides_the_source_until_it_is_removed(self):
        t, cube = self._cube()
        raw = transit_diff_stack(cube, t, self.PERIOD, self.T0, self.DUR)
        clean, noise = ffi_transit_diff_stack(cube, t, self.PERIOD, self.T0, self.DUR)
        self.assertEqual(raw.shape, clean.shape)
        self.assertEqual(noise.shape, (clean.shape[0],))
        _, snr_raw, _ = stack_mean_and_snr(raw)
        mean, snr, _ = stack_mean_and_snr(clean)
        self.assertLess(float(snr_raw.max()), STACK_MIN_PEAK_SNR)          # the sky swamps it
        self.assertEqual(np.unravel_index(np.argmax(snr), snr.shape), self.SRC)
        self.assertGreater(float(snr.max()), STACK_MIN_PEAK_SNR)
        self.assertAlmostEqual(float(mean[self.SRC]), 0.8, delta=0.25)
        res = centroid_from_stack(clean, 6.0, 6.0)
        self.assertAlmostEqual(res.cent_row, self.SRC[0], delta=0.3)
        self.assertAlmostEqual(res.cent_col, self.SRC[1], delta=0.3)

    def test_quiet_sky_gives_the_same_answer_either_way(self):
        t, cube = self._cube(sky_amp=0.0)
        raw = transit_diff_stack(cube, t, self.PERIOD, self.T0, self.DUR)
        clean, _ = ffi_transit_diff_stack(cube, t, self.PERIOD, self.T0, self.DUR)
        a, b = centroid_from_stack(raw, 6.0, 6.0), centroid_from_stack(clean, 6.0, 6.0)
        self.assertAlmostEqual(a.cent_row, b.cent_row, delta=0.2)
        self.assertAlmostEqual(a.cent_col, b.cent_col, delta=0.2)

    def test_no_transit_in_the_data(self):
        t, cube = self._cube()
        stack, noise = ffi_transit_diff_stack(cube[:50], t[:50], self.PERIOD, self.T0 + 5.0, self.DUR)
        self.assertEqual(stack.shape[0], 0)
        self.assertEqual(noise.size, 0)

    def test_quiet_transits_drop_the_noisy_ones_across_sectors(self):
        good, bad = np.full(30, 0.3), np.array([0.3, 0.31, 5.0, 0.29, 80.0])
        keep = quiet_transits([good, bad])
        self.assertTrue(keep[0].all())
        self.assertEqual(keep[1].tolist(), [True, True, False, True, False])
        # A sector that is bad throughout does not set its own standard.
        keep = quiet_transits([good, np.full(10, 3.0)])
        self.assertTrue(keep[0].all())
        self.assertFalse(keep[1].any())
        self.assertEqual(quiet_transits([]), [])
        self.assertEqual(quiet_transits([np.array([np.nan, np.nan])])[0].tolist(), [False, False])


if __name__ == "__main__":
    unittest.main()
