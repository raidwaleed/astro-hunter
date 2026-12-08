"""Offline acceptance tests for workspace isolation and baseline_checksums.json."""

from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from discovery_pipeline.common.config import BASELINE_CHECKSUMS_PATH, PIPELINE_ROOT, WORKSPACE_ROOT
from discovery_pipeline.common.isolation import (
    PROTECTED_DIRS,
    PROTECTED_FILES,
    IsolationError,
    collect_protected_inventory,
    snapshot_baseline,
    verify_isolation,
)


class TestIsolationAndBaseline(unittest.TestCase):
    """Verify baseline checksum coverage, live workspace integrity, and tamper detection."""

    def test_baseline_manifest_exists_and_covers_all_protected_targets(self) -> None:
        self.assertTrue(
            BASELINE_CHECKSUMS_PATH.is_file(),
            f"Missing baseline manifest at {BASELINE_CHECKSUMS_PATH}",
        )
        manifest = json.loads(BASELINE_CHECKSUMS_PATH.read_text(encoding="utf-8"))
        self.assertIsInstance(manifest, dict)
        self.assertGreater(len(manifest), 0)

        for rel_path, meta in manifest.items():
            self.assertIsInstance(rel_path, str)
            self.assertIsInstance(meta, dict)
            self.assertEqual(set(meta.keys()), {"size", "sha256", "mtime_ns"})
            self.assertIsInstance(meta["size"], int)
            self.assertIsInstance(meta["mtime_ns"], int)
            self.assertIsInstance(meta["sha256"], str)
            self.assertEqual(len(meta["sha256"]), 64)

        expected_swarm = {
            "swarm_brown_dwarfs",
            "swarm_comets",
            "swarm_supernovae",
            "swarm_tess_planets",
            "swarm_variables",
            "swarm_verified",
            "swarm_wd_debris",
        }
        self.assertTrue(expected_swarm.issubset(set(PROTECTED_DIRS)))

        manifest_keys = set(manifest.keys())
        for pdir in PROTECTED_DIRS:
            self.assertTrue(
                any(k.startswith(f"{pdir}/") for k in manifest_keys),
                f"Protected directory {pdir} has no entries in baseline_checksums.json",
            )
        for pfile in PROTECTED_FILES:
            self.assertIn(pfile, manifest_keys, f"Protected root script {pfile} missing from manifest")

    def test_live_workspace_isolation_intact(self) -> None:
        summary = verify_isolation(
            root_dir=WORKSPACE_ROOT,
            manifest_path=BASELINE_CHECKSUMS_PATH,
        )
        self.assertGreater(summary["verified_files"], 50)
        self.assertEqual(summary["protected_dirs"], len(PROTECTED_DIRS))
        self.assertEqual(summary["protected_files"], len(PROTECTED_FILES))

    def test_verify_isolation_detects_tampering_in_temp_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            swarm_dir = root / "swarm_wd_debris"
            swarm_dir.mkdir(parents=True)
            f1 = swarm_dir / "sample.csv"
            f1.write_text("col\n1\n", encoding="utf-8")
            root_script = root / "verify_movers.py"
            root_script.write_text("# protected\n", encoding="utf-8")
            manifest = root / "baseline.json"

            snapshot_baseline(
                root_dir=root,
                manifest_path=manifest,
                protected_dirs=("swarm_wd_debris",),
                protected_files=("verify_movers.py",),
            )
            res = verify_isolation(
                root_dir=root,
                manifest_path=manifest,
                protected_dirs=("swarm_wd_debris",),
                protected_files=("verify_movers.py",),
            )
            self.assertEqual(res["verified_files"], 2)

            # 1. Modify content
            f1.write_text("col\n2\n", encoding="utf-8")
            with self.assertRaises(IsolationError) as ctx:
                verify_isolation(
                    root_dir=root,
                    manifest_path=manifest,
                    protected_dirs=("swarm_wd_debris",),
                    protected_files=("verify_movers.py",),
                )
            self.assertIn("modified=", str(ctx.exception))

            # Restore exact bytes and test mtime_ns change
            f1.write_text("col\n1\n", encoding="utf-8")
            stat = f1.stat()
            os.utime(f1, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000_000))
            with self.assertRaises(IsolationError) as ctx_mtime:
                verify_isolation(
                    root_dir=root,
                    manifest_path=manifest,
                    protected_dirs=("swarm_wd_debris",),
                    protected_files=("verify_movers.py",),
                )
            self.assertIn("mtime_ns changed", str(ctx_mtime.exception))

            # Re-snapshot then test file addition
            snapshot_baseline(
                root_dir=root,
                manifest_path=manifest,
                protected_dirs=("swarm_wd_debris",),
                protected_files=("verify_movers.py",),
            )
            extra = swarm_dir / "stray_output.txt"
            extra.write_text("oops", encoding="utf-8")
            with self.assertRaises(IsolationError) as ctx_add:
                verify_isolation(
                    root_dir=root,
                    manifest_path=manifest,
                    protected_dirs=("swarm_wd_debris",),
                    protected_files=("verify_movers.py",),
                )
            self.assertIn("added=", str(ctx_add.exception))
            extra.unlink()

            # Test deletion
            root_script.unlink()
            with self.assertRaises(IsolationError):
                verify_isolation(
                    root_dir=root,
                    manifest_path=manifest,
                    protected_dirs=("swarm_wd_debris",),
                    protected_files=("verify_movers.py",),
                )

    def test_collect_protected_inventory_requires_existing_roots(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(IsolationError):
                collect_protected_inventory(
                    root_dir=tmpdir,
                    protected_dirs=("nonexistent_swarm_dir",),
                    protected_files=(),
                    require_all_roots=True,
                )

    def test_discovery_pipeline_imports_no_protected_modules(self) -> None:
        forbidden_prefixes = tuple(PROTECTED_DIRS) + tuple(Path(f).stem for f in PROTECTED_FILES)
        py_files = sorted(PIPELINE_ROOT.rglob("*.py"))
        self.assertGreater(len(py_files), 0)
        for py_path in py_files:
            tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        self.assertNotIn(
                            top,
                            forbidden_prefixes,
                            f"{py_path} must not import protected module {alias.name}",
                        )
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    self.assertNotIn(
                        top,
                        forbidden_prefixes,
                        f"{py_path} must not import from protected module {node.module}",
                    )


if __name__ == "__main__":
    unittest.main()
