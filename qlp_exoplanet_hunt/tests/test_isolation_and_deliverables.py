"""Static isolation checks and live deliverable integrity tests."""

from __future__ import annotations

import ast
import csv
import os
import unittest
from pathlib import Path

import pandas as pd


HUNT_ROOT = Path(__file__).resolve().parents[1]

SPEC_CSV_COLUMNS = [
    "tic", "sectors", "ra_deg", "dec_deg", "ra_hms", "dec_dms", "tmag", "teff", "radius_rsun",
    "transit_type", "n_transits", "period_d", "epoch_btjd", "epoch_bjd_tdb", "duration_hr",
    "depth_ppm", "depth_err_ppm", "rp_rearth", "snr", "bls_sde", "oot_sigma_ppm",
    "v_ratio", "sym_ratio", "sap_depth_ppm", "sap_depth_sig", "sap_det_ratio",
    "bkg_shift", "bkg_sig", "bkg_peak_sig", "oot_step_ppm", "edge_dist_hr", "min_gap_dist_hr",
    "odd_depth_ppm", "even_depth_ppm", "odd_even_diff_frac", "odd_even_sig",
    "sec_depth_ppm", "sec_snr", "sap_centroid_px", "sap_centroid_sig",
    "tpf_sector", "tpf_offset_px", "tpf_offset_arcsec", "tpf_diff_snr", "tpf_ra_deg", "tpf_dec_deg", "tpf_flag",
    "simbad_status", "simbad_main_id", "simbad_otype", "simbad_sep_arcsec",
    "gaia_status", "gaia_source_id", "gaia_ruwe", "gaia_gmag", "gaia_mg", "gaia_bprp",
    "gaia_bright_nb_21arcsec", "gaia_bright_nb_42arcsec", "gaia_worst_nb",
    "exofop_status", "exofop_url", "vet_status", "reject_reasons", "clean_score",
    "lc_plot_path", "tpf_plot_path", "dossier_md_path", "ctoi_payload_path",
]

FORBIDDEN_IMPORT_PREFIXES = (
    "swarm_",
    "discovery_pipeline",
)

EAGER_SUBMODULES = {
    "plotting",
    "tpf_diff",
    "catalogs",
    "qlp_io",
    "transit_search",
    "vetting",
    "dossiers",
}


