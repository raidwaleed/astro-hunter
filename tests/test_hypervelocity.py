"""Offline acceptance & unit tests for Track 3: discovery_pipeline.tracks.hypervelocity."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from astropy.io import fits
import numpy as np
import pandas as pd

from discovery_pipeline.common.config import propagate_coordinates
from discovery_pipeline.common.cutouts import extract_fits_epoch
from discovery_pipeline.common.schemas import (
    validate_query_funnel,
    validate_track_result,
    validate_vetted_csv,
    validate_vetting_audit,
)
from discovery_pipeline.common.tap_client import ChunkedQueryResult
from discovery_pipeline.tracks import hypervelocity
from tests.fixtures.synthetic import make_point_source_image


class TestHypervelocityCoreFunctions(unittest.TestCase):
    """Test Track 3 kinematics, sanity cuts, Galactocentric tiering, SIMBAD PM matching, and saturation."""

    def test_kinematics_and_wd_locus(self) -> None:
        kin = hypervelocity.compute_kinematics(
            {
                "parallax": 0.4,
                "parallax_error": 0.03,
                "pmra": 30.0,
                "pmdec": 40.0,
                "phot_g_mean_mag": 17.0,
                "bp_rp": 0.6,
            }
        )
        # v_tan = 4.740470463533348 * 50 / 0.4 = 592.5588
        self.assertAlmostEqual(kin["v_tan_km_s"], 592.5588, delta=0.01)
        self.assertAlmostEqual(kin["v_tan_low1sig_km_s"], 551.2175, delta=0.01)
        self.assertAlmostEqual(kin["v_tan_zp_km_s"], 551.2175, delta=0.01)
        self.assertFalse(kin["is_wd_locus"])

        # WD locus check: M_G = 16.0 + 5*log10(0.1) = 11.0 > 10 + 2.6*0.1 = 10.26
        kin_wd = hypervelocity.compute_kinematics(
            {
                "parallax": 10.0,
                "parallax_error": 0.1,
                "pmra": 900.0,
                "pmdec": 400.0,
                "phot_g_mean_mag": 16.0,
                "bp_rp": 0.1,
            }
        )
        self.assertTrue(kin_wd["is_wd_locus"])

    def test_astrometric_sanity_and_riello_cuts(self) -> None:
        good = {
            "ra": 195.0,
            "dec": 40.0,
            "l": 100.0,
            "b": 77.0,
            "parallax": 0.45,
            "parallax_error": 0.035,
            "parallax_over_error": 12.85,
            "pmra": 40.0,
            "pmdec": -30.0,
            "ruwe": 1.05,
            "astrometric_params_solved": 31,
            "visibility_periods_used": 18,
            "astrometric_matched_transits": 24,
            "astrometric_excess_noise": 0.2,
            "astrometric_excess_noise_sig": 0.8,
            "ipd_frac_multi_peak": 0,
            "ipd_gof_harmonic_amplitude": 0.03,
            "duplicated_source": False,
            "phot_g_mean_mag": 16.5,
            "bp_rp": 0.7,
            "phot_bp_rp_excess_factor": 1.20,
        }
        ok, reasons, _ = hypervelocity.passes_astrometric_sanity(good)
        self.assertTrue(ok, msg=f"Unexpected sanity failure: {reasons}")

        # bp_rp=None guard passes when other flags are good
        ok_null, _, _ = hypervelocity.passes_astrometric_sanity(dict(good, bp_rp=None, phot_bp_rp_excess_factor=None))
        self.assertTrue(ok_null)

        # RUWE >= 1.4 rejected
        ok_ruwe, r_ruwe, _ = hypervelocity.passes_astrometric_sanity(dict(good, ruwe=1.4))
        self.assertFalse(ok_ruwe)
        self.assertIn("ruwe_ge_1.4", r_ruwe)

        # |b| <= 15 rejected
        ok_b, r_b, _ = hypervelocity.passes_astrometric_sanity(dict(good, b=10.0))
        self.assertFalse(ok_b)
        self.assertIn("abs_galactic_b_le_15", r_b)

        # Zero-point check for small parallax (< 0.5 mas):
        # plx=0.12, pm=12 -> v_tan=474, v_tan_zp = 4.74*12/0.15 = 379.2 <= 400 -> rejected
        ok_zp, r_zp, _ = hypervelocity.passes_astrometric_sanity(
            dict(good, parallax=0.12, parallax_error=0.01, parallax_over_error=12.0, pmra=12.0, pmdec=0.0)
        )
        self.assertFalse(ok_zp)
        self.assertIn("v_tan_zp_le_400_for_small_parallax", r_zp)

    def test_galactocentric_tiering_and_portal_routing(self) -> None:
        vgal = hypervelocity.compute_v_gal_min(
            ra_deg=195.0,
            dec_deg=40.0,
            pmra_mas_yr=55.0,
            pmdec_mas_yr=-45.0,
            parallax_mas=0.35,
        )
        self.assertGreater(vgal["v_gal_min_km_s"], 500.0)
        self.assertEqual(vgal["velocity_tier"], "GALACTIC_ESCAPE_TIER")
        self.assertFalse(vgal["used_measured_rv"])

        self.assertEqual(
            hypervelocity.determine_portal_routing(True),
            ("BACKYARD_WORLDS_WD", "GAIA_SIMBAD_FOLLOWUP_DOSSIER"),
        )
        self.assertEqual(
            hypervelocity.determine_portal_routing(False),
            ("GAIA_SIMBAD_FOLLOWUP_DOSSIER", ""),
        )

    def test_simbad_5arcsec_and_15arcsec_high_pm_exclusion(self) -> None:
        ra16, dec16 = 180.0, 0.0
        ra00, dec00 = propagate_coordinates(
            ra16, dec16, pmra_mas_yr=500.0, pmdec_mas_yr=0.0, parallax_mas=5.0, from_epoch=2016.0, to_epoch=2000.0
        )

        # 1. No matches -> NOT_IN_SIMBAD
        res_none = hypervelocity.evaluate_simbad_matches(
            ra_j2016_deg=ra16,
            dec_j2016_deg=dec16,
            ra_j2000_deg=ra00,
            dec_j2000_deg=dec00,
            pmra_mas_yr=500.0,
            pmdec_mas_yr=0.0,
            parallax_mas=5.0,
            phot_g_mean_mag=16.0,
        )
        self.assertEqual(res_none["simbad_status"], "NOT_IN_SIMBAD")

        # 2. Match at 2" -> SIMBAD_KNOWN_EXCLUDED
        res_close = hypervelocity.evaluate_simbad_matches(
            ra_j2016_deg=ra16,
            dec_j2016_deg=dec16,
            ra_j2000_deg=ra00,
            dec_j2000_deg=dec00,
            pmra_mas_yr=500.0,
            pmdec_mas_yr=0.0,
            parallax_mas=5.0,
            phot_g_mean_mag=16.0,
            matches_j2016=[{"main_id": "HVS 99", "otype": "HVS", "ra": ra16 + 2.0 / 3600.0, "dec": dec16}],
        )
        self.assertEqual(res_close["simbad_status"], "SIMBAD_KNOWN_EXCLUDED")
        self.assertTrue(res_close["is_known_hvs_hint"])

        # 3. Match in 5"-15" at J1975.0 back-propagated position (pm=350 mas/yr -> 8.75" from J2000, 14.35" from J2016)
        ra16_pm, dec16_pm = 180.0, 0.0
        ra00_pm, dec00_pm = propagate_coordinates(
            ra16_pm, dec16_pm, pmra_mas_yr=350.0, pmdec_mas_yr=0.0, parallax_mas=5.0, from_epoch=2016.0, to_epoch=2000.0
        )
        ra75, dec75 = propagate_coordinates(
            ra16_pm, dec16_pm, pmra_mas_yr=350.0, pmdec_mas_yr=0.0, parallax_mas=5.0, from_epoch=2016.0, to_epoch=1975.0
        )
        res_pm = hypervelocity.evaluate_simbad_matches(
            ra_j2016_deg=ra16_pm,
            dec_j2016_deg=dec16_pm,
            ra_j2000_deg=ra00_pm,
            dec_j2000_deg=dec00_pm,
            pmra_mas_yr=350.0,
            pmdec_mas_yr=0.0,
            parallax_mas=5.0,
            phot_g_mean_mag=16.0,
            matches_j2000=[{"main_id": "LHS 999", "otype": "PM*", "ra": ra75, "dec": dec75}],
        )
        self.assertEqual(res_pm["simbad_status"], "SIMBAD_KNOWN_HIGH_PM_EXCLUDED")

        # 4. Unrelated star 10" east (off PM trajectory) -> NOT_IN_SIMBAD
        res_off = hypervelocity.evaluate_simbad_matches(
            ra_j2016_deg=ra16,
            dec_j2016_deg=dec16,
            ra_j2000_deg=ra00,
            dec_j2000_deg=dec00,
            pmra_mas_yr=500.0,
            pmdec_mas_yr=0.0,
            parallax_mas=5.0,
            phot_g_mean_mag=16.0,
            matches_j2016=[{"main_id": "BG Gal", "otype": "G", "ra": ra16 + 10.0 / 3600.0, "dec": dec16}],
        )
        self.assertEqual(res_off["simbad_status"], "NOT_IN_SIMBAD")

    def test_ls_core_saturation_hole_and_fits_epoch(self) -> None:
        ep, _ = extract_fits_epoch({"DATE-OBS": "1991-03-15"})
        self.assertAlmostEqual(ep, 1991.2, delta=0.05)

        clean = make_point_source_image(size=65, pixscale_arcsec=0.262, peak=500.0)
        self.assertFalse(hypervelocity._has_ls_core_saturation(clean, pixscale_arcsec=0.262))

        sat_hole = clean.copy()
        sat_hole[32, 32] = 0.0
        self.assertTrue(hypervelocity._has_ls_core_saturation(sat_hole, pixscale_arcsec=0.262))


class TestHypervelocityEndToEndMocked(unittest.TestCase):
    """Test hypervelocity.run_track() and main() offline (dry-run and mocked live path)."""

    def test_dry_run_and_main(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            rc = hypervelocity.main(["--output-dir", tmpdir, "--dry-run"])
            self.assertEqual(rc, 0)
            validate_query_funnel(json.loads((Path(tmpdir) / "query_funnel.json").read_text(encoding="utf-8")))
            validate_vetting_audit(json.loads((Path(tmpdir) / "vetting_audit.json").read_text(encoding="utf-8")))
            df = validate_vetted_csv(
                Path(tmpdir) / "vetted_candidates.csv",
                required_extra_columns=hypervelocity.TRACK_EXTRA_COLUMNS,
                require_vetted_status=True,
            )
            self.assertEqual(len(df), 0)

    def test_mocked_run_track_produces_vetted_and_known_control(self) -> None:
        gaia_rows = pd.DataFrame(
            [
                {
                    # Novel high-v_tan non-WD survivor
                    "source_id": "777001",
                    "ra": 195.0,
                    "dec": 40.0,
                    "l": 100.0,
                    "b": 77.0,
                    "parallax": 0.45,
                    "parallax_error": 0.035,
                    "parallax_over_error": 12.85,
                    "pmra": 45.0,
                    "pmra_error": 0.05,
                    "pmdec": -35.0,
                    "pmdec_error": 0.05,
                    "pm": 57.0,
                    "ruwe": 1.04,
                    "astrometric_params_solved": 31,
                    "visibility_periods_used": 18,
                    "astrometric_matched_transits": 24,
                    "astrometric_excess_noise": 0.1,
                    "astrometric_excess_noise_sig": 0.5,
                    "ipd_frac_multi_peak": 0,
                    "ipd_gof_harmonic_amplitude": 0.02,
                    "duplicated_source": False,
                    "phot_g_mean_mag": 16.5,
                    "bp_rp": 0.7,
                    "phot_bp_rp_excess_factor": 1.20,
                    "radial_velocity": np.nan,
                    "radial_velocity_error": np.nan,
                },
                {
                    # Known HVS control (in SIMBAD with otype='HVS')
                    "source_id": "777002",
                    "ra": 140.0,
                    "dec": 50.0,
                    "l": 168.0,
                    "b": 44.0,
                    "parallax": 0.50,
                    "parallax_error": 0.04,
                    "parallax_over_error": 12.5,
                    "pmra": 55.0,
                    "pmra_error": 0.05,
                    "pmdec": 35.0,
                    "pmdec_error": 0.05,
                    "pm": 65.2,
                    "ruwe": 1.01,
                    "astrometric_params_solved": 31,
                    "visibility_periods_used": 19,
                    "astrometric_matched_transits": 25,
                    "astrometric_excess_noise": 0.1,
                    "astrometric_excess_noise_sig": 0.4,
                    "ipd_frac_multi_peak": 0,
                    "ipd_gof_harmonic_amplitude": 0.02,
                    "duplicated_source": False,
                    "phot_g_mean_mag": 16.0,
                    "bp_rp": 0.65,
                    "phot_bp_rp_excess_factor": 1.19,
                    "radial_velocity": np.nan,
                    "radial_velocity_error": np.nan,
                },
            ]
        )

        # Call query_chunked once per shell; return rows only on first shell
        shell_calls = {"n": 0}

        def _fake_query_chunked(*args, **kwargs):
            shell_calls["n"] += 1
            if shell_calls["n"] == 1:
                return ChunkedQueryResult(
                    df=gaia_rows,
                    queries=[{"name": "shell_0", "endpoint": "mock", "adql_or_params": "SELECT", "rows_returned": 2, "elapsed_s": 0.1}],
                    errors=[],
                )
            return ChunkedQueryResult(df=pd.DataFrame(), queries=[], errors=[])

        def _fake_simbad(ra, dec, radius_arcsec=15.0, session=None):
            if abs(ra - 140.0) < 0.1:
                return ([{"main_id": "HVS 1", "otype": "HVS", "ra": ra, "dec": dec}], {"endpoint": "simbad", "mode": "sync", "adql_or_params": "SELECT", "rows_returned": 1, "elapsed_s": 0.05})
            return ([], {"endpoint": "simbad", "mode": "sync", "adql_or_params": "SELECT", "rows_returned": 0, "elapsed_s": 0.05})

        dss_img = make_point_source_image(size=90, pixscale_arcsec=1.0, fwhm_arcsec=2.5)
        ls_img = make_point_source_image(size=96, pixscale_arcsec=0.262, fwhm_arcsec=1.3)
        rgb_img = np.stack([np.clip(ls_img / 10.0, 0, 255).astype(np.uint8)] * 3, axis=-1)
        hdr = fits.Header({"DATE-OBS": "1991-03-15"})

        with tempfile.TemporaryDirectory() as tmpdir:
            with (
                patch.object(hypervelocity, "query_chunked", side_effect=_fake_query_chunked),
                patch.object(hypervelocity, "_resolve_vizier_hvs_tables", return_value=[]),
                patch.object(hypervelocity, "_query_simbad_cone", side_effect=_fake_simbad),
                patch.object(
                    hypervelocity,
                    "_query_gaia_neighbors",
                    return_value=([], {"endpoint": "gaia", "mode": "sync", "adql_or_params": "SELECT", "rows_returned": 0, "elapsed_s": 0.02}),
                ),
                patch.object(
                    hypervelocity,
                    "fetch_dss2_fits",
                    return_value={"data": dss_img, "header": hdr, "epoch_year": 1991.2, "epoch_source": "DATE-OBS:1991-03-15", "pixscale": 1.0},
                ),
                patch.object(
                    hypervelocity,
                    "fetch_legacysurvey_fits",
                    return_value={"data": np.stack([ls_img, ls_img, ls_img]), "header": hdr, "pixscale": 0.262},
                ),
                patch.object(hypervelocity, "fetch_legacysurvey_jpeg", return_value={"image": rgb_img}),
            ):
                res = hypervelocity.run_track(output_dir=tmpdir, max_candidates=10, dry_run=False)

            validate_track_result(res)
            self.assertEqual(res["vetted_count"], 1)
            self.assertEqual(res["known_recovered_count"], 1)
            df_v = validate_vetted_csv(
                res["vetted_csv_path"],
                required_extra_columns=hypervelocity.TRACK_EXTRA_COLUMNS,
                require_vetted_status=True,
            )
            self.assertEqual(list(df_v["candidate_id"]), ["HVS_GaiaDR3_777001"])
            self.assertEqual(df_v.iloc[0]["target_portal"], "GAIA_SIMBAD_FOLLOWUP_DOSSIER")
            self.assertTrue(Path(df_v.iloc[0]["cutout_png_path"]).is_file())


if __name__ == "__main__":
    unittest.main()
