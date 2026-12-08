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
    centroid_with_uncertainty,
    btjd_to_year,
    gaia_at_epoch,
    transit_diff_stack,
    classify_against_siblings,
    dv_centroid_flag,
    flag_eb_siblings,
    localize_host,
    scan_secondary_eclipse,
    secondary_reject_reason,
    tpf_verdict,
    weak_secondary_flag,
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


class TestDuration(unittest.TestCase):
    def test_m_dwarf_cannot_host_a_four_hour_transit_at_0p68_days(self) -> None:
        self.assertLess(max_transit_duration_hr(0.679812, 0.275), 2.0)  # TIC 32068898 shows 4.0 h

    def test_f_star_usp_candidate_duration_is_possible(self) -> None:
        self.assertGreater(max_transit_duration_hr(0.691883, 1.449), 2.14 / 1.2)  # TIC 139694163

    def test_sun_like_hot_jupiter(self) -> None:
        self.assertAlmostEqual(max_transit_duration_hr(3.0, 1.0), 2.9, delta=0.4)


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


if __name__ == "__main__":
    unittest.main()