class TestWorkspaceIsolationStatic(unittest.TestCase):
    def _top_level_py_files(self) -> list[Path]:
        return sorted(p for p in HUNT_ROOT.glob("*.py") if p.is_file())

    def test_no_forbidden_imports_or_excessive_max_workers(self):
        py_files = self._top_level_py_files()
        self.assertGreater(len(py_files), 0, "Expected module *.py files under qlp_exoplanet_hunt/")

        for py_path in py_files:
            source = py_path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(py_path))

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        for bad in FORBIDDEN_IMPORT_PREFIXES:
                            self.assertFalse(
                                alias.name.startswith(bad),
                                f"{py_path.name} imports forbidden module {alias.name}",
                            )
                elif isinstance(node, ast.ImportFrom):
                    mod = node.module or ""
                    for bad in FORBIDDEN_IMPORT_PREFIXES:
                        self.assertFalse(
                            mod.startswith(bad),
                            f"{py_path.name} imports from forbidden module {mod}",
                        )
                elif isinstance(node, ast.Call):
                    # Check explicit max_workers=<int> keyword argument
                    for kw in node.keywords:
                        if kw.arg == "max_workers" and isinstance(kw.value, ast.Constant):
                            if isinstance(kw.value.value, int):
                                self.assertLessEqual(
                                    kw.value.value,
                                    8,
                                    f"{py_path.name} hardcodes max_workers={kw.value.value} > 8",
                                )
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name) and target.id == "MAX_WORKERS":
                            if isinstance(node.value, ast.Constant) and isinstance(node.value.value, int):
                                self.assertLessEqual(
                                    node.value.value,
                                    8,
                                    f"{py_path.name} sets MAX_WORKERS={node.value.value} > 8",
                                )

    def test_init_does_not_eagerly_import_submodules(self):
        init_path = HUNT_ROOT / "__init__.py"
        self.assertTrue(init_path.exists(), "__init__.py missing")
        tree = ast.parse(init_path.read_text(encoding="utf-8"), filename=str(init_path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    leaf = alias.name.split(".")[-1]
                    self.assertNotIn(
                        leaf,
                        EAGER_SUBMODULES,
                        f"__init__.py eagerly imports {alias.name}",
                    )
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                leaf = mod.split(".")[-1]
                self.assertNotIn(leaf, EAGER_SUBMODULES, f"__init__.py eagerly imports {mod}")
                for alias in node.names:
                    self.assertNotIn(
                        alias.name,
                        EAGER_SUBMODULES,
                        f"__init__.py eagerly imports {alias.name}",
                    )

    def test_simbad_url_points_to_harvard_mirror(self):
        from qlp_exoplanet_hunt import config

        self.assertEqual(
            config.SIMBAD_TAP_URL,
            "https://simbad.harvard.edu/simbad/sim-tap/sync",
        )
        # Also verify no cdsarc/u-strasbg simbad TAP URL is hardcoded in qlp_exoplanet_hunt/*.py
        for py_path in self._top_level_py_files():
            text = py_path.read_text(encoding="utf-8")
            self.assertNotIn("simbad.u-strasbg.fr", text)
            self.assertNotIn("simbad.cds.unistra.fr", text)


class TestDeliverablesIntegrity(unittest.TestCase):
    def test_live_deliverables_when_present_or_required(self):
        vetted_csv = HUNT_ROOT / "vetted_qlp_exoplanets.csv"
        audit_csv = HUNT_ROOT / "vetting_audit.csv"
        require_live = os.environ.get("REQUIRE_LIVE_DELIVERABLES", "0") == "1"

        if not vetted_csv.exists() and not require_live:
            self.skipTest(
                "Live M4 deliverables not yet generated; set REQUIRE_LIVE_DELIVERABLES=1 to enforce"
            )

        self.assertTrue(vetted_csv.exists(), f"Missing {vetted_csv}")
        self.assertTrue(audit_csv.exists(), f"Missing {audit_csv}")
        self.assertTrue((HUNT_ROOT / "dossiers" / "README_INDEX.md").exists())
        self.assertTrue((HUNT_ROOT / "dossiers" / "exofop_ctoi_upload.csv").exists())

        with open(vetted_csv, newline="", encoding="utf-8") as fh:
            header = next(csv.reader(fh))
            self.assertEqual(header, SPEC_CSV_COLUMNS)

        with open(audit_csv, newline="", encoding="utf-8") as fh:
            header = next(csv.reader(fh))
            self.assertEqual(header, SPEC_CSV_COLUMNS)

        for df_path in (vetted_csv, audit_csv):
            df = pd.read_csv(df_path)
            if len(df) > 0:
                self.assertTrue(((df["tmag"] >= 9.0) & (df["tmag"] <= 13.5)).all())
                self.assertTrue((df["teff"] < 4800.0).all())
                self.assertTrue(((df["radius_rsun"] >= 0.08) & (df["radius_rsun"] < 0.80)).all())

        vetted_df = pd.read_csv(vetted_csv)
        for _, row in vetted_df.iterrows():
            self.assertEqual(row["vet_status"], "PASS")
            self.assertLess(float(row["tpf_offset_px"]), 0.50)
            self.assertEqual(row["simbad_status"], "OK")
            self.assertEqual(row["gaia_status"], "OK")
            self.assertEqual(row["exofop_status"], "TOI=0,cTOI=0")

            for col in ("lc_plot_path", "tpf_plot_path", "dossier_md_path", "ctoi_payload_path"):
                rel = Path(str(row[col]))
                self.assertFalse(rel.is_absolute(), f"{col} must be relative: {rel}")
                target = (HUNT_ROOT / rel).resolve()
                self.assertTrue(str(target).startswith(str(HUNT_ROOT.resolve())))
                self.assertTrue(target.exists(), f"Missing deliverable artifact: {target}")
                self.assertGreater(target.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
