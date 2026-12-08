"""Baseline checksum snapshot and post-run isolation verification."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Iterable

from .config import BASELINE_CHECKSUMS_PATH, WORKSPACE_ROOT

PROTECTED_DIRS: tuple[str, ...] = (
    "swarm_brown_dwarfs",
    "swarm_comets",
    "swarm_supernovae",
    "swarm_tess_planets",
    "swarm_variables",
    "swarm_verified",
    "swarm_wd_debris",
    "results_brown_dwarfs",
    "results_brown_dwarfs_v2",
    "results_tess",
)

PROTECTED_FILES: tuple[str, ...] = (
    "brown_dwarf_hunter.py",
    "brown_dwarf_hunter_v2.py",
    "refine_tic_419729543.py",
    "tess_exoplanet_hunter.py",
    "tess_exoplanet_hunter_v2.py",
    "verify_movers.py",
    "vet_brown_dwarfs.py",
    "vet_tic_419729543.py",
)


class IsolationError(RuntimeError):
    """Raised when any protected file or directory is modified, added, or removed."""


def _sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def compute_file_metadata(path: Path) -> dict[str, int | str]:
    """Compute exact size, sha256, and mtime_ns for a single file."""
    stat = path.stat()
    return {
        "size": int(stat.st_size),
        "sha256": _sha256_file(path),
        "mtime_ns": int(stat.st_mtime_ns),
    }


def collect_protected_inventory(
    root_dir: Path | str = WORKSPACE_ROOT,
    protected_dirs: Iterable[str] = PROTECTED_DIRS,
    protected_files: Iterable[str] = PROTECTED_FILES,
    require_all_roots: bool = True,
) -> dict[str, dict[str, int | str]]:
    """Collect deterministic file inventory for all protected directories and files."""
    root = Path(root_dir).resolve()
    inventory: dict[str, dict[str, int | str]] = {}
    missing_roots: list[str] = []

    for rel_dir in protected_dirs:
        dir_path = root / rel_dir
        if not dir_path.is_dir():
            missing_roots.append(rel_dir)
            continue
        for current_root, dirnames, filenames in os.walk(dir_path):
            dirnames.sort()
            filenames.sort()
            current_path = Path(current_root)
            for fname in filenames:
                fpath = current_path / fname
                rel_path = fpath.relative_to(root).as_posix()
                inventory[rel_path] = compute_file_metadata(fpath)

    for rel_file in protected_files:
        fpath = root / rel_file
        if not fpath.is_file():
            missing_roots.append(rel_file)
            continue
        rel_path = fpath.relative_to(root).as_posix()
        inventory[rel_path] = compute_file_metadata(fpath)

    if require_all_roots and missing_roots:
        raise IsolationError(
            f"Protected baseline targets missing under {root}: {', '.join(missing_roots)}"
        )

    return dict(sorted(inventory.items()))


def snapshot_baseline(
    root_dir: Path | str = WORKSPACE_ROOT,
    manifest_path: Path | str = BASELINE_CHECKSUMS_PATH,
    protected_dirs: Iterable[str] = PROTECTED_DIRS,
    protected_files: Iterable[str] = PROTECTED_FILES,
    require_all_roots: bool = True,
) -> dict[str, dict[str, int | str]]:
    """Capture baseline checksums JSON to disk and return the inventory dict."""
    inventory = collect_protected_inventory(
        root_dir=root_dir,
        protected_dirs=protected_dirs,
        protected_files=protected_files,
        require_all_roots=require_all_roots,
    )
    out_path = Path(manifest_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(inventory, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return inventory


def _load_manifest(manifest_path: Path) -> dict[str, dict[str, int | str]]:
    if not manifest_path.is_file():
        raise IsolationError(f"Baseline checksum manifest not found: {manifest_path}")
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and "files" in raw and isinstance(raw["files"], dict):
        return raw["files"]
    if not isinstance(raw, dict):
        raise IsolationError(f"Invalid baseline checksum manifest format: {manifest_path}")
    return raw


def verify_isolation(
    root_dir: Path | str = WORKSPACE_ROOT,
    manifest_path: Path | str = BASELINE_CHECKSUMS_PATH,
    protected_dirs: Iterable[str] = PROTECTED_DIRS,
    protected_files: Iterable[str] = PROTECTED_FILES,
    require_all_roots: bool = True,
) -> dict[str, int]:
    """Verify exact file-set, size, sha256, and mtime_ns equality against baseline."""
    manifest = _load_manifest(Path(manifest_path))
    current = collect_protected_inventory(
        root_dir=root_dir,
        protected_dirs=protected_dirs,
        protected_files=protected_files,
        require_all_roots=require_all_roots,
    )

    expected_keys = set(manifest.keys())
    current_keys = set(current.keys())

    added = sorted(current_keys - expected_keys)
    deleted = sorted(expected_keys - current_keys)
    modified: list[str] = []

    for rel_path in sorted(expected_keys & current_keys):
        exp = manifest[rel_path]
        cur = current[rel_path]
        diffs = [
            field
            for field in ("size", "sha256", "mtime_ns")
            if exp.get(field) != cur.get(field)
        ]
        if diffs:
            modified.append(f"{rel_path} ({', '.join(diffs)} changed)")

    if added or deleted or modified:
        problems: list[str] = []
        if added:
            problems.append(f"added={added[:10]}{'...' if len(added) > 10 else ''}")
        if deleted:
            problems.append(f"deleted={deleted[:10]}{'...' if len(deleted) > 10 else ''}")
        if modified:
            problems.append(f"modified={modified[:10]}{'...' if len(modified) > 10 else ''}")
        raise IsolationError("Isolation check failed: " + "; ".join(problems))

    return {
        "verified_files": len(current),
        "protected_dirs": len(tuple(protected_dirs)),
        "protected_files": len(tuple(protected_files)),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Snapshot and verify baseline checksums for protected astro-hunter files."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--snapshot", action="store_true", help="Capture baseline_checksums.json")
    group.add_argument("--verify", action="store_true", help="Verify against baseline_checksums.json")
    parser.add_argument("--root", type=Path, default=WORKSPACE_ROOT, help="Workspace root directory")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=BASELINE_CHECKSUMS_PATH,
        help="Path to baseline_checksums.json",
    )
    args = parser.parse_args(argv)

    try:
        if args.snapshot:
            inv = snapshot_baseline(root_dir=args.root, manifest_path=args.manifest)
            print(
                f"Baseline snapshot captured: {len(inv)} protected files written to {args.manifest}"
            )
            return 0
        summary = verify_isolation(root_dir=args.root, manifest_path=args.manifest)
        print(
            f"Isolation verified: {summary['verified_files']} files intact "
            f"across {summary['protected_dirs']} dirs and {summary['protected_files']} root scripts."
        )
        return 0
    except IsolationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
