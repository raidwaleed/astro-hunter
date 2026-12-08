"""Offline acceptance & unit tests for Track 2: discovery_pipeline.tracks.einstein_rings."""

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

from discovery_pipeline.common.schemas import (
    validate_query_funnel,
    validate_track_result,
    validate_vetted_csv,
    validate_vetting_audit,
)
from discovery_pipeline.tracks import einstein_rings
from tests.fixtures.synthetic import make_einstein_ring_cutout


class TestEinsteinRingsCoreFunctions(unittest.TestCase):
    """Test Track 2 tile planning, ETG selection, companion pairing, cutout morphology, and known-lens exclusion."""

    def test_high_b_tile_planning_and_adql_builders(self) -> None:
        tiles = einstein_rings.build_high_b_tiles(max_tiles=4, tile_size_deg=2.0, min_abs_b_deg=20.0)
        self.assertEqual(len(tiles), 4)
        for tile in tiles:
            self.assertGreaterEqual(tile.gal_b_min_corner, 20.0)
            adql_a = einstein_rings.build_subquery_a_adql(tile)
            self.assertIn("(maskbits = 0 OR maskbits = 4096)", adql_a)
            self.assertIn("(type = 'DEV' OR (type = 'SER' AND sersic >= 3.0))", adql_a)
            self.assertNotIn("gal_b", adql_a)

    def test_select_etg_deflectors_and_spiral_rejection(self) -> None:
        base = {
            "ls_id": "DR10_1",
            "brickid": 100,
            "objid": 1,
            "ra": 150.0,
            "dec": 2.0,
            "type": "DEV",
            "sersic": 4.0,
            "shape_r": 1.4,
            "shape_e1": 0.10,
            "shape_e2": -0.05,
            "maskbits": 0,
            "ebv": 0.03,
            "nobs_g": 3,
            "nobs_r": 3,
            "nobs_z": 4,
            "flux_g": 14.0,
            "flux_r": 52.0,
            "flux_z": 110.0,
            "rchisq_g": 2.4,
            "rchisq_r": 1.2,
            "rchisq_z": 1.1,
            "dered_mag_g": 19.6,
            "dered_mag_r": 18.2,
            "dered_mag_z": 17.4,
        }
        df = pd.DataFrame(
            [
                base,
                dict(base, ls_id="DR10_SGA", maskbits=4096, type="SER", sersic=3.5),
                dict(base, ls_id="DR10_EXP_SPIRAL", type="EXP", sersic=1.0),
                dict(base, ls_id="DR10_LOW_SERSIC", type="SER", sersic=2.0),
                dict(base, ls_id="DR10_EDGEON", shape_e1=0.40, shape_e2=0.30),
                dict(base, ls_id="DR10_MASKED_STAR", maskbits=2),
            ]
        )
        selected = einstein_rings.select_etg_deflectors(df)
        self.assertEqual(list(selected["ls_id"]), ["DR10_1", "DR10_SGA"])

    def test_pair_blue_companions_local(self) -> None:
        etg_df = pd.DataFrame(
            [
                {
                    "ls_id": "ETG_1",
                    "ra": 150.0,
                    "dec": 2.0,
                    "rchisq_g": 1.5,
                    "dered_mag_g": 19.6,
                    "dered_mag_r": 18.2,
                }
            ]
        )
        blue_df = pd.DataFrame(
            [
                # Self row -> ignored
                {"ls_id": "ETG_1", "ra": 150.0, "dec": 2.0, "maskbits": 0, "flux_g": 10.0, "flux_r": 8.0, "dered_mag_g": 21.0, "dered_mag_r": 20.8},
                # Valid blue arc at 2.3"
                {"ls_id": "ARC_1", "ra": 150.0 + 2.3 / 3600.0, "dec": 2.0, "maskbits": 0, "flux_g": 10.0, "flux_r": 8.0, "dered_mag_g": 21.5, "dered_mag_r": 21.2},
                # Red neighbor at 2.0" (g-r = 1.2 > 0.7) -> ignored
                {"ls_id": "RED_1", "ra": 150.0, "dec": 2.0 + 2.0 / 3600.0, "maskbits": 0, "flux_g": 5.0, "flux_r": 15.0, "dered_mag_g": 22.0, "dered_mag_r": 20.8},
                # Far blue galaxy at 8.0" -> ignored
                {"ls_id": "FAR_1", "ra": 150.0 + 8.0 / 3600.0, "dec": 2.0, "maskbits": 0, "flux_g": 10.0, "flux_r": 8.0, "dered_mag_g": 21.0, "dered_mag_r": 20.7},
            ]
        )
        paired = einstein_rings.pair_blue_companions_local(etg_df, blue_df, min_sep_arcsec=1.0, max_sep_arcsec=4.5)
        self.assertEqual(len(paired), 1)
        self.assertAlmostEqual(float(paired.iloc[0]["companion_sep_arcsec"]), 2.3, delta=0.05)

    def test_evaluate_einstein_ring_cutout_resid_and_psf_fallback(self) -> None:
        # 1. True multi-knot synthetic Einstein ring in ls-dr10-resid mode
        lens = make_einstein_ring_cutout(size=96, pixscale_arcsec=0.262, include_arcs=True)
        res_resid = einstein_rings.evaluate_einstein_ring_cutout(
            lens["science_grz"],
            pixscale_arcsec=0.262,
            resid_cube=lens["resid_grz"],
            nearby_sources=[],
        )
        self.assertEqual(res_resid["residual_mode"], "ls_dr10_resid")
        self.assertTrue(res_resid["pass"], msg=f"Expected synthetic lens pass, got {res_resid}")

        # 2. PSF-matched g - alpha*z fallback (resid_cube=None) also passes on clean synthetic lens
        res_psf = einstein_rings.evaluate_einstein_ring_cutout(
            lens["science_grz"],
            pixscale_arcsec=0.262,
            resid_cube=None,
            nearby_sources=[],
        )
        self.assertEqual(res_psf["residual_mode"], "psf_matched_g_minus_alpha_z")
        self.assertTrue(res_psf["pass"], msg=f"Expected PSF-matched fallback pass, got {res_psf}")

        # 3. Uniform seeing halo MUST fail arc_clump_contrast_check
        halo = make_einstein_ring_cutout(size=96, pixscale_arcsec=0.262, include_arcs=False, uniform_halo=True)
        res_halo = einstein_rings.evaluate_einstein_ring_cutout(
            halo["science_grz"],
            pixscale_arcsec=0.262,
            resid_cube=halo["resid_grz"],
            nearby_sources=[],
        )
        self.assertFalse(res_halo["pass"])
        self.assertIn("ARC_CLUMP_CONTRAST_LOW", res_halo["rejection_reasons"])

        # 4. Bright foreground star within 15" fails extended_lens artifact rubric
        res_fg = einstein_rings.evaluate_einstein_ring_cutout(
            lens["science_grz"],
            pixscale_arcsec=0.262,
            resid_cube=lens["resid_grz"],
            nearby_sources=[{"sep_arcsec": 7.0, "phot_g_mean_mag": 13.0}],
        )
        self.assertFalse(res_fg["pass"])
        self.assertIn("ARTIFACT_RUBRIC_FAIL", res_fg["rejection_reasons"])

    def test_classify_known_lens_and_star(self) -> None:
        # Novel galaxy (not in lens catalogs, not a foreground star)
        nov = einstein_rings.classify_known_lens_and_star([], [], [], simbad_available=True)
        self.assertTrue(nov["is_novel"])
        self.assertEqual(nov["novelty_status"], "NOVEL_CANDIDATE")
        self.assertEqual(nov["simbad_status"], "NOT_IN_SIMBAD")

        # VizieR SLACS hit -> KNOWN_LENS_RECOVERED
        known_v = einstein_rings.classify_known_lens_and_star(
            [],
            [],
            [{"catalog": "SLACS_2008", "lens_id": "SLACSJ0008", "sep_arcsec": 0.4}],
        )
        self.assertFalse(known_v["is_novel"])
        self.assertTrue(known_v["is_known_lens"])
        self.assertEqual(known_v["novelty_status"], "KNOWN_LENS_RECOVERED")

        # SIMBAD LeG hit -> KNOWN_LENS_RECOVERED
        known_s = einstein_rings.classify_known_lens_and_star(
            [],
            [{"main_id": "SLACS J1234", "otype": "LeG", "sep_arcsec": 0.5}],
            [],
        )
        self.assertTrue(known_s["is_known_lens"])
        self.assertEqual(known_s["novelty_status"], "KNOWN_LENS_RECOVERED")

        # Foreground Gaia star within 5" -> rejected
        fg = einstein_rings.classify_known_lens_and_star(
            [{"source_id": "999", "sep_arcsec": 0.2, "parallax_over_error": 15.0, "pm": 12.0}],
            [],
            [],
        )
        self.assertFalse(fg["is_novel"])
        self.assertTrue(fg["is_foreground_star"])
        self.assertEqual(fg["simbad_status"], "GAIA_FOREGROUND_STAR_EXCLUDED")


