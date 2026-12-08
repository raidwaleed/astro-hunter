"""Offline unit tests for transit_search and hardened 11-gate vetting."""

from __future__ import annotations

import copy
import math
import unittest
from unittest.mock import MagicMock

import numpy as np
import pandas as pd


def _box_transit_model(
    t: np.ndarray,
    *,
    epoch: float,
    period: float | None,
    duration_d: float,
    depth: float,
    v_shaped: bool = False,
    asymmetric: bool = False,
    odd_depth: float | None = None,
    even_depth: float | None = None,
    sec_depth: float = 0.0,
) -> np.ndarray:
    """Return relative flux dip (>= 0) to subtract from 1.0."""
    dip = np.zeros_like(t, dtype=np.float64)
    if period is None:
        dt = t - epoch
        cycles = np.zeros_like(t, dtype=np.int64)
    else:
        cycles = np.round((t - epoch) / period).astype(np.int64)
        dt = (t - epoch) - cycles * period

    half_w = 0.5 * duration_d
    in_tr = np.abs(dt) <= half_w

    if v_shaped:
        profile = np.clip(1.0 - np.abs(dt[in_tr]) / half_w, 0.0, 1.0) ** 1.6
    elif asymmetric:
        # Sharp drop on ingress (dt < 0), very shallow tail on egress (dt >= 0)
        d_in = dt[in_tr]
        profile = np.where(d_in < 0.0, 1.0, 0.10 * np.exp(-d_in / (0.2 * half_w)))
    else:
        # Clean flat-bottomed trapezoid (10% ingress/egress)
        u = np.abs(dt[in_tr]) / half_w
        profile = np.where(u <= 0.80, 1.0, np.clip((1.0 - u) / 0.20, 0.0, 1.0))

    if odd_depth is not None and even_depth is not None and period is not None:
        is_odd = (np.abs(cycles[in_tr]) % 2) == 1
        d_scale = np.where(is_odd, odd_depth, even_depth)
    else:
        d_scale = depth

    dip[in_tr] = d_scale * profile

    if sec_depth > 0.0 and period is not None:
        dt_sec = (t - (epoch + 0.5 * period)) - np.round((t - (epoch + 0.5 * period)) / period) * period
        in_sec = np.abs(dt_sec) <= half_w
        u_sec = np.abs(dt_sec[in_sec]) / half_w
        prof_sec = np.where(u_sec <= 0.80, 1.0, np.clip((1.0 - u_sec) / 0.20, 0.0, 1.0))
        dip[in_sec] += sec_depth * prof_sec

    return dip


def _make_segment(
    *,
    sector: int,
    t0: float,
    span_days: float = 27.0,
    cadence_days: float = 600.0 / 86400.0,
    noise_ppm: float = 400.0,
    seed: int = 100,
) -> dict:
    rng = np.random.default_rng(seed + sector)
    n_pts = int(round(span_days / cadence_days))
    t = t0 + np.arange(n_pts, dtype=np.float64) * cadence_days
    noise = rng.normal(0.0, noise_ppm * 1e-6, size=n_pts)
    det_flux = 1.0 + noise
    sap_flux = 1.0 + rng.normal(0.0, noise_ppm * 1e-6, size=n_pts)
    det_err = np.full(n_pts, noise_ppm * 1e-6, dtype=np.float64)
    bkg = rng.normal(0.0, 1.0, size=n_pts)
    sap_x = rng.normal(0.0, 0.01, size=n_pts)
    sap_y = rng.normal(0.0, 0.01, size=n_pts)
    bad = np.zeros(n_pts, dtype=bool)
    edge_dist_hr = np.minimum(t - t[0], t[-1] - t) * 24.0
    bad |= edge_dist_hr < 12.0
    min_gap_dist_hr = np.full(n_pts, 100.0, dtype=np.float64)
    return {
        "sector": sector,
        "t": t,
        "det_flux": det_flux,
        "det_err": det_err,
        "sap_flux": sap_flux,
        "bkg": bkg,
        "sap_x": sap_x,
        "sap_y": sap_y,
        "bad": bad,
        "edge_dist_hr": edge_dist_hr,
        "min_gap_dist_hr": min_gap_dist_hr,
        "cadence_days": cadence_days,
        "meta": {"SECTOR": sector},
    }


def _make_lc_bundle(segments: list[dict], *, tic: int = 99887766) -> dict:
    return {
        "tic": tic,
        "ra_deg": 95.0,
        "dec_deg": -68.0,
        "tmag": 11.4,
        "teff": 3650.0,
        "radius_rsun": 0.45,
        "gaia_id": "465012345678901234",
        "pmra": 15.0,
        "pmdec": -10.0,
        "dist_pc": 38.0,
        "segments": segments,
    }


