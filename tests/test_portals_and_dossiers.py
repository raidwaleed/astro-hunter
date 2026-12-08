"""Offline acceptance tests for M5 portals/dossiers & post-run live artifact validation."""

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

from PIL import Image
import requests

from discovery_pipeline.common.config import (
    ALLOWED_TARGET_PORTALS,
    BASELINE_CHECKSUMS_PATH,
    DOSSIERS_DIR,
    FOLLOWUP_DOSSIERS,
    PORTAL_DEFINITIONS,
    PRIMARY_PORTALS,
    SUBMISSIONS_DIR,
    TRACK_OUTPUT_DIRS,
    WORKSPACE_ROOT,
)
from discovery_pipeline.common.isolation import verify_isolation
from discovery_pipeline.common.schemas import (
    CandidateRecord,
    QueryFunnel,
    validate_query_funnel,
    validate_vetted_csv,
    validate_vetting_audit,
    write_candidates_csv,
    write_query_funnel,
)
from discovery_pipeline.reporting.dossiers import generate_all_dossiers
from discovery_pipeline.reporting.portals import (
    build_portal_payload,
    probe_all_portals,
    validate_portal_key,
)
from discovery_pipeline.run_all import parse_tracks_arg, run_pipeline
from tests.fixtures.synthetic import make_json_response, make_mock_response


def _live_run_outputs_present() -> bool:
    return (SUBMISSIONS_DIR / "submission_log.json").is_file() and all(
        (d / "query_funnel.json").is_file() for d in TRACK_OUTPUT_DIRS.values()
    )


