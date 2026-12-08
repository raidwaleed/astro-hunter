"""Offline unit & contract tests for discovery_pipeline.common.*."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from astropy.coordinates import SkyCoord
import astropy.units as u
import numpy as np
import pandas as pd
from PIL import Image
import requests

from discovery_pipeline.common.config import (
    ALLOWED_TARGET_PORTALS,
    FOLLOWUP_DOSSIERS,
    PRIMARY_PORTALS,
    format_icrs_sexagesimal,
    galactic_lb,
    propagate_coordinates,
)
from discovery_pipeline.common.cutouts import (
    evaluate_cutout_rubric,
    extract_fits_epoch,
    fetch_dss2_fits,
    fetch_legacysurvey_fits,
    fetch_legacysurvey_jpeg,
    fetch_ps1_cutout,
    fetch_unwise_cutout,
    plot_multipanel_cutout,
    plot_tess_lightcurve_3panel,
)
from discovery_pipeline.common.schemas import (
    COMMON_CANDIDATE_COLUMNS,
    CandidateRecord,
    FunnelStep,
    QueryFunnel,
    QueryRecord,
    SchemaValidationError,
    TrackResult,
    VettingAudit,
    VettingAuditRecord,
    validate_candidate_row,
    validate_query_funnel,
    validate_track_result,
    validate_vetted_csv,
    validate_vetting_audit,
    write_candidates_csv,
    write_query_funnel,
    write_vetting_audit,
)
from discovery_pipeline.common.tap_client import (
    SandboxNetworkBlockedError,
    TapQueryError,
    is_sandbox_policy_block,
    parse_tap_response,
    query_chunked,
    request_with_retry,
    run_tap_async,
    run_tap_sync,
)
from tests.fixtures.synthetic import (
    add_gaussian_source,
    inject_diffraction_spikes,
    inject_saturation,
    make_einstein_ring_cutout,
    make_fits_bytes,
    make_jpeg_bytes,
    make_mock_response,
    make_point_source_image,
    make_tar_gz_unwise_bytes,
    make_tess_lightcurve,
)


class TestConfigAndCoordinates(unittest.TestCase):
    """Test portal enum, galactic_lb, sexagesimal formatting, and SkyCoord propagation."""

    def test_portal_enums(self) -> None:
        self.assertEqual(
            PRIMARY_PORTALS,
            frozenset(
                {
                    "BACKYARD_WORLDS_WD",
                    "NASA_DISK_DETECTIVE",
                    "EXOFOP_TESS_CTOI",
                    "AAVSO_VSX",
                    "SPACE_WARPS",
                }
            ),
        )
        self.assertEqual(FOLLOWUP_DOSSIERS, frozenset({"GAIA_SIMBAD_FOLLOWUP_DOSSIER"}))
        self.assertEqual(ALLOWED_TARGET_PORTALS, PRIMARY_PORTALS | FOLLOWUP_DOSSIERS)

    def test_galactic_lb_and_sexagesimal(self) -> None:
        # North Galactic Pole: RA=192.85948 deg, Dec=+27.12825 deg -> b ~ +90 deg
        _, b_ngp = galactic_lb(192.85948, 27.12825)
        self.assertGreater(b_ngp, 89.9)

        ra_hms, dec_dms = format_icrs_sexagesimal(180.0, -30.5)
        self.assertEqual(ra_hms, "12:00:00.000")
        self.assertEqual(dec_dms, "-30:30:00.00")

    def test_propagate_coordinates_j2016_to_j2000(self) -> None:
        # Star at Dec=0 with pmra=+1000 mas/yr, pmdec=-500 mas/yr:
        # Over -16 yr (2016 -> 2000), RA shifts by -16 arcsec (-16/3600 deg), Dec shifts by +8 arcsec.
        ra_2000, dec_2000 = propagate_coordinates(
            180.0,
            0.0,
            pmra_mas_yr=1000.0,
            pmdec_mas_yr=-500.0,
            parallax_mas=10.0,
            from_epoch=2016.0,
            to_epoch=2000.0,
        )
        c1 = SkyCoord(ra=180.0 * u.deg, dec=0.0 * u.deg, frame="icrs")
        c2 = SkyCoord(ra=ra_2000 * u.deg, dec=dec_2000 * u.deg, frame="icrs")
        sep_arcsec = c1.separation(c2).arcsec
        expected_arcsec = 16.0 * np.hypot(1.0, 0.5)
        self.assertAlmostEqual(sep_arcsec, expected_arcsec, delta=0.05)
        self.assertLess(ra_2000, 180.0)
        self.assertGreater(dec_2000, 0.0)


class TestSchemasAndValidation(unittest.TestCase):
    """Test QueryFunnel, CandidateRecord, VettingAudit, and CSV/JSON validators."""

    def test_query_funnel_roundtrip_and_validation(self) -> None:
        funnel = QueryFunnel(
            track="wd_debris",
            queries=[
                QueryRecord(
                    name="gaia_wd_cone",
                    endpoint="https://gea.esac.esa.int/tap-server/tap/sync",
                    adql_or_params="SELECT TOP 10 source_id FROM gaiadr3.gaia_source",
                    rows_returned=10,
                    elapsed_s=1.23,
                )
            ],
            funnel_steps=[
                FunnelStep(step="initial", criterion="WD CMD", count_in=100, count_out=10, rejected=90)
            ],
            cut_thresholds={"sigma_w1_w2_min": 4.0},
            final_vetted_count=1,
            known_recovered_count=1,
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            out = write_query_funnel(funnel, Path(tmpdir) / "query_funnel.json")
            loaded = json.loads(out.read_text(encoding="utf-8"))
            validate_query_funnel(loaded)

            bad = dict(loaded)
            bad["track"] = "unknown_track"
            with self.assertRaises(SchemaValidationError):
                validate_query_funnel(bad)

    def test_candidate_record_and_empty_vetted_csv_resilience(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            empty_csv = Path(tmpdir) / "vetted_candidates.csv"
            write_candidates_csv([], empty_csv, extra_columns=("v_tan_km_s",), require_vetted=True)
            df_empty = validate_vetted_csv(empty_csv, required_extra_columns=("v_tan_km_s",))
            self.assertEqual(len(df_empty), 0)
            self.assertTrue(set(COMMON_CANDIDATE_COLUMNS).issubset(df_empty.columns))
            self.assertIn("v_tan_km_s", df_empty.columns)

            cand = CandidateRecord.from_coordinates(
                candidate_id="HVS_GaiaDR3_123456",
                track="hypervelocity",
                coord_epoch="J2016.0",
                ra_deg=210.5,
                dec_deg=45.25,
                primary_catalog_id="Gaia DR3 123456",
                pmra_mas_yr=-45.0,
                pmdec_mas_yr=30.0,
                parallax_mas=0.5,
                target_portal="GAIA_SIMBAD_FOLLOWUP_DOSSIER",
                secondary_portals="",
                artifact_rubric_pass=True,
                artifact_rubric_notes="PASS",
                vetting_status="VETTED_SUBMISSION_READY",
                extra_fields={"v_tan_km_s": 512.3},
            )
            vetted_csv = Path(tmpdir) / "vetted_populated.csv"
            write_candidates_csv([cand], vetted_csv, extra_columns=("v_tan_km_s",), require_vetted=True)
            df = validate_vetted_csv(vetted_csv, required_extra_columns=("v_tan_km_s",))
            self.assertEqual(len(df), 1)
            self.assertEqual(df.iloc[0]["coord_epoch"], "J2016.0")
            self.assertNotEqual(float(df.iloc[0]["ra_j2000_deg"]), float(df.iloc[0]["ra_deg"]))

            # Extragalactic Track 2 (non-Gaia J2000.0) allows empty J2016 columns
            er_cand = CandidateRecord.from_coordinates(
                candidate_id="ER_LSDR10_150.1000_2.2000",
                track="einstein_rings",
                coord_epoch="J2000.0",
                ra_deg=150.1,
                dec_deg=2.2,
                primary_catalog_id="LSDR10-150.1-2.2",
                target_portal="SPACE_WARPS",
                artifact_rubric_pass=True,
                vetting_status="VETTED_SUBMISSION_READY",
            )
            validate_candidate_row(er_cand.to_row(), require_vetted=True)

            # Invalid portal must fail validation
            bad_row = cand.to_row()
            bad_row["target_portal"] = "BOGUS_PORTAL"
            with self.assertRaises(SchemaValidationError):
                validate_candidate_row(bad_row, require_vetted=True)

            # Non-vetted row in vetted CSV must fail
            non_vetted = cand.to_row()
            non_vetted["vetting_status"] = "REJECTED_RUWE"
            with self.assertRaises(SchemaValidationError):
                validate_candidate_row(non_vetted, require_vetted=True)

    def test_vetting_audit_and_track_result_validators(self) -> None:
        audit = VettingAudit(
            track="einstein_rings",
            records=[
                VettingAuditRecord(
                    candidate_id="ER_1",
                    track="einstein_rings",
                    vetting_status="VETTED_SUBMISSION_READY",
                    novelty_status="NOVEL_CANDIDATE",
                    simbad_status="NOT_IN_SIMBAD",
                    target_portal="SPACE_WARPS",
                ),
                VettingAuditRecord(
                    candidate_id="ER_KNOWN",
                    track="einstein_rings",
                    vetting_status="KNOWN_LENS_RECOVERED",
                    novelty_status="KNOWN_LENS_SLACS",
                    simbad_status="KNOWN_LENS",
                    target_portal="SPACE_WARPS",
                ),
                VettingAuditRecord(
                    candidate_id="ER_BAD",
                    track="einstein_rings",
                    vetting_status="REJECTED_SPIRAL_DISK",
                    novelty_status="NOVEL_CANDIDATE",
                    simbad_status="NOT_IN_SIMBAD",
                    target_portal="SPACE_WARPS",
                    rejection_reasons=["low_clump_contrast"],
                ),
            ],
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            out = write_vetting_audit(audit, Path(tmpdir) / "vetting_audit.json")
            payload = json.loads(out.read_text(encoding="utf-8"))
            validate_vetting_audit(payload)
            self.assertEqual(payload["total_evaluated"], 3)
            self.assertEqual(payload["vetted_count"], 1)
            self.assertEqual(payload["known_recovered_count"], 1)
            self.assertEqual(payload["rejected_count"], 1)

        tr = TrackResult(
            track="hypervelocity",
            output_dir="/tmp/out",
            funnel_path="/tmp/out/query_funnel.json",
            raw_csv_path="/tmp/out/raw_candidates.csv",
            vetted_csv_path="/tmp/out/vetted_candidates.csv",
            audit_json_path="/tmp/out/vetting_audit.json",
            vetted_count=0,
            known_recovered_count=0,
            errors=[],
        )
        validate_track_result(tr.to_dict())


class TestTapClientMocked(unittest.TestCase):
    """Test tap_client retry, sandbox 403 detection, sync fallbacks, async UWS, and chunking."""

    def test_sandbox_403_detected_immediately_without_retries(self) -> None:
        sess = MagicMock(spec=requests.Session)
        sess.request.return_value = make_mock_response(
            403,
            text="Request to GET https://gea.esac.esa.int/tap-server/tap/sync not allowed by policy",
        )
        self.assertTrue(is_sandbox_policy_block(sess.request.return_value))
        sleeps: list[float] = []
        with self.assertRaises(SandboxNetworkBlockedError):
            request_with_retry(
                "GET",
                "https://gea.esac.esa.int/tap-server/tap/sync",
                session=sess,
                max_attempts=4,
                sleep_fn=sleeps.append,
            )
        self.assertEqual(sess.request.call_count, 1)
        self.assertEqual(sleeps, [])

    def test_retry_on_429_and_503_with_retry_after(self) -> None:
        sess = MagicMock(spec=requests.Session)
        sess.request.side_effect = [
            make_mock_response(429, headers={"Retry-After": "1.5"}, text="rate limited"),
            make_mock_response(503, text="service unavailable"),
            make_mock_response(200, text="source_id,ra,dec\n1,10.0,20.0\n"),
        ]
        sleeps: list[float] = []
        resp = request_with_retry(
            "POST",
            "https://example.invalid/tap/sync",
            session=sess,
            max_attempts=4,
            sleep_fn=sleeps.append,
            jitter_fn=lambda a, b: 0.0,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(sess.request.call_count, 3)
        self.assertEqual(sleeps, [1.5, 2.0])

    def test_run_tap_sync_with_fallback_mirror(self) -> None:
        sess = MagicMock(spec=requests.Session)
        sess.request.side_effect = [
            make_mock_response(500, text="primary down"),
            make_mock_response(200, text="source_id,parallax\n42,10.5\n", url="https://mirror/tap/sync"),
        ]
        df, meta = run_tap_sync(
            "SELECT source_id, parallax FROM gaiadr3.gaia_source",
            "https://primary/tap/sync",
            fallback_endpoints=("https://mirror/tap/sync",),
            session=sess,
            max_attempts=1,
            sleep_fn=lambda _: None,
            return_meta=True,
        )
        self.assertEqual(len(df), 1)
        self.assertEqual(int(df.iloc[0]["source_id"]), 42)
        self.assertEqual(meta["endpoint"], "https://mirror/tap/sync")
        self.assertEqual(meta["mode"], "sync")

    def test_run_tap_async_uws_lifecycle(self) -> None:
        sess = MagicMock(spec=requests.Session)
        job_url = "https://gea.esac.esa.int/tap-server/tap/async/job999"
        sess.request.side_effect = [
            # Initial job creation returns PENDING
            make_mock_response(
                200,
                headers={"Location": job_url},
                text="<uws:job><uws:jobId>job999</uws:jobId><uws:phase>PENDING</uws:phase></uws:job>",
            ),
            # POST /phase PHASE=RUN
            make_mock_response(200, text="<uws:phase>EXECUTING</uws:phase>"),
            # First poll: EXECUTING
            make_mock_response(200, text="<uws:job><uws:phase>EXECUTING</uws:phase></uws:job>"),
            # Second poll: COMPLETED with result href
            make_mock_response(
                200,
                text=(
                    "<uws:job><uws:phase>COMPLETED</uws:phase>"
                    f"<uws:results><uws:result id='result' xlink:href='{job_url}/results/result'/></uws:results>"
                    "</uws:job>"
                ),
            ),
            # GET results/result
            make_mock_response(200, text="source_id,ruwe\n999,1.02\n"),
        ]
        sleeps: list[float] = []
        df, meta = run_tap_async(
            "SELECT source_id, ruwe FROM gaiadr3.gaia_source",
            "https://gea.esac.esa.int/tap-server/tap/async",
            session=sess,
            poll_interval=0.1,
            sleep_fn=sleeps.append,
            return_meta=True,
        )
        self.assertEqual(len(df), 1)
        self.assertAlmostEqual(float(df.iloc[0]["ruwe"]), 1.02)
        self.assertEqual(meta["mode"], "async")
        self.assertEqual(meta["job_url"], job_url)
        self.assertEqual(len(sleeps), 1)

    def test_run_tap_async_error_phase_raises(self) -> None:
        sess = MagicMock(spec=requests.Session)
        job_url = "https://gea.esac.esa.int/tap-server/tap/async/badjob"
        sess.request.side_effect = [
            make_mock_response(200, headers={"Location": job_url}, text="<uws:phase>EXECUTING</uws:phase>"),
            make_mock_response(200, text="<uws:job><uws:phase>ERROR</uws:phase><uws:message>ADQL syntax</uws:message></uws:job>"),
        ]
        with self.assertRaises(TapQueryError):
            run_tap_async(
                "SELECT BAD",
                "https://gea.esac.esa.int/tap-server/tap/async",
                session=sess,
                sleep_fn=lambda _: None,
            )

    def test_query_chunked_combines_results_and_logs_partial_errors(self) -> None:
        sess = MagicMock(spec=requests.Session)
        sess.request.side_effect = [
            make_mock_response(200, text="id,val\n1,10\n"),
            make_mock_response(400, text="bad chunk query"),
            make_mock_response(200, text="id,val\n2,20\n"),
        ]
        res = query_chunked(
            "SELECT id, val FROM t WHERE plx BETWEEN {lo} AND {hi}",
            [
                {"lo": 0.1, "hi": 0.5, "label": "shell_0"},
                {"lo": 0.5, "hi": 1.0, "label": "shell_1"},
                {"lo": 1.0, "hi": 2.0, "label": "shell_2"},
            ],
            "https://example.invalid/tap/sync",
            session=sess,
            max_attempts=1,
            sleep_fn=lambda _: None,
        )
        self.assertEqual(len(res.df), 2)
        self.assertEqual(len(res.queries), 2)
        self.assertEqual(len(res.errors), 1)
        self.assertIn("shell_1", res.errors[0])

    def test_parse_tap_formats(self) -> None:
        df_tsv = parse_tap_response(make_mock_response(200, text="a\tb\n1\t2\n"), output_format="tsv")
        self.assertEqual(list(df_tsv.columns), ["a", "b"])
        df_json = parse_tap_response(
            make_mock_response(200, text='{"metadata":[{"name":"x"}],"data":[[7]]}'),
            output_format="json",
        )
        self.assertEqual(int(df_json.iloc[0]["x"]), 7)


class TestCutoutsAndArtifactRubric(unittest.TestCase):
    """Test FITS epoch extraction, mocked cutout fetchers, rubric checks, and PNG plots."""

    def test_extract_fits_epoch_variants(self) -> None:
        ep_iso, src_iso = extract_fits_epoch({"DATE-OBS": "1993-04-15T12:00:00"})
        self.assertAlmostEqual(ep_iso, 1993.287, delta=0.02)
        self.assertTrue(src_iso.startswith("DATE-OBS:"))

        ep_dmy, _ = extract_fits_epoch({"DATE-OBS": "15/06/89"})
        self.assertAlmostEqual(ep_dmy, 1989.45, delta=0.05)

        ep_mjd, _ = extract_fits_epoch({"MJD-OBS": 51544.5})
        self.assertAlmostEqual(ep_mjd, 2000.0, delta=0.01)

        ep_kw, _ = extract_fits_epoch({"EPOCH": 1995.5})
        self.assertAlmostEqual(ep_kw, 1995.5, delta=1e-6)

        ep_fb, src_fb = extract_fits_epoch({}, fallback_epoch=1991.25)
        self.assertAlmostEqual(ep_fb, 1991.25)
        self.assertIn("FALLBACK", src_fb)

    def test_mocked_cutout_fetchers(self) -> None:
        img = make_point_source_image(size=48)
        fits_bytes = make_fits_bytes(img, {"DATE-OBS": "1992-07-01"})
        tar_bytes = make_tar_gz_unwise_bytes(img, img * 1.5)
        jpeg_bytes = make_jpeg_bytes(size=48)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            sess = MagicMock(spec=requests.Session)
            sess.request.side_effect = [
                make_mock_response(200, content=fits_bytes, url="https://legacysurvey.org/fits"),
                make_mock_response(200, content=jpeg_bytes, url="https://legacysurvey.org/jpeg"),
                make_mock_response(200, content=fits_bytes, url="https://skyview.gsfc.nasa.gov/fits"),
                make_mock_response(200, content=tar_bytes, url="https://unwise.me/tar"),
                make_mock_response(200, text="projcell subcell filter filename\n1 2 r /rings/ps1_r.fits\n"),
                make_mock_response(200, content=fits_bytes, url="https://ps1images.stsci.edu/fits"),
            ]

            ls_fits = fetch_legacysurvey_fits(150.0, 2.0, out_path=tmp / "ls.fits", session=sess)
            self.assertEqual(ls_fits["data"].shape, (48, 48))
            self.assertTrue(Path(ls_fits["path"]).is_file())

            ls_jpg = fetch_legacysurvey_jpeg(150.0, 2.0, out_path=tmp / "ls.jpg", session=sess)
            self.assertEqual(ls_jpg["image"].shape, (48, 48, 3))

            dss = fetch_dss2_fits(150.0, 2.0, out_path=tmp / "dss2.fits", session=sess)
            self.assertAlmostEqual(dss["epoch_year"], 1992.5, delta=0.05)

            unw = fetch_unwise_cutout(150.0, 2.0, out_dir=tmp / "unwise", session=sess)
            self.assertIn("W1", unw["bands"])
            self.assertIn("W2", unw["bands"])
            self.assertEqual(len(unw["paths"]), 2)

            ps1 = fetch_ps1_cutout(150.0, 2.0, filters="r", out_path=tmp / "ps1.fits", session=sess)
            self.assertEqual(ps1["data"].shape, (48, 48))

    def test_evaluate_cutout_rubric_point_source_pass_and_failures(self) -> None:
        clean = make_point_source_image(size=97, pixscale_arcsec=0.262, fwhm_arcsec=1.3, peak=600.0)
        res_clean = evaluate_cutout_rubric(clean, 0.262, mode="point_source", nearby_sources=[])
        self.assertTrue(res_clean["pass"], msg=f"Expected clean star pass, got {res_clean}")

        # 1. Flat-topped saturation
        sat = inject_saturation(clean, nan_core=False, flat_top_value=65535.0)
        res_sat = evaluate_cutout_rubric(sat, 0.262, mode="point_source", nearby_sources=[])
        self.assertFalse(res_sat["pass"])
        self.assertFalse(res_sat["checks"]["saturation_check"]["pass"])

        # 2. NaN bleed in inner 10"
        nan_img = inject_saturation(clean, nan_core=True)
        res_nan = evaluate_cutout_rubric(nan_img, 0.262, mode="point_source", nearby_sources=[])
        self.assertFalse(res_nan["pass"])
        self.assertFalse(res_nan["checks"]["saturation_check"]["pass"])

        # 3. Diffraction spikes (cardinal and diagonal)
        spiked = inject_diffraction_spikes(clean, 0.262, amplitude=300.0, diagonal=False)
        res_spike = evaluate_cutout_rubric(spiked, 0.262, mode="point_source", nearby_sources=[])
        self.assertFalse(res_spike["pass"])
        self.assertFalse(res_spike["checks"]["diffraction_spike_check"]["pass"])

        diag_spiked = inject_diffraction_spikes(clean, 0.262, amplitude=300.0, diagonal=True)
        res_diag = evaluate_cutout_rubric(diag_spiked, 0.262, mode="point_source", nearby_sources=[])
        self.assertFalse(res_diag["pass"])
        self.assertFalse(res_diag["checks"]["diffraction_spike_check"]["pass"])

        # 4. Blended secondary pixel peak inside 6"
        blended = add_gaussian_source(clean, dx_arcsec=3.2, dy_arcsec=0.5, pixscale_arcsec=0.262, peak=350.0)
        res_blend = evaluate_cutout_rubric(blended, 0.262, mode="point_source", nearby_sources=[])
        self.assertFalse(res_blend["pass"])
        self.assertFalse(res_blend["checks"]["blending_crowding_check"]["pass"])

        # 5. Catalog neighbor within WISE 6" PSF
        res_cat_blend = evaluate_cutout_rubric(
            clean,
            0.262,
            mode="point_source",
            nearby_sources=[{"sep_arcsec": 4.8, "mag": 17.5, "band": "W1"}],
        )
        self.assertFalse(res_cat_blend["pass"])
        self.assertFalse(res_cat_blend["checks"]["blending_crowding_check"]["pass"])

        # 6. Bright star halo G < 11 within 30" or G < 8 within 90"
        res_halo = evaluate_cutout_rubric(
            clean,
            0.262,
            mode="point_source",
            nearby_sources=[{"sep_arcsec": 22.0, "mag": 9.8}],
        )
        self.assertFalse(res_halo["pass"])
        self.assertFalse(res_halo["checks"]["bright_star_halo_check"]["pass"])

        res_very_bright = evaluate_cutout_rubric(
            clean,
            0.262,
            mode="point_source",
            nearby_sources=[{"sep_arcsec": 75.0, "mag": 7.4}],
        )
        self.assertFalse(res_very_bright["pass"])
        self.assertFalse(res_very_bright["checks"]["bright_star_halo_check"]["pass"])

    def test_evaluate_cutout_rubric_extended_lens_allows_multi_knot_arcs(self) -> None:
        lens = make_einstein_ring_cutout(size=96, pixscale_arcsec=0.262, include_arcs=True)
        # In extended_lens mode, multi-knot lensed arcs in 1.0"-4.5" MUST NOT fail blending!
        res = evaluate_cutout_rubric(lens["resid_grz"][0], 0.262, mode="extended_lens", nearby_sources=[])
        self.assertTrue(res["pass"], msg=f"Expected extended_lens pass on multi-knot arcs, got {res}")

        # Bright foreground star G < 14 within 15" MUST fail extended_lens
        res_fg = evaluate_cutout_rubric(
            lens["resid_grz"][0],
            0.262,
            mode="extended_lens",
            nearby_sources=[{"sep_arcsec": 8.0, "mag": 13.2}],
        )
        self.assertFalse(res_fg["pass"])
        self.assertFalse(res_fg["checks"]["blending_crowding_check"]["pass"])

        # High-PM foreground star within 1.5" of core MUST fail extended_lens
        res_pm = evaluate_cutout_rubric(
            lens["resid_grz"][0],
            0.262,
            mode="extended_lens",
            nearby_sources=[{"sep_arcsec": 0.9, "mag": 17.0, "pm": 18.0}],
        )
        self.assertFalse(res_pm["pass"])

    def test_plotting_helpers_create_valid_pngs(self) -> None:
        clean = make_point_source_image(size=65)
        lc = make_tess_lightcurve()
        with tempfile.TemporaryDirectory() as tmpdir:
            cut_png = plot_multipanel_cutout(
                [
                    {
                        "title": "Optical",
                        "data": clean,
                        "pixscale_arcsec": 0.262,
                        "circles": [{"radius_arcsec": 6.0, "color": "cyan", "label": "6\" WISE"}],
                    },
                    {"title": "W1", "data": clean, "pixscale_arcsec": 2.75, "metrics_box": "sigma_W1_W2=5.2"},
                ],
                Path(tmpdir) / "cutout.png",
                title="Synthetic Cutout Test",
            )
            self.assertTrue(cut_png.is_file())
            self.assertGreater(cut_png.stat().st_size, 1000)
            with Image.open(cut_png) as im:
                self.assertEqual(im.format, "PNG")
                self.assertGreater(im.width, 100)
                self.assertGreater(im.height, 100)

            lc_png = plot_tess_lightcurve_3panel(
                Path(tmpdir) / "lc.png",
                lc["time"],
                lc["pdcsap_flux"],
                sap_flux=lc["sap_flux"],
                dip_time_d=1512.5,
                dip_duration_d=0.04,
                sap_bkg=lc["sap_bkg"],
                centroid_offset_px=np.hypot(lc["mom_centr1"] - 500.0, lc["mom_centr2"] - 500.0),
            )
            self.assertTrue(lc_png.is_file())
            self.assertGreater(lc_png.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
