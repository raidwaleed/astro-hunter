"""Offline acceptance & unit tests for Track 1: discovery_pipeline.tracks.wd_debris."""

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

import numpy as np
import pandas as pd

from discovery_pipeline.common.config import ALLOWED_TARGET_PORTALS
from discovery_pipeline.common.schemas import (
    validate_query_funnel,
    validate_track_result,
    validate_vetted_csv,
    validate_vetting_audit,
)
from discovery_pipeline.tracks import wd_debris
from tests.fixtures.synthetic import make_point_source_image, make_tess_lightcurve


class TestWdDebrisCoreFunctions(unittest.TestCase):
    """Test Track 1 WD CMD, WISE schema normalization, IR excess, blending, SIMBAD, and TESS logic."""

    def test_wd_cmd_locus_and_dataframe_filtering(self) -> None:
        df = pd.DataFrame(
            [
                {
                    "source_id": 1001,
                    "ra": 190.0,
                    "dec": 35.0,
                    "b": 81.0,
                    "parallax": 15.0,
                    "parallax_over_error": 50.0,
                    "phot_g_mean_mag": 15.5,
                    "bp_rp": 0.1,
                    "ruwe": 1.05,
                    "astrometric_excess_noise_sig": 0.3,
                    "ipd_frac_multi_peak": 0,
                    "phot_bp_rp_excess_factor": 1.15,
                },
                {
                    # Main-sequence star (too bright M_G = 5.38) -> rejected
                    "source_id": 1002,
                    "ra": 190.1,
                    "dec": 35.1,
                    "b": 81.0,
                    "parallax": 15.0,
                    "parallax_over_error": 50.0,
                    "phot_g_mean_mag": 9.5,
                    "bp_rp": 0.1,
                    "ruwe": 1.05,
                    "astrometric_excess_noise_sig": 0.3,
                    "ipd_frac_multi_peak": 0,
                    "phot_bp_rp_excess_factor": 1.15,
                },
                {
                    # High RUWE -> rejected
                    "source_id": 1003,
                    "ra": 190.2,
                    "dec": 35.2,
                    "b": 81.0,
                    "parallax": 15.0,
                    "parallax_over_error": 50.0,
                    "phot_g_mean_mag": 15.8,
                    "bp_rp": 0.1,
                    "ruwe": 1.45,
                    "astrometric_excess_noise_sig": 0.3,
                    "ipd_frac_multi_peak": 0,
                    "phot_bp_rp_excess_factor": 1.15,
                },
            ]
        )
        filtered = wd_debris.filter_gaia_wd_dataframe(df)
        self.assertEqual(list(filtered["source_id"]), [1001])
        self.assertTrue(wd_debris.riello_bp_rp_excess_ok(0.1, 1.15))
        self.assertFalse(wd_debris.riello_bp_rp_excess_ok(0.1, 1.8))
        self.assertTrue(wd_debris.is_in_wd_cmd_locus(0.1, wd_debris.compute_abs_g_mag(15.5, 15.0)))

    def test_wise_schema_normalization_and_ir_excess_math(self) -> None:
        esa_row = {
            "phot_g_mean_mag": 16.0,
            "bp_rp": 0.05,
            "w1mpro": 14.5,
            "w2mpro": 13.8,
            "w1mpro_error": 0.04,
            "w2mpro_error": 0.05,
            "ext_flag": 0,
            "ph_qual": "AA",
            "cc_flags": 0,  # numeric 0 from CSV must zero-pad to '0000'
        }
        irsa_row = {
            "phot_g_mean_mag": 16.0,
            "bp_rp": 0.05,
            "w1mpro": 14.5,
            "w2mpro": 13.8,
            "w1sigmpro": 0.04,
            "w2sigmpro": 0.05,
            "ext_flg": 0,
            "ph_qual": "AB",
            "cc_flags": "0000",
        }
        ok_esa, _ = wd_debris.allwise_quality_ok(esa_row)
        ok_irsa, _ = wd_debris.allwise_quality_ok(irsa_row)
        self.assertTrue(ok_esa)
        self.assertTrue(ok_irsa)

        n_esa = wd_debris.normalize_wise_columns(esa_row, source="esa")
        n_irsa = wd_debris.normalize_wise_columns(irsa_row, source="irsa")
        self.assertEqual(n_esa["cc_flags"], "0000")
        self.assertEqual(n_esa["w1_err"], n_irsa["w1_err"])

        m_esa = wd_debris.compute_ir_excess_metrics(
            phot_g_mean_mag=16.0,
            bp_rp=0.05,
            w1mpro=14.5,
            w2mpro=13.8,
            w1_err=n_esa["w1_err"],
            w2_err=n_esa["w2_err"],
        )
        self.assertTrue(m_esa["ir_excess_pass"])
        self.assertGreaterEqual(m_esa["sigma_w1_w2"], 4.0)
        self.assertGreaterEqual(m_esa["sigma_g_w2"], 5.0)
        self.assertGreater(m_esa["delta_g_w2"], 1.2)

        # CatWISE2020 J2015.5 positional + flag + PM consistency check
        cw_ok, cw_info = wd_debris.catwise_quality_ok(
            {"ra": 190.0001, "dec": 35.0001, "ab_flags": 0, "cc_flags": 0, "pmra": 50.0, "pmdec": -20.0},
            gaia_ra=190.0,
            gaia_dec=35.0,
            gaia_pmra=48.0,
            gaia_pmdec=-18.0,
        )
        self.assertTrue(cw_ok, msg=f"CatWISE check failed unexpectedly: {cw_info}")

        cw_bad, _ = wd_debris.catwise_quality_ok(
            {"ra": 190.0015, "dec": 35.0, "ab_flags": "00", "cc_flags": "0000"},
            gaia_ra=190.0,
            gaia_dec=35.0,
        )
        self.assertFalse(cw_bad)

        # Photospheric regression: fallback for <20 rows, Theil-Sen for >=20 rows
        slope_fb, int_fb, method_fb = wd_debris.fit_photospheric_g_w1_locus(None)
        self.assertEqual((slope_fb, int_fb, method_fb), (0.95, 0.15, "analytical_fallback"))
        rng = np.random.default_rng(1)
        x_col = np.linspace(-0.3, 0.6, 30)
        df_cal = pd.DataFrame(
            {
                "bp_rp": x_col,
                "phot_g_mean_mag": 15.0 + 0.05 * rng.normal(size=30),
                "w1mpro": 15.0 - (1.05 * x_col + 0.20),
                "w2mpro": 15.0 - (1.05 * x_col + 0.20),
            }
        )
        slope_ts, int_ts, method_ts = wd_debris.fit_photospheric_g_w1_locus(df_cal)
        self.assertTrue(method_ts.startswith("theil_sen_"))
        self.assertAlmostEqual(slope_ts, 1.05, delta=0.1)

    def test_epoch_propagated_self_exclusion_and_gaia_blending(self) -> None:
        # Target WD moving with pmra=+300, pmdec=-200 mas/yr; at PS1 ~2012.0 it moved ~1.44"
        from discovery_pipeline.common.config import propagate_coordinates

        ra16, dec16 = 160.0, 20.0
        ra12, dec12 = propagate_coordinates(
            ra16, dec16, pmra_mas_yr=300.0, pmdec_mas_yr=-200.0, parallax_mas=20.0, from_epoch=2016.0, to_epoch=2012.0
        )
        # Only the WD itself at J2012.0 -> self-excluded, passes!
        res_clean = wd_debris.filter_optical_survey_neighbors(
            target_ra_2016=ra16,
            target_dec_2016=dec16,
            pmra_mas_yr=300.0,
            pmdec_mas_yr=-200.0,
            parallax_mas=20.0,
            wise_ra=ra16,
            wise_dec=dec16,
            survey_sources=[{"ra": ra12, "dec": dec12, "rmag": 16.0, "imag": 16.1}],
            survey_epoch=2012.0,
        )
        self.assertTrue(res_clean["pass"])
        self.assertEqual(res_clean["self_excluded_count"], 1)

        # Red background galaxy 3" from WISE centroid (r-i=1.2) -> rejected!
        res_red = wd_debris.filter_optical_survey_neighbors(
            target_ra_2016=ra16,
            target_dec_2016=dec16,
            pmra_mas_yr=300.0,
            pmdec_mas_yr=-200.0,
            parallax_mas=20.0,
            wise_ra=ra16,
            wise_dec=dec16,
            survey_sources=[
                {"ra": ra12, "dec": dec12, "rmag": 16.0, "imag": 16.1},
                {"ra": ra16 + 3.0 / 3600.0, "dec": dec16, "rmag": 20.0, "imag": 18.7},
            ],
            survey_epoch=2012.0,
        )
        self.assertFalse(res_red["pass"])

        # Gaia neighbor cone: self excluded, neighbor at 4" with G=18.5 rejected
        nb_fail = wd_debris.filter_gaia_neighbors(
            target_source_id=1001,
            target_g_mag=16.0,
            target_ra_2016=ra16,
            target_dec_2016=dec16,
            neighbors=[
                {"source_id": 1001, "ra": ra16, "dec": dec16, "phot_g_mean_mag": 16.0},
                {"source_id": 2002, "ra": ra16 + 4.0 / 3600.0, "dec": dec16, "phot_g_mean_mag": 18.5},
            ],
        )
        self.assertFalse(nb_fail["pass"])

    def test_simbad_vizier_novelty_and_portal_routing(self) -> None:
        s_none = wd_debris.classify_simbad_wd_match([])
        self.assertEqual(s_none["simbad_status"], "NOT_IN_SIMBAD")
        self.assertFalse(s_none["excluded"])

        s_wd = wd_debris.classify_simbad_wd_match([{"main_id": "WD 1234+567", "otype": "WD*", "sep_arcsec": 0.4}])
        self.assertEqual(s_wd["simbad_status"], "KNOWN_PLAIN_WD")
        self.assertFalse(s_wd["excluded"])

        s_cv = wd_debris.classify_simbad_wd_match([{"main_id": "V* XX", "otype": "CV*", "sep_arcsec": 0.3}])
        self.assertEqual(s_cv["simbad_status"], "KNOWN_OBJECT_EXCLUDED")
        self.assertTrue(s_cv["excluded"])

        nov_known, is_ctrl = wd_debris.classify_vizier_novelty(
            simbad_status="KNOWN_PLAIN_WD",
            gf21_pwd=0.99,
            debris_catalog_hits=["J/MNRAS/482/4570"],
        )
        self.assertEqual(nov_known, "KNOWN_DEBRIS_RECOVERED")
        self.assertTrue(is_ctrl)

        nov_new, is_ctrl2 = wd_debris.classify_vizier_novelty(
            simbad_status="KNOWN_PLAIN_WD",
            gf21_pwd=0.98,
            debris_catalog_hits=[],
        )
        self.assertEqual(nov_new, "KNOWN_WD_NEW_EXCESS")
        self.assertFalse(is_ctrl2)

        p1, sec1 = wd_debris.route_wd_portal(has_ir_excess=True, has_tess_dip=True, bls_sde=7.5, dip_snr=8.0)
        self.assertEqual((p1, sec1), ("EXOFOP_TESS_CTOI", "AAVSO_VSX;BACKYARD_WORLDS_WD"))
        p2, sec2 = wd_debris.route_wd_portal(has_ir_excess=False, has_tess_dip=True, bls_sde=2.5, dip_snr=6.8)
        self.assertEqual((p2, sec2), ("AAVSO_VSX", "EXOFOP_TESS_CTOI"))
        p3, sec3 = wd_debris.route_wd_portal(has_ir_excess=True, has_tess_dip=False)
        self.assertEqual((p3, sec3), ("BACKYARD_WORLDS_WD", "NASA_DISK_DETECTIVE"))
        for p in (p1, p2, p3):
            self.assertIn(p, ALLOWED_TARGET_PORTALS)

    def test_tess_lightcurve_cleaning_dip_detection_and_vetting(self) -> None:
        # 1. Clean periodic transit with a positive flare spike that must NOT cause transit rejection
        dip_times = tuple(1501.0 + 1.5 * k for k in range(16))
        lc_per = make_tess_lightcurve(
            duration_days=27.0,
            cadence_minutes=2.0,
            dip_times=dip_times,
            dip_duration_days=0.04,
            dip_depth=0.04,
            sap_depth_scale=1.0,
        )
        # Inject one +20 sigma positive flare spike -> clean_tess_lightcurve clips >+5 sigma only!
        lc_per["pdcsap_flux"][100] = 1.35
        res_per = wd_debris.analyze_tess_lightcurve(
            lc_per["time"],
            lc_per["pdcsap_flux"],
            sap_flux=lc_per["sap_flux"],
            quality=lc_per["quality"],
            sap_bkg=lc_per["sap_bkg"],
            mom_centr1=lc_per["mom_centr1"],
            mom_centr2=lc_per["mom_centr2"],
            crowdsap=0.92,
            author="SPOC",
        )
        self.assertTrue(res_per["detected"], msg=f"Periodic transit not detected: {res_per}")
        self.assertTrue(res_per["pass"], msg=f"Periodic transit failed vetting: {res_per}")
        self.assertAlmostEqual(res_per["bls_period_d"], 1.5, delta=0.03)
        self.assertTrue(0.5 <= res_per["sap_pdc_ratio"] <= 1.5)

        # 2. Aperiodic 15-min single dip (QLP fallback without BKG/centroid cols -> limited_metadata_flag=True)
        lc_single = make_tess_lightcurve(
            duration_days=10.0,
            cadence_minutes=2.0,
            dip_times=(1505.0,),
            dip_duration_days=0.0104,  # 15 min
            dip_depth=0.06,
        )
        res_qlp = wd_debris.analyze_tess_lightcurve(
            lc_single["time"],
            lc_single["pdcsap_flux"],
            sap_flux=lc_single["sap_flux"],
            author="QLP",
            limited_metadata_flag=True,
        )
        self.assertTrue(res_qlp["detected"], msg=f"15-min single dip not detected: {res_qlp}")
        self.assertTrue(res_qlp["pass"], msg=f"QLP single dip failed: {res_qlp}")
        self.assertTrue(res_qlp["limited_metadata_flag"])
        self.assertEqual(res_qlp["bkg_spike_sigma"], "NA_NO_BKG_COL")
        self.assertEqual(res_qlp["mom_dr_sigma"], "NA_NO_CENTROID_COL")

        # 3. Background spike false positive MUST fail
        lc_bkg = make_tess_lightcurve(dip_times=(1512.5,), dip_duration_days=0.04, dip_depth=0.05, bkg_spike_at_dip=True)
        res_bkg = wd_debris.analyze_tess_lightcurve(
            lc_bkg["time"],
            lc_bkg["pdcsap_flux"],
            sap_flux=lc_bkg["sap_flux"],
            sap_bkg=lc_bkg["sap_bkg"],
            mom_centr1=lc_bkg["mom_centr1"],
            mom_centr2=lc_bkg["mom_centr2"],
            crowdsap=0.95,
        )
        self.assertFalse(res_bkg["pass"])
        self.assertTrue(any("bkg_spike_fail" in r for r in res_bkg["reasons"]))

        # 4. Centroid shift false positive MUST fail
        lc_cent = make_tess_lightcurve(
            dip_times=(1512.5,), dip_duration_days=0.04, dip_depth=0.05, centroid_shift_at_dip_px=0.6
        )
        res_cent = wd_debris.analyze_tess_lightcurve(
            lc_cent["time"],
            lc_cent["pdcsap_flux"],
            sap_flux=lc_cent["sap_flux"],
            sap_bkg=lc_cent["sap_bkg"],
            mom_centr1=lc_cent["mom_centr1"],
            mom_centr2=lc_cent["mom_centr2"],
            crowdsap=0.95,
        )
        self.assertFalse(res_cent["pass"])
        self.assertTrue(any("centroid_shift_fail" in r for r in res_cent["reasons"]))