class TestPortalRegistryAndProbing(unittest.TestCase):
    """Verify portal enum, payload builder, and mocked safe HTTP/Panoptes probes."""

    def test_all_portals_defined_and_non_auto_post(self) -> None:
        self.assertEqual(set(PORTAL_DEFINITIONS.keys()), set(ALLOWED_TARGET_PORTALS))
        for key in PRIMARY_PORTALS:
            pdef = PORTAL_DEFINITIONS[key]
            self.assertEqual(pdef["tier"], "PRIMARY")
            self.assertTrue(pdef["url"].startswith("https://"))
            self.assertGreater(len(pdef["probe_endpoints"]), 0)
            self.assertFalse(pdef["supports_unauthenticated_post"])
            self.assertEqual(validate_portal_key(key), key)
        for key in FOLLOWUP_DOSSIERS:
            self.assertEqual(PORTAL_DEFINITIONS[key]["tier"], "FOLLOWUP_DOSSIER")
            self.assertEqual(validate_portal_key(key), key)

    def test_mocked_probe_all_portals_logs_constraints_and_matched_candidates(self) -> None:
        def _fake_request(method: str, url: str, **kwargs) -> requests.Response:
            assert method.upper() == "GET", "Probes must NEVER issue non-GET requests"
            low = url.lower()
            if "zooniverse.org/api/projects" in low:
                return make_json_response(
                    {"projects": [{"id": 123, "slug": "demo", "display_name": "Demo", "classifications_count": 99}]},
                    url=url,
                )
            if "users/sign_in" in low:
                return make_mock_response(
                    200,
                    text='<form action="/users/sign_in"><input name="authenticity_token"/><input type="password"/></form>',
                    url=url,
                )
            if "docs.google.com/forms" in low:
                return make_mock_response(
                    200,
                    text='<form><input type="hidden" name="fbzx" value="12345"/>Sign in to continue</form>',
                    url=url,
                )
            if "talk" in low:
                return make_mock_response(
                    200,
                    text='<a href="https://docs.google.com/forms/d/e/1FAIpQLSfg-JRaoTQ9V0miAmH05kBDole9O_pUmIVKxXXBd9FlA77D-g/viewform">WD Form</a>',
                    url=url,
                )
            if "exofop.ipac.caltech.edu" in low:
                return make_mock_response(
                    200,
                    text='<html>Login required <input type="password"/></html>',
                    headers={"Set-Cookie": "exofop_sess=abc"},
                    url=url,
                )
            if "aavso.org/vsx" in low:
                return make_mock_response(
                    200,
                    text='<html><input name="csrfmiddlewaretoken"/><div class="g-recaptcha"></div></html>',
                    headers={"Set-Cookie": "vsx_sess=xyz"},
                    url=url,
                )
            return make_mock_response(200, text="<html>OK</html>", url=url)

        sess = MagicMock(spec=requests.Session)
        sess.request.side_effect = _fake_request

        candidates = [
            {
                "candidate_id": "WD_GaiaDR3_111",
                "track": "wd_debris",
                "target_portal": "BACKYARD_WORLDS_WD",
                "secondary_portals": "NASA_DISK_DETECTIVE",
            },
            {
                "candidate_id": "ER_LSDR10_150_2",
                "track": "einstein_rings",
                "target_portal": "SPACE_WARPS",
                "secondary_portals": "",
            },
            {
                "candidate_id": "HVS_GaiaDR3_999",
                "track": "hypervelocity",
                "target_portal": "GAIA_SIMBAD_FOLLOWUP_DOSSIER",
                "secondary_portals": "",
            },
        ]
        dossiers_map = {
            "WD_GaiaDR3_111": "dossiers/wd_debris/WD_GaiaDR3_111/dossier.md",
            "ER_LSDR10_150_2": "dossiers/einstein_rings/ER_LSDR10_150_2/dossier.md",
            "HVS_GaiaDR3_999": "dossiers/hypervelocity/HVS_GaiaDR3_999/dossier.md",
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            log = probe_all_portals(
                session=sess,
                candidates=candidates,
                dossiers_by_candidate=dossiers_map,
                output_dir=tmpdir,
                submit_live=True,  # safety guard must still block unauthenticated POSTs
                dry_run=False,
            )
            self.assertEqual(set(log["portals"].keys()), set(PRIMARY_PORTALS))
            self.assertEqual(log["total_vetted_candidates"], 3)
            self.assertEqual(log["portals"]["BACKYARD_WORLDS_WD"]["matched_candidate_ids"], ["WD_GaiaDR3_111"])
            self.assertEqual(log["portals"]["NASA_DISK_DETECTIVE"]["matched_candidate_ids"], [])
            self.assertEqual(log["portals"]["NASA_DISK_DETECTIVE"]["secondary_candidate_ids"], ["WD_GaiaDR3_111"])
            self.assertEqual(log["portals"]["SPACE_WARPS"]["matched_candidate_ids"], ["ER_LSDR10_150_2"])
            self.assertEqual(
                log["followup_dossiers"]["GAIA_SIMBAD_FOLLOWUP_DOSSIER"]["matched_candidate_ids"],
                ["HVS_GaiaDR3_999"],
            )
            for pkey in PRIMARY_PORTALS:
                self.assertFalse(log["portals"][pkey]["programmatic_post_attempted"])
                self.assertFalse(log["portals"][pkey]["programmatic_post_succeeded"])
            self.assertTrue((Path(tmpdir) / "submission_log.json").is_file())
            self.assertTrue((Path(tmpdir) / "submission_summary.md").is_file())


class TestDossiersAndRunAllOffline(unittest.TestCase):
    """Test offline dossier generation, empty-track resilience, and run_all report-only path."""

    def test_generate_all_dossiers_populated_and_empty_tracks(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            ws = Path(tmpdir)
            t1 = ws / "track_wd_debris"
            t2 = ws / "track_einstein_rings"
            t3 = ws / "track_hypervelocity"
            for td, tname in ((t1, "wd_debris"), (t2, "einstein_rings"), (t3, "hypervelocity")):
                td.mkdir(parents=True)
                write_query_funnel(QueryFunnel(track=tname), td / "query_funnel.json")

            # Create a dummy cutout PNG in t1
            cut_png = t1 / "cutouts" / "WD_GaiaDR3_111.png"
            cut_png.parent.mkdir(parents=True)
            Image.new("RGB", (200, 150), color=(20, 40, 80)).save(cut_png)

            cand1 = CandidateRecord.from_coordinates(
                candidate_id="WD_GaiaDR3_111",
                track="wd_debris",
                coord_epoch="J2016.0",
                ra_deg=190.123456,
                dec_deg=35.654321,
                primary_catalog_id="Gaia DR3 111",
                secondary_catalog_ids="AllWISE J1240+3539",
                pmra_mas_yr=12.0,
                pmdec_mas_yr=-8.0,
                parallax_mas=15.0,
                target_portal="BACKYARD_WORLDS_WD",
                secondary_portals="NASA_DISK_DETECTIVE",
                cutout_png_path=str(cut_png.relative_to(ws)),
                artifact_rubric_pass=True,
                artifact_rubric_notes="PASS",
                vetting_status="VETTED_SUBMISSION_READY",
                extra_fields={"sigma_w1_w2": 5.4, "delta_g_w2": 1.9},
            )
            write_candidates_csv([cand1], t1 / "vetted_candidates.csv", require_vetted=True)
            # Empty header-only CSVs for Tracks 2 and 3 (empty-track resilience)
            write_candidates_csv([], t2 / "vetted_candidates.csv", require_vetted=True)
            write_candidates_csv([], t3 / "vetted_candidates.csv", require_vetted=True)

            dossiers_root = ws / "dossiers"
            sub_root = ws / "submissions"
            summary = generate_all_dossiers(
                track_dirs={"wd_debris": t1, "einstein_rings": t2, "hypervelocity": t3},
                dossiers_root=dossiers_root,
                workspace_root=ws,
            )
            self.assertEqual(summary["dossiers_written"], 1)
            self.assertTrue((dossiers_root / "README_INDEX.md").is_file())
            dossier_md = dossiers_root / "wd_debris" / "WD_GaiaDR3_111" / "dossier.md"
            payload_json = dossiers_root / "wd_debris" / "WD_GaiaDR3_111" / "payload.json"
            self.assertTrue(dossier_md.is_file())
            self.assertTrue(payload_json.is_file())

            payload = json.loads(payload_json.read_text(encoding="utf-8"))
            self.assertEqual(payload["candidate_id"], "WD_GaiaDR3_111")
            self.assertEqual(payload["target_portal"], "BACKYARD_WORLDS_WD")
            self.assertIn("ra_j2000_deg", payload["coordinates"])
            self.assertIn("ra_j2016_deg", payload["coordinates"])
            self.assertTrue(payload["artifacts"]["cutout_png"]["exists_on_disk"])
            self.assertGreater(len(payload["submission_instructions"]), 0)

            # Test build_portal_payload directly
            direct_payload = build_portal_payload(cand1.to_row())
            self.assertEqual(direct_payload["target_portal"], "BACKYARD_WORLDS_WD")

            # Test run_pipeline in report_only + dry_run mode
            pipe_res = run_pipeline(
                tracks=["wd_debris", "einstein_rings", "hypervelocity"],
                report_only=True,
                dry_run=True,
                no_probe=True,
                verify_isolation_flag=False,
                track_output_dirs={"wd_debris": t1, "einstein_rings": t2, "hypervelocity": t3},
                dossiers_dir=dossiers_root,
                submissions_dir=sub_root,
                workspace_root=ws,
            )
            self.assertEqual(pipe_res["dossiers_written"], 1)
            self.assertTrue(Path(pipe_res["submission_log_path"]).is_file())

    def test_parse_tracks_arg(self) -> None:
        self.assertEqual(parse_tracks_arg("all"), ["wd_debris", "einstein_rings", "hypervelocity"])
        self.assertEqual(parse_tracks_arg("wd_debris,hypervelocity"), ["wd_debris", "hypervelocity"])
        with self.assertRaises(ValueError):
            parse_tracks_arg("bogus_track")


class TestPostRunArtifactsIfPresent(unittest.TestCase):
    """Validate live on-disk pipeline outputs & final isolation when a live run has completed."""

    @unittest.skipUnless(_live_run_outputs_present(), "Live pipeline outputs not yet present on disk")
    def test_live_track_outputs_dossiers_submissions_and_isolation(self) -> None:
        summary = verify_isolation(root_dir=WORKSPACE_ROOT, manifest_path=BASELINE_CHECKSUMS_PATH)
        self.assertGreater(summary["verified_files"], 0)

        for track, out_dir in TRACK_OUTPUT_DIRS.items():
            funnel = json.loads((out_dir / "query_funnel.json").read_text(encoding="utf-8"))
            validate_query_funnel(funnel)
            self.assertEqual(funnel["track"], track)

            audit = json.loads((out_dir / "vetting_audit.json").read_text(encoding="utf-8"))
            validate_vetting_audit(audit)

            df = validate_vetted_csv(out_dir / "vetted_candidates.csv", require_vetted_status=True)
            for _, row in df.iterrows():
                cid = str(row["candidate_id"])
                cut_path_str = str(row.get("cutout_png_path") or "").strip()
                if cut_path_str and cut_path_str.lower() != "nan":
                    cut_path = Path(cut_path_str)
                    if not cut_path.is_absolute():
                        cut_path = WORKSPACE_ROOT / cut_path
                    self.assertTrue(cut_path.is_file(), f"Missing cutout PNG for {cid}: {cut_path}")
                    with Image.open(cut_path) as im:
                        self.assertGreater(im.width, 100)
                        self.assertGreater(im.height, 100)

                dossier_dir = DOSSIERS_DIR / track / cid
                self.assertTrue((dossier_dir / "dossier.md").is_file(), f"Missing dossier.md for {cid}")
                payload_path = dossier_dir / "payload.json"
                self.assertTrue(payload_path.is_file(), f"Missing payload.json for {cid}")
                payload = json.loads(payload_path.read_text(encoding="utf-8"))
                self.assertEqual(payload.get("candidate_id"), cid)
                self.assertIn(payload.get("target_portal"), ALLOWED_TARGET_PORTALS)

        sub_log = json.loads((SUBMISSIONS_DIR / "submission_log.json").read_text(encoding="utf-8"))
        logged_portals = set((sub_log.get("portals") or {}).keys())
        self.assertTrue(
            PRIMARY_PORTALS.issubset(logged_portals),
            f"Missing primary portals in submission_log.json: {PRIMARY_PORTALS - logged_portals}",
        )


if __name__ == "__main__":
    unittest.main()