def _clean_tpf_result(cand: dict, **kwargs) -> dict:
    return {
        "tpf_sector": 97,
        "tpf_offset_px": 0.12,
        "tpf_offset_arcsec": 2.52,
        "tpf_diff_snr": 12.5,
        "tpf_ra_deg": float(cand.get("ra_deg", 95.0)),
        "tpf_dec_deg": float(cand.get("dec_deg", -68.0)),
        "tpf_flag": "ON-TARGET",
    }


def _clean_simbad_fn(sess, ra_deg, dec_deg, **kwargs) -> dict:
    return {
        "status": "OK",
        "simbad_status": "OK",
        "main_id": "NOT_IN_SIMBAD",
        "otype": "",
        "sep_arcsec": np.nan,
    }


def _clean_gaia_fn(sess, ra_deg, dec_deg, **kwargs) -> tuple[dict, pd.DataFrame]:
    meta = {
        "gaia_status": "OK",
        "gaia_source_id": "465012345678901234",
        "gaia_ruwe": 1.04,
        "gaia_gmag": 11.9,
        "gaia_mg": 8.9,
        "gaia_bprp": 2.1,
        "gaia_bright_nb_21arcsec": 0,
        "gaia_bright_nb_42arcsec": 0,
        "gaia_worst_nb": "",
    }
    return meta, pd.DataFrame()


def _clean_exofop_fn(sess, tic_id) -> str:
    return "TOI=0,cTOI=0"


