"""Independent Gate 2 Challenger regression & adversarial boundary tests."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
import pandas as pd

from discovery_pipeline.common.cutouts import evaluate_cutout_rubric, extract_fits_epoch
from discovery_pipeline.reporting.portals import probe_all_portals
from discovery_pipeline.tracks import einstein_rings, hypervelocity, wd_debris
from tests.fixtures.synthetic import make_einstein_ring_cutout, make_point_source_image


class TestChallengerBoundaryGuards(unittest.TestCase):
    """Adversarial boundary checks verified across cutouts, tracks, and portals."""

    def test_cutouts_all_nan_saturation_and_diffraction_spikes(self) -> None:
        nan_img = np.full((64, 64), np.nan)
        r_nan = evaluate_cutout_rubric(nan_img, 0.262, mode="point_source", nearby_sources=[])
        self.assertFalse(r_nan["pass"])

        star = make_point_source_image(size=96, pixscale_arcsec=0.262, peak=500.0)
        sat4 = star.copy()
        sat4[47:49, 47:49] = 65535.0
        r_sat4 = evaluate_cutout_rubric(sat4, 0.262, mode="point_source", nearby_sources=[])
        self.assertFalse(r_sat4["pass"])
        self.assertFalse(r_sat4["checks"]["saturation_check"]["pass"])

        diag_spike = star.copy()
        for d in range(16, 42):
            diag_spike[47 + d, 47 + d] += 300.0
            diag_spike[47 - d, 47 - d] += 300.0
            diag_spike[47 + d, 47 + d - 1] += 200.0
            diag_spike[47 - d, 47 - d + 1] += 200.0
        r_spike = evaluate_cutout_rubric(diag_spike, 0.262, mode="point_source", nearby_sources=[])
        self.assertFalse(r_spike["pass"])
        self.assertFalse(r_spike["checks"]["diffraction_spike_check"]["pass"])

    def test_skyview_header_without_date_obs_uses_fallback_1991_25(self) -> None:
        hdr = {"SIMPLE": True, "EQUINOX": 2000.0, "SURVEY": "DSS2 Red"}
        ep, src = extract_fits_epoch(hdr, fallback_epoch=1991.25)
        self.assertEqual(ep, 1991.25)
        self.assertEqual(src, "FALLBACK:1991.25")

    def test_wd_debris_nan_bprp_numeric_flags_and_tess_cleaning(self) -> None:
        res_nan = wd_debris.compute_ir_excess_metrics(
            phot_g_mean_mag=16.0,
            bp_rp=float("nan"),
            w1mpro=15.5,
            w2mpro=14.8,
            w1_err=0.05,
            w2_err=0.08,
        )
        self.assertFalse(res_nan["ir_excess_pass"])

        ok_num, _ = wd_debris.catwise_quality_ok(
            {"ra": 180.0, "dec": 0.0, "ab_flags": 0, "cc_flags": 0, "pmra": 50.0, "pmdec": 0.0},
            gaia_ra=180.0,
            gaia_dec=0.0,
            gaia_pmra=50.0,
            gaia_pmdec=0.0,
        )
        self.assertTrue(ok_num)

        ok_bad, _ = wd_debris.catwise_quality_ok(
            {"ra": 180.0, "dec": 0.0, "ab_flags": "00", "cc_flags": "00d0", "pmra": 50.0, "pmdec": 0.0},
            gaia_ra=180.0,
            gaia_dec=0.0,
            gaia_pmra=50.0,
            gaia_pmdec=0.0,
        )
        self.assertFalse(ok_bad)

        t = np.linspace(2000.0, 2027.0, 2000)
        f = np.ones_like(t)
        f[100:110] = np.nan
        f[200] = -5.0
        f[300] = 50.0
        tess_res = wd_debris.analyze_tess_lightcurve(t, f, sap_flux=f.copy())
        self.assertFalse(tess_res["detected"])
        self.assertFalse(tess_res["pass"])

    def test_einstein_rings_edge_on_bar_and_nan_resid_rejected(self) -> None:
        synth = make_einstein_ring_cutout(size=96, pixscale_arcsec=0.262)
        sci = synth["science_grz"]
        pixscale = 0.262
        yy, xx = np.indices((96, 96), dtype=float)
        dx = (xx - 47.5) * pixscale
        dy = (yy - 47.5) * pixscale
        rng = np.random.default_rng(7)
        res_edge_bar = np.stack(
            [
                0.8 * np.exp(-0.5 * (dx / 0.4) ** 2) * np.exp(-0.5 * (dy / 3.0) ** 2) + rng.normal(0, 0.02, (96, 96)),
                0.2 * np.exp(-0.5 * (dx / 0.4) ** 2) * np.exp(-0.5 * (dy / 3.0) ** 2) + rng.normal(0, 0.02, (96, 96)),
                rng.normal(0, 0.02, (96, 96)),
            ]
        )
        ev_bar = einstein_rings.evaluate_einstein_ring_cutout(sci, pixscale, resid_cube=res_edge_bar)
        self.assertFalse(ev_bar["pass"])

        ev_nan = einstein_rings.evaluate_einstein_ring_cutout(sci, pixscale, resid_cube=np.full((3, 96, 96), np.nan))
        self.assertFalse(ev_nan["pass"])
        self.assertIn("EMPTY_ANNULUS", ev_nan["rejection_reasons"])

    def test_hypervelocity_boundary_ruwe_bprp_none_and_zp(self) -> None:
        base = {
            "source_id": "999001",
            "ra": 190.0,
            "dec": 45.0,
            "b": 72.0,
            "l": 110.0,
            "parallax": 0.40,
            "parallax_error": 0.03,
            "parallax_over_error": 13.33,
            "pmra": 40.0,
            "pmdec": 30.0,
            "pm": 50.0,
            "ruwe": 1.1,
            "astrometric_params_solved": 95,
            "visibility_periods_used": 16,
            "astrometric_matched_transits": 20,
            "astrometric_excess_noise": 0.2,
            "astrometric_excess_noise_sig": 1.0,
            "ipd_frac_multi_peak": 0,
            "ipd_gof_harmonic_amplitude": 0.05,
            "duplicated_source": False,
            "phot_g_mean_mag": 17.5,
            "bp_rp": None,
            "phot_bp_rp_excess_factor": None,
        }
        ok_nb, reasons_nb, _ = hypervelocity.passes_astrometric_sanity(base)
        self.assertTrue(ok_nb, reasons_nb)

        ok_r14, reasons_r14, _ = hypervelocity.passes_astrometric_sanity(dict(base, ruwe=1.40))
        self.assertFalse(ok_r14)
        self.assertIn("ruwe_ge_1.4", reasons_r14)

        row_zp_fail = dict(base, parallax=0.20, parallax_error=0.015, parallax_over_error=13.33, pmra=19.2, pmdec=0.0, pm=19.2)
        ok_zp, reasons_zp, _ = hypervelocity.passes_astrometric_sanity(row_zp_fail)
        self.assertFalse(ok_zp)
        self.assertIn("v_tan_zp_le_400_for_small_parallax", reasons_zp)

    def test_portals_submit_live_safety_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            mock_sess = MagicMock()
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.url = "https://www.zooniverse.org/"
            mock_resp.text = "<html><form><input type='password'><div class='g-recaptcha'></div></form></html>"
            mock_resp.headers = {"Content-Type": "text/html", "Set-Cookie": "sid=1"}
            mock_resp.history = []
            mock_resp.cookies = {"sid": "1"}
            mock_sess.get.return_value = mock_resp

            cands = [
                {"candidate_id": "WD_1", "target_portal": "BACKYARD_WORLDS_WD", "secondary_portals": "NASA_DISK_DETECTIVE"},
                {"candidate_id": "ER_1", "target_portal": "SPACE_WARPS", "secondary_portals": ""},
            ]
            log = probe_all_portals(
                session=mock_sess,
                candidates=cands,
                dossiers_by_candidate={"WD_1": "d1", "ER_1": "d2"},
                output_dir=tmpdir,
                submit_live=True,
                dry_run=False,
            )
            self.assertEqual(mock_sess.post.call_count, 0)
            for entry in log["portals"].values():
                self.assertFalse(entry["programmatic_post_attempted"])
                self.assertFalse(entry["programmatic_post_succeeded"])


class TestChallengerReproducibleBugs(unittest.TestCase):
    """Reproducers for product-code bugs discovered during Gate 2 Challenger audit."""

    def test_bug_wd_debris_compute_ir_excess_metrics_handles_none_bprp(self) -> None:
        """Bug: compute_ir_excess_metrics(bp_rp=None) raises TypeError instead of failing closed."""
        res = wd_debris.compute_ir_excess_metrics(
            phot_g_mean_mag=16.0,
            bp_rp=None,  # type: ignore[arg-type]
            w1mpro=15.5,
            w2mpro=14.8,
            w1_err=0.05,
            w2_err=0.08,
        )
        self.assertFalse(res["ir_excess_pass"])

    def test_bug_cutouts_rubric_detects_central_3x3_nan_saturation_hole(self) -> None:
        """Bug: a 3x3 NaN core hole on a 96x96 LS cutout has nan_fraction=0.0078 < 0.05 and passes."""
        star = make_point_source_image(size=96, pixscale_arcsec=0.262, peak=500.0)
        star[46:49, 46:49] = np.nan
        res = evaluate_cutout_rubric(star, 0.262, mode="point_source", nearby_sources=[])
        self.assertFalse(res["checks"]["saturation_check"]["pass"])
        self.assertFalse(res["pass"])

    def test_bug_einstein_ring_4panel_jpeg_y_orientation_matches_fits(self) -> None:
        """Bug: render_einstein_ring_4panel passes unflipped top-down JPEGs to origin='lower' imshow."""
        synth = make_einstein_ring_cutout(size=96, pixscale_arcsec=0.262)
        sci = synth["science_grz"]
        res_cube = synth["resid_grz"]
        # Place a bright feature in the North half:
        # In FITS (origin="lower"), North is rows >= 48; in top-down JPEG, North is rows < 48.
        sci[:, 70:78, 44:52] += 500.0
        color_rgb = np.zeros((96, 96, 3), dtype=np.uint8)
        color_rgb[18:26, 44:52, :] = 255
        resid_rgb = color_rgb.copy()

        ev = einstein_rings.evaluate_einstein_ring_cutout(sci, 0.262, resid_cube=res_cube)
        captured: dict[str, list] = {}

        def _capture_plot(panels, output_path, **kwargs):
            captured["panels"] = panels
            return Path(output_path)

        with tempfile.TemporaryDirectory() as tmpdir:
            with patch.object(einstein_rings, "plot_multipanel_cutout", side_effect=_capture_plot):
                einstein_rings.render_einstein_ring_4panel(
                    Path(tmpdir) / "test.png",
                    candidate_id="ER_TEST",
                    ra_deg=25.0,
                    dec_deg=-25.0,
                    color_rgb=color_rgb,
                    resid_rgb=resid_rgb,
                    science_cube=sci,
                    eval_result=ev,
                )

        p1 = np.asarray(captured["panels"][0]["data"])
        p4 = np.asarray(captured["panels"][3]["data"])
        # Both Panel 1 (JPEG) and Panel 4 (FITS) are rendered with origin='lower',
        # so the North feature MUST sit in the upper half (rows >= 48) in both arrays.
        self.assertGreater(float(np.mean(p4[48:, :])), float(np.mean(p4[:48, :])))
        self.assertGreater(float(np.mean(p1[48:, :])), float(np.mean(p1[:48, :])))


if __name__ == "__main__":
    unittest.main()