class TestWdDebrisEndToEndMocked(unittest.TestCase):
    """Test wd_debris.run_track() and main() offline (dry-run and mocked live path)."""

    def test_dry_run_and_main(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            rc = wd_debris.main(["--output-dir", tmpdir, "--dry-run"])
            self.assertEqual(rc, 0)
            validate_query_funnel(json.loads((Path(tmpdir) / "query_funnel.json").read_text(encoding="utf-8")))
            validate_vetting_audit(json.loads((Path(tmpdir) / "vetting_audit.json").read_text(encoding="utf-8")))
            df = validate_vetted_csv(
                Path(tmpdir) / "vetted_candidates.csv",
                required_extra_columns=wd_debris.WD_EXTRA_COLUMNS,
                require_vetted_status=True,
            )
            self.assertEqual(len(df), 0)

    def test_mocked_run_track_produces_vetted_and_known_control(self) -> None:
        clean_img = make_point_source_image(size=65, pixscale_arcsec=0.262, fwhm_arcsec=1.3)
        rgb_img = np.stack([np.clip(clean_img / 10.0, 0, 255).astype(np.uint8)] * 3, axis=-1)
        wise_img = make_point_source_image(size=32, pixscale_arcsec=2.75, fwhm_arcsec=6.0)

        cand_df = pd.DataFrame(
            [
                {
                    "source_id": 900001,
                    "ra": 190.0,
                    "dec": 35.0,
                    "b": 81.0,
                    "parallax": 14.0,
                    "parallax_error": 0.2,
                    "parallax_over_error": 70.0,
                    "pmra": 25.0,
                    "pmdec": -15.0,
                    "phot_g_mean_mag": 16.0,
                    "bp_rp": 0.05,
                    "phot_bp_rp_excess_factor": 1.15,
                    "ruwe": 1.03,
                    "astrometric_excess_noise_sig": 0.2,
                    "ipd_frac_multi_peak": 0,
                    "wise_id": "J124000.00+350000.0",
                    "wise_ra": 190.0,
                    "wise_dec": 35.0,
                    "w1mpro": 14.4,
                    "w2mpro": 13.7,
                    "w1mpro_error": 0.04,
                    "w2mpro_error": 0.05,
                    "ph_qual": "AA",
                    "cc_flags": "0000",
                    "ext_flag": 0,
                    "angular_distance": 0.2,
                },
                {
                    "source_id": 900002,
                    "ra": 200.0,
                    "dec": 40.0,
                    "b": 76.0,
                    "parallax": 16.0,
                    "parallax_error": 0.2,
                    "parallax_over_error": 80.0,
                    "pmra": -10.0,
                    "pmdec": 10.0,
                    "phot_g_mean_mag": 15.8,
                    "bp_rp": 0.08,
                    "phot_bp_rp_excess_factor": 1.16,
                    "ruwe": 1.02,
                    "astrometric_excess_noise_sig": 0.1,
                    "ipd_frac_multi_peak": 0,
                    "wise_id": "J132000.00+400000.0",
                    "wise_ra": 200.0,
                    "wise_dec": 40.0,
                    "w1mpro": 14.2,
                    "w2mpro": 13.5,
                    "w1mpro_error": 0.04,
                    "w2mpro_error": 0.05,
                    "ph_qual": "AA",
                    "cc_flags": "0000",
                    "ext_flag": 0,
                    "angular_distance": 0.15,
                },
            ]
        )

        def _fake_irsa(ra, dec, session):
            aw = [{"designation": "J1240", "ra": ra, "dec": dec, "w1mpro": 14.4, "w2mpro": 13.7, "w1sigmpro": 0.04, "w2sigmpro": 0.05, "ph_qual": "AA", "cc_flags": "0000", "ext_flg": 0}]
            cw = [{"source_name": "CWISE", "ra": ra, "dec": dec, "ab_flags": "00", "cc_flags": "0000", "pmra": 20.0, "pmdec": -10.0}]
            return aw, cw

        def _fake_vizier_query(ra16, dec16, ra00, dec00, meta, session):
            # 900001 is novel (GF21 Pwd=0.99, no debris catalog hit); 900002 is known debris control
            if abs(ra16 - 200.0) < 0.1:
                return 0.99, ["J/MNRAS/482/4570"]
            return 0.99, []

        with tempfile.TemporaryDirectory() as tmpdir:
            with (
                patch.object(wd_debris, "_query_esa_gaia_clean_calibration", return_value=pd.DataFrame()),
                patch.object(wd_debris, "_query_esa_gaia_ir_excess_candidates", return_value=cand_df),
                patch.object(wd_debris, "_query_bright_wds_for_tess", return_value=pd.DataFrame()),
                patch.object(wd_debris, "_discover_vizier_tables", return_value={}),
                patch.object(wd_debris, "_query_irsa_allwise_and_catwise", side_effect=_fake_irsa),
                patch.object(wd_debris, "_query_gaia_neighbor_cone", return_value=pd.DataFrame()),
                patch.object(wd_debris, "_query_optical_survey_cone", return_value=(pd.DataFrame(), 2012.0, "PS1")),
                patch.object(
                    wd_debris,
                    "_query_simbad_cone",
                    return_value=pd.DataFrame([{"main_id": "WD Test", "otype": "WD*", "sep_arcsec": 0.2}]),
                ),
                patch.object(wd_debris, "_query_vizier_wd_and_debris", side_effect=_fake_vizier_query),
                patch.object(wd_debris, "_fetch_tess_lightcurve_for_target", return_value=None),
                patch.object(
                    wd_debris,
                    "fetch_legacysurvey_fits",
                    return_value={"data": np.stack([clean_img, clean_img, clean_img]), "pixscale": 0.262},
                ),
                patch.object(wd_debris, "fetch_legacysurvey_jpeg", return_value={"image": rgb_img}),
                patch.object(
                    wd_debris,
                    "fetch_dss2_fits",
                    return_value={"data": clean_img, "epoch_year": 1991.5, "pixscale": 1.0},
                ),
                patch.object(
                    wd_debris,
                    "fetch_unwise_cutout",
                    return_value={"bands": {"W1": wise_img, "W2": wise_img}, "pixscale": 2.75},
                ),
            ):
                res = wd_debris.run_track(output_dir=tmpdir, max_candidates=10, dry_run=False)

            validate_track_result(res)
            self.assertEqual(res["vetted_count"], 1)
            self.assertEqual(res["known_recovered_count"], 1)
            df_v = validate_vetted_csv(
                res["vetted_csv_path"],
                required_extra_columns=wd_debris.WD_EXTRA_COLUMNS,
                require_vetted_status=True,
            )
            self.assertEqual(list(df_v["candidate_id"]), ["WD_GaiaDR3_900001"])
            self.assertEqual(df_v.iloc[0]["target_portal"], "BACKYARD_WORLDS_WD")
            self.assertTrue(Path(df_v.iloc[0]["cutout_png_path"]).is_file())


if __name__ == "__main__":
    unittest.main()