class TestTransitSearch(unittest.TestCase):
    def test_detrend_2pass_preserves_transit_depth(self):
        from qlp_exoplanet_hunt.transit_search import detrend_2pass_qlp

        cadence_days = 200.0 / 86400.0
        n_pts = int(round(27.0 / cadence_days))
        t = 3500.0 + np.arange(n_pts, dtype=np.float64) * cadence_days
        # Smooth stellar variability (~0.8% amplitude over 4-day period) + 4000 ppm transits
        stellar = 1.0 + 0.004 * np.sin(2.0 * np.pi * (t - 3500.0) / 4.2)
        dip = _box_transit_model(t, epoch=3502.5, period=5.1, duration_d=3.0 / 24.0, depth=0.004)
        flux = stellar * (1.0 - dip)

        detrended, trend_ptp = detrend_2pass_qlp(t, flux, cadence_days)
        self.assertGreater(trend_ptp, 0.004)
        oot = dip == 0.0
        oot_med = float(np.median(detrended[oot]))
        oot_sigma = float(1.4826 * np.median(np.abs(detrended[oot] - oot_med)))
        self.assertLess(oot_sigma, 0.001)
        in_tr = dip > 0.003
        measured_depth = 1.0 - float(np.median(detrended[in_tr]))
        self.assertAlmostEqual(measured_depth, 0.004, delta=0.0008)

    def test_search_transits_rejects_high_amplitude_rotator(self):
        from qlp_exoplanet_hunt.transit_search import search_transits

        seg = _make_segment(sector=97, t0=3500.0, span_days=27.0, noise_ppm=300.0)
        # 5% peak-to-peak fast stellar rotation (> 3% threshold)
        rot = 1.0 + 0.025 * np.sin(2.0 * np.pi * (seg["t"] - 3500.0) / 0.85)
        seg["det_flux"] *= rot
        seg["sap_flux"] *= rot
        cand = search_transits(_make_lc_bundle([seg]))
        self.assertIsNone(cand)

    def test_search_transits_short_period_54d_stitched_baseline(self):
        from qlp_exoplanet_hunt.transit_search import search_transits

        p_true = 0.6123
        dur_d = 1.6 / 24.0
        depth = 0.0055
        seg1 = _make_segment(sector=97, t0=3500.0, span_days=27.0, noise_ppm=350.0, seed=11)
        seg2 = _make_segment(sector=98, t0=3527.5, span_days=27.0, noise_ppm=350.0, seed=12)
        for seg in (seg1, seg2):
            dip = _box_transit_model(seg["t"], epoch=3501.2, period=p_true, duration_d=dur_d, depth=depth)
            seg["det_flux"] -= dip
            seg["sap_flux"] -= dip

        cand = search_transits(_make_lc_bundle([seg1, seg2]))
        self.assertIsNotNone(cand)
        self.assertEqual(cand["transit_type"], "MULTI-TRANSIT")
        self.assertAlmostEqual(cand["period_d"], p_true, delta=0.005)
        self.assertGreaterEqual(cand["bls_sde"], 7.0)
        self.assertGreaterEqual(cand["snr"], 8.0)

    def test_search_transits_harmonic_2p_eb_promotion(self):
        from qlp_exoplanet_hunt.transit_search import search_transits

        # True EB period = 2.4 d with primary (1.0%) and secondary at phase 0.5 (0.4%)
        # BLS peaks near 1.2 d; harmonic 2*P check must promote to ~2.4 d!
        p_true = 2.40
        dur_d = 2.2 / 24.0
        seg1 = _make_segment(sector=97, t0=3500.0, span_days=27.0, noise_ppm=300.0, seed=21)
        seg2 = _make_segment(sector=98, t0=3527.5, span_days=27.0, noise_ppm=300.0, seed=22)
        for seg in (seg1, seg2):
            dip = _box_transit_model(
                seg["t"],
                epoch=3501.5,
                period=p_true,
                duration_d=dur_d,
                depth=0.010,
                sec_depth=0.004,
            )
            seg["det_flux"] -= dip
            seg["sap_flux"] -= dip

        cand = search_transits(_make_lc_bundle([seg1, seg2]))
        self.assertIsNotNone(cand)
        self.assertEqual(cand["transit_type"], "MULTI-TRANSIT")
        self.assertAlmostEqual(cand["period_d"], p_true, delta=0.05)

    def test_find_dip_peaks_and_multi_dip_promotion(self):
        from qlp_exoplanet_hunt.transit_search import find_dip_peaks, search_transits

        seg = _make_segment(sector=97, t0=3500.0, span_days=27.0, noise_ppm=300.0, seed=31)
        # Inject two dips separated by 23.0 d (> p_max = 0.85 * 27 = 22.95 d)
        dip1 = _box_transit_model(seg["t"], epoch=3502.0, period=None, duration_d=3.0 / 24.0, depth=0.008)
        dip2 = _box_transit_model(seg["t"], epoch=3525.0, period=None, duration_d=3.0 / 24.0, depth=0.008)
        seg["det_flux"] -= (dip1 + dip2)
        seg["sap_flux"] -= (dip1 + dip2)

        peaks = find_dip_peaks(seg["t"], 1.0 - seg["det_flux"], seg["bad"], min_depth=0.003, min_sep_days=0.45)
        self.assertGreaterEqual(len(peaks), 2)

        cand = search_transits(_make_lc_bundle([seg]))
        # Must NOT slip through as SINGLE-TRANSIT when >= 2 clean dips are present
        if cand is not None:
            self.assertEqual(cand["transit_type"], "MULTI-TRANSIT")

    def test_search_transits_true_single_transit_nan_bls_sde(self):
        from qlp_exoplanet_hunt.transit_search import search_transits

        seg = _make_segment(sector=97, t0=3500.0, span_days=27.0, noise_ppm=300.0, seed=41)
        dip = _box_transit_model(seg["t"], epoch=3513.5, period=None, duration_d=4.5 / 24.0, depth=0.007)
        seg["det_flux"] -= dip
        seg["sap_flux"] -= dip

        cand = search_transits(_make_lc_bundle([seg]))
        self.assertIsNotNone(cand)
        self.assertEqual(cand["transit_type"], "SINGLE-TRANSIT")
        self.assertEqual(cand["n_transits"], 1)
        self.assertTrue(math.isnan(cand["bls_sde"]))