class TestEinsteinRingsEndToEndMocked(unittest.TestCase):
    """Test einstein_rings.run_track() and main() offline (dry-run and mocked live path)."""

    def test_dry_run_and_main(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            rc = einstein_rings.main(["--output-dir", tmpdir, "--dry-run", "--max-tiles", "2"])
            self.assertEqual(rc, 0)
            validate_query_funnel(json.loads((Path(tmpdir) / "query_funnel.json").read_text(encoding="utf-8")))
            validate_vetting_audit(json.loads((Path(tmpdir) / "vetting_audit.json").read_text(encoding="utf-8")))
            df = validate_vetted_csv(
                Path(tmpdir) / "vetted_candidates.csv",
                required_extra_columns=einstein_rings.EINSTEIN_RING_EXTRA_COLUMNS,
                require_vetted_status=True,
            )
            self.assertEqual(len(df), 0)

    def test_mocked_run_track_produces_vetted_and_known_lens_control(self) -> None:
        lens = make_einstein_ring_cutout(size=96, pixscale_arcsec=0.262, include_arcs=True)
        rgb_img = np.zeros((96, 96, 3), dtype=np.uint8)
        rgb_img[..., 1] = 128

        sub_a_df = pd.DataFrame(
            [
                {
                    "ls_id": "DR10_NOVEL_1",
                    "brickid": 1001,
                    "objid": 11,
                    "ra": 25.12345,
                    "dec": -25.12345,
                    "type": "DEV",
                    "sersic": 4.0,
                    "shape_r": 1.3,
                    "shape_e1": 0.08,
                    "shape_e2": -0.04,
                    "maskbits": 0,
                    "ebv": 0.02,
                    "nobs_g": 4,
                    "nobs_r": 4,
                    "nobs_z": 4,
                    "flux_g": 14.0,
                    "flux_r": 50.0,
                    "flux_z": 110.0,
                    "rchisq_g": 3.5,
                    "rchisq_r": 1.3,
                    "rchisq_z": 1.1,
                    "dered_mag_g": 19.6,
                    "dered_mag_r": 18.2,
                    "dered_mag_z": 17.4,
                },
                {
                    "ls_id": "DR10_KNOWN_LENS",
                    "brickid": 1002,
                    "objid": 22,
                    "ra": 25.55555,
                    "dec": -25.55555,
                    "type": "DEV",
                    "sersic": 4.0,
                    "shape_r": 1.5,
                    "shape_e1": 0.05,
                    "shape_e2": 0.02,
                    "maskbits": 0,
                    "ebv": 0.02,
                    "nobs_g": 4,
                    "nobs_r": 4,
                    "nobs_z": 4,
                    "flux_g": 14.0,
                    "flux_r": 50.0,
                    "flux_z": 110.0,
                    "rchisq_g": 3.2,
                    "rchisq_r": 1.2,
                    "rchisq_z": 1.0,
                    "dered_mag_g": 19.5,
                    "dered_mag_r": 18.1,
                    "dered_mag_z": 17.3,
                },
            ]
        )

        def _fake_datalab(adql: str, name: str, session=None):
            meta = {"name": name, "endpoint": "mock_datalab", "adql_or_params": adql, "rows_returned": 0, "elapsed_s": 0.01}
            if name.startswith("subquery_a_"):
                meta["rows_returned"] = len(sub_a_df)
                return sub_a_df.copy(), meta
            return pd.DataFrame(), meta

        def _fake_fits(ra, dec, *, layer="ls-dr10", size=96, pixscale=0.262, bands="grz", session=None):
            data = lens["resid_grz"] if "resid" in layer else lens["science_grz"]
            return {"data": data, "pixscale": pixscale, "layer": layer}

        cid_known = einstein_rings.make_candidate_id(25.55555, -25.55555)
        cid_novel = einstein_rings.make_candidate_id(25.12345, -25.12345)

        def _fake_cfa(coords, radius_arcsec=10.0, session=None):
            hits = {cid: [] for cid, _, _ in coords}
            if cid_known in hits:
                hits[cid_known].append({"catalog": "SLACS_2008", "table_name": "J/ApJ/682/964", "lens_id": "SLACS_CTRL", "sep_arcsec": 0.3})
            return hits, [], []

        with tempfile.TemporaryDirectory() as tmpdir:
            with (
                patch.object(einstein_rings, "_run_datalab_query_with_async_fallback", side_effect=_fake_datalab),
                patch.object(einstein_rings, "resolve_vizier_lens_tables", return_value=[]),
                patch.object(einstein_rings, "query_vizier_cfa_known_lenses", side_effect=_fake_cfa),
                patch.object(einstein_rings, "fetch_legacysurvey_fits", side_effect=_fake_fits),
                patch.object(einstein_rings, "fetch_legacysurvey_jpeg", return_value={"image": rgb_img}),
                patch.object(
                    einstein_rings,
                    "query_gaia_nearby",
                    return_value=([], {"name": "gaia", "endpoint": "mock", "adql_or_params": "SELECT", "rows_returned": 0, "elapsed_s": 0.01}),
                ),
                patch.object(
                    einstein_rings,
                    "query_simbad_cone",
                    return_value=([], {"name": "simbad", "endpoint": "mock", "adql_or_params": "SELECT", "rows_returned": 0, "elapsed_s": 0.01}, True),
                ),
                patch.object(einstein_rings.time, "sleep", return_value=None),
            ):
                res = einstein_rings.run_track(output_dir=tmpdir, max_tiles=1, max_candidates=10, dry_run=False)

            validate_track_result(res)
            self.assertEqual(res["vetted_count"], 1)
            self.assertEqual(res["known_recovered_count"], 1)
            df_v = validate_vetted_csv(
                res["vetted_csv_path"],
                required_extra_columns=einstein_rings.EINSTEIN_RING_EXTRA_COLUMNS,
                require_vetted_status=True,
            )
            self.assertEqual(list(df_v["candidate_id"]), [cid_novel])
            self.assertEqual(df_v.iloc[0]["target_portal"], "SPACE_WARPS")
            self.assertTrue(Path(df_v.iloc[0]["cutout_png_path"]).is_file())


if __name__ == "__main__":
    unittest.main()