class TestHardenedVetting(unittest.TestCase):
    def _build_clean_multi_cand(self, *, seed: int = 77) -> dict:
        from qlp_exoplanet_hunt.transit_search import search_transits

        p_true = 3.25
        dur_d = 2.4 / 24.0
        depth = 0.0045
        seg1 = _make_segment(sector=97, t0=3500.0, span_days=27.0, noise_ppm=300.0, seed=seed)
        seg2 = _make_segment(sector=98, t0=3527.5, span_days=27.0, noise_ppm=300.0, seed=seed + 1)
        for seg in (seg1, seg2):
            dip = _box_transit_model(seg["t"], epoch=3502.0, period=p_true, duration_d=dur_d, depth=depth)
            seg["det_flux"] -= dip
            seg["sap_flux"] -= dip

        cand = search_transits(_make_lc_bundle([seg1, seg2]))
        assert cand is not None
        return cand

    def _run_vet(self, cand: dict, **overrides) -> dict:
        from qlp_exoplanet_hunt.vetting import vet_candidate

        sess = MagicMock()
        kwargs = {
            "sess": sess,
            "tpf_runner": _clean_tpf_result,
            "simbad_fn": _clean_simbad_fn,
            "gaia_fn": _clean_gaia_fn,
            "exofop_page_fn": _clean_exofop_fn,
        }
        kwargs.update(overrides)
        return vet_candidate(cand, **kwargs)

    def _mutate_stitched_flux(
        self,
        cand: dict,
        *,
        det_flux_fn=None,
        sap_flux_fn=None,
        bkg_fn=None,
        sap_x_fn=None,
        sap_y_fn=None,
    ) -> None:
        """Apply mutations consistently to both stitched lc_bundle arrays and segments."""
        lcb = cand["lc_bundle"]
        targets = []
        if "t" in lcb:
            targets.append(lcb)
        for seg in lcb.get("segments", []):
            targets.append(seg)
        for obj in targets:
            t = obj["t"]
            if det_flux_fn is not None:
                obj["det_flux"] = det_flux_fn(t, obj["det_flux"])
            if sap_flux_fn is not None:
                obj["sap_flux"] = sap_flux_fn(t, obj["sap_flux"])
            if bkg_fn is not None:
                obj["bkg"] = bkg_fn(t, obj["bkg"])
            if sap_x_fn is not None:
                obj["sap_x"] = sap_x_fn(t, obj["sap_x"])
            if sap_y_fn is not None:
                obj["sap_y"] = sap_y_fn(t, obj["sap_y"])

    def test_clean_on_target_planet_passes_all_11_gates(self):
        cand = self._build_clean_multi_cand()
        res = self._run_vet(cand)
        self.assertEqual(res["vet_status"], "PASS", f"Expected PASS, got reject_reasons={res.get('reject_reasons')}")
        self.assertEqual(res["reject_reasons"], "")

    def test_gate1_host_out_of_range_and_nan(self):
        for bad_meta in (
            {"tmag": 13.8},
            {"tmag": 8.5},
            {"teff": 4900.0},
            {"radius_rsun": 0.85},
            {"radius_rsun": 0.05},
            {"tmag": np.nan},
            {"teff": np.nan},
            {"radius_rsun": np.nan},
        ):
            cand = copy.deepcopy(self._build_clean_multi_cand())
            cand.update(bad_meta)
            cand["lc_bundle"].update(bad_meta)
            res = self._run_vet(cand)
            self.assertEqual(res["vet_status"], "REJECT")
            self.assertIn("HOST_OUT_OF_RANGE", res["reject_reasons"])

    def test_gate2_depth_range_and_large_rp(self):
        # Shallow < 500 ppm
        cand_shallow = self._build_clean_multi_cand()
        cand_shallow["depth_ppm"] = 300.0
        self._mutate_stitched_flux(
            cand_shallow,
            det_flux_fn=lambda t, f: 1.0 - 0.06 * (1.0 - f),
            sap_flux_fn=lambda t, f: 1.0 - 0.06 * (1.0 - f),
        )
        res = self._run_vet(cand_shallow)
        self.assertEqual(res["vet_status"], "REJECT")
        self.assertIn("DEPTH_RANGE", res["reject_reasons"])

        # Deep > 30000 ppm and Large Rp > 22 R_earth
        cand_deep = self._build_clean_multi_cand()
        cand_deep["radius_rsun"] = 0.78
        cand_deep["lc_bundle"]["radius_rsun"] = 0.78
        dip_big = lambda t, f: 1.0 - _box_transit_model(
            t, epoch=cand_deep["epoch_btjd"], period=cand_deep["period_d"],
            duration_d=cand_deep["duration_hr"] / 24.0, depth=0.070,
        )
        self._mutate_stitched_flux(cand_deep, det_flux_fn=dip_big, sap_flux_fn=dip_big)
        res_deep = self._run_vet(cand_deep)
        self.assertEqual(res_deep["vet_status"], "REJECT")
        self.assertTrue(
            "DEPTH_RANGE" in res_deep["reject_reasons"] or "LARGE_RP" in res_deep["reject_reasons"]
        )

    def test_gate3_sap_mismatch_and_nan(self):
        cand = self._build_clean_multi_cand()
        # Wipe transit out of sap_flux -> SAP_MISMATCH
        self._mutate_stitched_flux(cand, sap_flux_fn=lambda t, f: np.ones_like(t))
        res = self._run_vet(cand)
        self.assertEqual(res["vet_status"], "REJECT")
        self.assertIn("SAP_MISMATCH", res["reject_reasons"])

        # All-NaN sap_flux -> fail-closed SAP_MISMATCH
        cand_nan = self._build_clean_multi_cand()
        self._mutate_stitched_flux(cand_nan, sap_flux_fn=lambda t, f: np.full_like(t, np.nan))
        res_nan = self._run_vet(cand_nan)
        self.assertEqual(res_nan["vet_status"], "REJECT")
        self.assertIn("SAP_MISMATCH", res_nan["reject_reasons"])

    def test_gate4_bkg_spike_oot_step_pulsator_and_nan_bkg(self):
        # BKG_SPIKE during transits
        cand_bkg = self._build_clean_multi_cand()
        ep = cand_bkg["epoch_btjd"]
        per = cand_bkg["period_d"]
        dur_d = cand_bkg["duration_hr"] / 24.0

        def bkg_spiker(t, b):
            dt = (t - ep) - np.round((t - ep) / per) * per
            out = b.copy()
            out[np.abs(dt) <= 0.5 * dur_d] += 25.0
            return out

        self._mutate_stitched_flux(cand_bkg, bkg_fn=bkg_spiker)
        res_bkg = self._run_vet(cand_bkg)
        self.assertEqual(res_bkg["vet_status"], "REJECT")
        self.assertIn("BKG_SPIKE", res_bkg["reject_reasons"])

        # Fail-closed all-NaN bkg -> MUST NOT PASS
        cand_nan_bkg = self._build_clean_multi_cand()
        self._mutate_stitched_flux(cand_nan_bkg, bkg_fn=lambda t, b: np.full_like(t, np.nan))
        res_nan_bkg = self._run_vet(cand_nan_bkg)
        self.assertEqual(res_nan_bkg["vet_status"], "REJECT")

        # OOT_STEP: step jump right across transit window (before vs after)
        cand_step = self._build_clean_multi_cand()

        def step_injector(t, f):
            dt = (t - ep) - np.round((t - ep) / per) * per
            out = f.copy()
            out[(dt > 0.6 * dur_d) & (dt < 0.7)] += 0.0045
            return out

        self._mutate_stitched_flux(cand_step, det_flux_fn=step_injector, sap_flux_fn=step_injector)
        res_step = self._run_vet(cand_step)
        self.assertEqual(res_step["vet_status"], "REJECT")
        self.assertIn("OOT_STEP", res_step["reject_reasons"])

        # PULSATOR: strong upward spike/oscillation comparable to transit depth
        cand_puls = self._build_clean_multi_cand()

        def puls_injector(t, f):
            dt = (t - ep) - np.round((t - ep) / per) * per
            out = f.copy()
            out[(dt > 0.15) & (dt < 0.15 + dur_d)] += 0.006
            return out

        self._mutate_stitched_flux(cand_puls, det_flux_fn=puls_injector, sap_flux_fn=puls_injector)
        res_puls = self._run_vet(cand_puls)
        self.assertEqual(res_puls["vet_status"], "REJECT")
        self.assertIn("PULSATOR", res_puls["reject_reasons"])

    def test_gate5_v_shape_and_asymmetric(self):
        # V-shape grazing EB (evaluated at injected transit duration)
        cand_v = self._build_clean_multi_cand(seed=51)
        ep = cand_v["epoch_btjd"]
        per = cand_v["period_d"]
        cand_v["duration_hr"] = 4.0
        dur_d = 4.0 / 24.0
        rng = np.random.default_rng(510)

        def v_profile(t, _f):
            dt = (t - ep) - np.round((t - ep) / per) * per
            half_w = 0.5 * dur_d
            in_tr = np.abs(dt) <= half_w
            dip = np.zeros_like(t, dtype=np.float64)
            dip[in_tr] = 0.015 * np.clip(1.0 - np.abs(dt[in_tr]) / half_w, 0.0, 1.0) ** 2.8
            return 1.0 - dip + rng.normal(0.0, 250e-6, size=len(t))

        self._mutate_stitched_flux(cand_v, det_flux_fn=v_profile, sap_flux_fn=v_profile)
        res_v = self._run_vet(cand_v)
        self.assertEqual(res_v["vet_status"], "REJECT")
        self.assertIn("V_SHAPE", res_v["reject_reasons"])

        # Asymmetric flare/dip (evaluated at injected transit duration)
        cand_a = self._build_clean_multi_cand(seed=53)
        ep_a = cand_a["epoch_btjd"]
        per_a = cand_a["period_d"]
        cand_a["duration_hr"] = 3.5
        dur_a = 3.5 / 24.0
        rng_a = np.random.default_rng(530)

        def asym_profile(t, _f):
            return 1.0 - _box_transit_model(
                t, epoch=ep_a, period=per_a, duration_d=dur_a, depth=0.012, asymmetric=True
            ) + rng_a.normal(0.0, 250e-6, size=len(t))

        self._mutate_stitched_flux(cand_a, det_flux_fn=asym_profile, sap_flux_fn=asym_profile)
        res_a = self._run_vet(cand_a)
        self.assertEqual(res_a["vet_status"], "REJECT")
        self.assertIn("ASYMMETRIC", res_a["reject_reasons"])

    def test_gate6_odd_even_and_gate7_sec_eclipse(self):
        from qlp_exoplanet_hunt.transit_search import search_transits

        # Gate 6: Odd/Even depth mismatch (odd=0.008, even=0.003) at period 3.25 d
        cand_oe = self._build_clean_multi_cand(seed=61)
        ep_oe = cand_oe["epoch_btjd"]
        per_oe = cand_oe["period_d"]
        dur_oe = cand_oe["duration_hr"] / 24.0
        rng_oe = np.random.default_rng(610)

        def oe_profile(t, _f):
            return 1.0 - _box_transit_model(
                t, epoch=ep_oe, period=per_oe, duration_d=dur_oe,
                depth=0.0055, odd_depth=0.008, even_depth=0.003,
            ) + rng_oe.normal(0.0, 250e-6, size=len(t))

        self._mutate_stitched_flux(cand_oe, det_flux_fn=oe_profile, sap_flux_fn=oe_profile)
        res_oe = self._run_vet(cand_oe)
        self.assertEqual(res_oe["vet_status"], "REJECT")
        self.assertIn("ODD_EVEN", res_oe["reject_reasons"])

        # Gate 7: Phase-0.5 secondary eclipse
        seg5 = _make_segment(sector=97, t0=3500.0, span_days=27.0, noise_ppm=250.0, seed=65)
        seg6 = _make_segment(sector=98, t0=3527.5, span_days=27.0, noise_ppm=250.0, seed=66)
        for seg in (seg5, seg6):
            dip = _box_transit_model(
                seg["t"], epoch=3502.0, period=3.4, duration_d=2.4 / 24.0,
                depth=0.008, sec_depth=0.0035,
            )
            seg["det_flux"] -= dip
            seg["sap_flux"] -= dip
        cand_sec = search_transits(_make_lc_bundle([seg5, seg6]))
        assert cand_sec is not None
        res_sec = self._run_vet(cand_sec)
        self.assertEqual(res_sec["vet_status"], "REJECT")
        self.assertIn("SEC_ECLIPSE", res_sec["reject_reasons"])

    def test_gate8_qlp_centroid_and_nan_deferral(self):
        cand = self._build_clean_multi_cand()
        ep = cand["epoch_btjd"]
        per = cand["period_d"]
        dur_d = cand["duration_hr"] / 24.0

        def shift_x(t, sx):
            dt = (t - ep) - np.round((t - ep) / per) * per
            out = sx.copy()
            out[np.abs(dt) <= 0.45 * dur_d] += 0.25
            return out

        self._mutate_stitched_flux(cand, sap_x_fn=shift_x)
        res = self._run_vet(cand)
        self.assertEqual(res["vet_status"], "REJECT")
        self.assertIn("QLP_CENTROID", res["reject_reasons"])

        # Missing/NaN SAP_X/Y defers to Gate 11 TESSCut -> clean TPF still passes!
        cand_nan_xy = self._build_clean_multi_cand()
        self._mutate_stitched_flux(
            cand_nan_xy,
            sap_x_fn=lambda t, sx: np.full_like(t, np.nan),
            sap_y_fn=lambda t, sy: np.full_like(t, np.nan),
        )
        res_defer = self._run_vet(cand_nan_xy)
        self.assertEqual(res_defer["vet_status"], "PASS")

    def test_gate9_exofop_and_gate10_simbad(self):
        # Gate 9: KNOWN_EXOFOP
        cand = self._build_clean_multi_cand()
        res_toi = self._run_vet(cand, exofop_page_fn=lambda s, tid: "TOI=1,cTOI=0")
        self.assertEqual(res_toi["vet_status"], "REJECT")
        self.assertIn("KNOWN_EXOFOP", res_toi["reject_reasons"])

        res_exo_err = self._run_vet(cand, exofop_page_fn=lambda s, tid: "ERROR")
        self.assertEqual(res_exo_err["vet_status"], "REJECT")
        self.assertIn("KNOWN_EXOFOP", res_exo_err["reject_reasons"])

        # Gate 10: SIMBAD_KNOWN & SIMBAD_ERR
        for bad_otype in ("EB*", "Algol", "V*", "Pl"):
            res_sim = self._run_vet(
                cand,
                simbad_fn=lambda s, r, d, ot=bad_otype: {
                    "status": "OK", "simbad_status": "OK",
                    "main_id": "V* XYZ", "otype": ot, "sep_arcsec": 0.5,
                },
            )
            self.assertEqual(res_sim["vet_status"], "REJECT")
            self.assertIn("SIMBAD_KNOWN", res_sim["reject_reasons"])

        res_sim_err = self._run_vet(
            cand,
            simbad_fn=lambda s, r, d: {
                "status": "ERROR", "simbad_status": "ERROR",
                "main_id": "", "otype": "", "sep_arcsec": np.nan,
            },
        )
        self.assertEqual(res_sim_err["vet_status"], "REJECT")
        self.assertIn("SIMBAD_ERR", res_sim_err["reject_reasons"])

    def test_gate11_gaia_and_tpf_and_fail_closed_nans(self):
        cand = self._build_clean_multi_cand()

        # GAIA_ERR
        res_gerr = self._run_vet(
            cand,
            gaia_fn=lambda s, r, d, **kw: ({"gaia_status": "UNAVAILABLE"}, pd.DataFrame()),
        )
        self.assertEqual(res_gerr["vet_status"], "REJECT")
        self.assertIn("GAIA_ERR", res_gerr["reject_reasons"])

        # GAIA_GIANT
        def gaia_giant(s, r, d, **kw):
            m, df = _clean_gaia_fn(s, r, d)
            m["gaia_mg"] = 1.5
            return m, df

        res_giant = self._run_vet(cand, gaia_fn=gaia_giant)
        self.assertEqual(res_giant["vet_status"], "REJECT")
        self.assertIn("GAIA_GIANT", res_giant["reject_reasons"])

        # GAIA_RUWE
        def gaia_ruwe(s, r, d, **kw):
            m, df = _clean_gaia_fn(s, r, d)
            m["gaia_ruwe"] = 3.2
            return m, df

        res_ruwe = self._run_vet(cand, gaia_fn=gaia_ruwe)
        self.assertEqual(res_ruwe["vet_status"], "REJECT")
        self.assertIn("GAIA_RUWE", res_ruwe["reject_reasons"])

        # GAIA_NEB (bright neighbor <21" with dG < 2.5 when tpf_offset_px = 0.42 > 0.35)
        def gaia_neb(s, r, d, **kw):
            m, _ = _clean_gaia_fn(s, r, d)
            m["gaia_bright_nb_21arcsec"] = 1
            m["gaia_worst_nb"] = "dG=1.0@8.0arcsec"
            nb_df = pd.DataFrame([{"sep_arcsec": 8.0, "phot_g_mean_mag": 12.9, "dG": 1.0}])
            return m, nb_df

        def tpf_042(c, **kw):
            r = _clean_tpf_result(c)
            r["tpf_offset_px"] = 0.42
            return r

        res_neb = self._run_vet(cand, gaia_fn=gaia_neb, tpf_runner=tpf_042)
        self.assertEqual(res_neb["vet_status"], "REJECT")
        self.assertIn("GAIA_NEB", res_neb["reject_reasons"])

        # TPF_OFFSET
        def tpf_off(c, **kw):
            r = _clean_tpf_result(c)
            r["tpf_offset_px"] = 0.72
            r["tpf_flag"] = "OFF-TARGET"
            return r

        res_off = self._run_vet(cand, tpf_runner=tpf_off)
        self.assertEqual(res_off["vet_status"], "REJECT")
        self.assertIn("TPF_OFFSET", res_off["reject_reasons"])

        # TPF_LOW_SNR
        def tpf_low(c, **kw):
            r = _clean_tpf_result(c)
            r["tpf_diff_snr"] = 2.1
            r["tpf_flag"] = "LOW-SNR"
            return r

        res_low = self._run_vet(cand, tpf_runner=tpf_low)
        self.assertEqual(res_low["vet_status"], "REJECT")
        self.assertIn("TPF_LOW_SNR", res_low["reject_reasons"])

        # Fail-closed NaN TPF metrics MUST NOT PASS
        def tpf_nan(c, **kw):
            r = _clean_tpf_result(c)
            r["tpf_offset_px"] = np.nan
            r["tpf_diff_snr"] = np.nan
            r["tpf_flag"] = "UNAVAILABLE"
            return r

        res_tpf_nan = self._run_vet(cand, tpf_runner=tpf_nan)
        self.assertEqual(res_tpf_nan["vet_status"], "REJECT")

    def test_gate4_brief_mdwarf_flare_passes_while_pulsator_and_phase_locked_lobe_reject(self):
        from qlp_exoplanet_hunt.transit_search import search_transits

        p_true = 3.25
        dur_d = 2.4 / 24.0
        depth = 0.0020
        cadence_200s = 200.0 / 86400.0
        seg1 = _make_segment(sector=97, t0=3500.0, span_days=27.0, cadence_days=cadence_200s, noise_ppm=220.0, seed=101)
        seg2 = _make_segment(sector=98, t0=3527.5, span_days=27.0, cadence_days=cadence_200s, noise_ppm=220.0, seed=102)
        for seg in (seg1, seg2):
            dip = _box_transit_model(seg["t"], epoch=3502.0, period=p_true, duration_d=dur_d, depth=depth)
            seg["det_flux"] -= dip
            seg["sap_flux"] -= dip

        base_cand = search_transits(_make_lc_bundle([seg1, seg2]))
        assert base_cand is not None

        # 1. Brief M-dwarf flare (+8%, 3 cadences = 10 min < 0.45 * 2.4 hr) must PASS PULSATOR
        cand_flare = copy.deepcopy(base_cand)

        def add_brief_flare(t, f):
            out = f.copy()
            # 3-cadence (10 min) flare near t=3510.2 (away from transit at 3502 + k*3.25)
            idx = int(np.argmin(np.abs(t - 3510.2)))
            out[idx : idx + 3] += 0.08
            return out

        self._mutate_stitched_flux(cand_flare, det_flux_fn=add_brief_flare, sap_flux_fn=add_brief_flare)
        res_flare = self._run_vet(cand_flare)
        self.assertEqual(res_flare["vet_status"], "PASS", f"Brief flare falsely rejected: {res_flare['reject_reasons']}")
        self.assertNotIn("PULSATOR", res_flare["reject_reasons"])

        # 2. Continuous sinusoidal pulsator must REJECT PULSATOR
        cand_sin = copy.deepcopy(base_cand)

        def add_sin_pulsator(t, f):
            return f + 0.0025 * np.sin(2.0 * np.pi * (t - 3500.0) / 0.35)

        self._mutate_stitched_flux(cand_sin, det_flux_fn=add_sin_pulsator, sap_flux_fn=add_sin_pulsator)
        res_sin = self._run_vet(cand_sin)
        self.assertEqual(res_sin["vet_status"], "REJECT")
        self.assertIn("PULSATOR", res_sin["reject_reasons"])

        # 3. Coherent phase-locked upward lobe (> 0.45 * dur_d) must REJECT PULSATOR
        cand_lobe = copy.deepcopy(base_cand)
        ep = cand_lobe["epoch_btjd"]
        per = cand_lobe["period_d"]

        def add_phase_lobe(t, f):
            dt = (t - ep) - np.round((t - ep) / per) * per
            out = f.copy()
            out[(dt >= 0.20) & (dt <= 0.20 + 0.7 * dur_d)] += 0.0025
            return out

        self._mutate_stitched_flux(cand_lobe, det_flux_fn=add_phase_lobe, sap_flux_fn=add_phase_lobe)
        res_lobe = self._run_vet(cand_lobe)
        self.assertEqual(res_lobe["vet_status"], "REJECT")
        self.assertIn("PULSATOR", res_lobe["reject_reasons"])

    def test_gate4_smooth_orbital_bkg_ramp_passes_while_short_spike_rejects(self):
        cand_ramp = copy.deepcopy(self._build_clean_multi_cand(seed=77))

        def add_orbital_ramp(t, b):
            return b + 300.0 * ((t - np.median(t)) / 13.7) + 20.0 * np.sin(2.0 * np.pi * (t - 3500.0) / 13.7)

        self._mutate_stitched_flux(cand_ramp, bkg_fn=add_orbital_ramp)
        res_ramp = self._run_vet(cand_ramp)
        self.assertEqual(res_ramp["vet_status"], "PASS", f"Orbital BKG ramp falsely rejected: {res_ramp['reject_reasons']}")
        self.assertNotIn("BKG_SPIKE", res_ramp["reject_reasons"])

        # Short (< 1 d) asteroid/scattered-light spike on top of the same 13.7d ramp must REJECT BKG_SPIKE
        cand_spike = copy.deepcopy(self._build_clean_multi_cand(seed=77))
        ep = cand_spike["epoch_btjd"]
        per = cand_spike["period_d"]
        dur_d = cand_spike["duration_hr"] / 24.0

        def add_ramp_plus_short_spike(t, b):
            dt = (t - ep) - np.round((t - ep) / per) * per
            spike = 40.0 * np.exp(-0.5 * (dt / (0.4 * dur_d)) ** 2)
            return add_orbital_ramp(t, b) + spike

        self._mutate_stitched_flux(cand_spike, bkg_fn=add_ramp_plus_short_spike)
        res_spike = self._run_vet(cand_spike)
        self.assertEqual(res_spike["vet_status"], "REJECT")
        self.assertIn("BKG_SPIKE", res_spike["reject_reasons"])


if __name__ == "__main__":
    unittest.main()
