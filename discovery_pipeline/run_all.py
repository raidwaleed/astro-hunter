"""Master CLI orchestrator for the coordinated multi-track astronomical discovery pipeline."""

from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path
import sys
from typing import Any, Callable, Mapping

from discovery_pipeline import ensure_writable_caches

ensure_writable_caches()

from discovery_pipeline.common.config import (  # noqa: E402
    BASELINE_CHECKSUMS_PATH,
    DOSSIERS_DIR,
    SUBMISSIONS_DIR,
    TRACK_OUTPUT_DIRS,
    WORKSPACE_ROOT,
    configure_matplotlib_agg,
)

configure_matplotlib_agg()

from discovery_pipeline.common.isolation import IsolationError, verify_isolation  # noqa: E402
from discovery_pipeline.common.schemas import VALID_TRACKS, validate_track_result  # noqa: E402
from discovery_pipeline.reporting.dossiers import generate_all_dossiers  # noqa: E402
from discovery_pipeline.reporting.portals import probe_all_portals  # noqa: E402

ORDERED_TRACKS: tuple[str, ...] = ("wd_debris", "einstein_rings", "hypervelocity")


def parse_tracks_arg(raw_tracks: str) -> list[str]:
    """Parse '--tracks all' or comma-separated track names in canonical order."""
    text = str(raw_tracks or "").strip()
    if not text:
        raise ValueError("--tracks must not be empty")
    if text.lower() == "all":
        return list(ORDERED_TRACKS)
    requested = [item.strip() for item in text.split(",") if item.strip()]
    if not requested:
        raise ValueError("--tracks must specify at least one valid track")
    invalid = [t for t in requested if t not in VALID_TRACKS]
    if invalid:
        raise ValueError(
            f"Unknown track(s): {', '.join(invalid)}. Valid options: {', '.join(ORDERED_TRACKS)}, all"
        )
    deduped: list[str] = []
    for t in requested:
        if t not in deduped:
            deduped.append(t)
    return deduped


def _load_track_runner(track_name: str) -> Callable[..., dict[str, Any]]:
    module = importlib.import_module(f"discovery_pipeline.tracks.{track_name}")
    runner = getattr(module, "run_track", None)
    if runner is None or not callable(runner):
        raise AttributeError(f"Track module discovery_pipeline.tracks.{track_name} missing callable run_track()")
    return runner


def run_pipeline(
    *,
    tracks: list[str] | None = None,
    max_candidates: int | None = None,
    dry_run: bool = False,
    report_only: bool = False,
    verify_isolation_flag: bool = False,
    submit_live: bool = False,
    no_probe: bool = False,
    reuse_probes: bool | None = None,
    track_output_dirs: Mapping[str, Path | str] | None = None,
    dossiers_dir: Path | str = DOSSIERS_DIR,
    submissions_dir: Path | str = SUBMISSIONS_DIR,
    workspace_root: Path | str = WORKSPACE_ROOT,
    manifest_path: Path | str = BASELINE_CHECKSUMS_PATH,
    session: Any = None,
) -> dict[str, Any]:
    """Execute selected tracks (unless report_only), build dossiers, probe portals, and verify isolation."""
    selected_tracks = list(tracks) if tracks is not None else list(ORDERED_TRACKS)
    dirs_map = {k: Path(v) for k, v in (track_output_dirs or TRACK_OUTPUT_DIRS).items()}
    ws_root = Path(workspace_root).resolve()

    if verify_isolation_flag:
        verify_isolation(root_dir=ws_root, manifest_path=manifest_path)

    track_results: dict[str, dict[str, Any]] = {}
    track_errors: list[str] = []

    if not report_only:
        for track in selected_tracks:
            out_dir = dirs_map[track]
            out_dir.mkdir(parents=True, exist_ok=True)
            runner = _load_track_runner(track)
            result = runner(
                output_dir=out_dir,
                max_candidates=max_candidates,
                dry_run=dry_run,
            )
            validate_track_result(result)
            track_results[track] = result
            for err in result.get("errors", []):
                track_errors.append(f"{track}: {err}")

    # Build dossiers across all configured track directories so README_INDEX.md stays complete.
    dossier_summary = generate_all_dossiers(
        track_dirs=dirs_map,
        dossiers_root=dossiers_dir,
        workspace_root=ws_root,
    )

    effective_dry_run = bool(dry_run or (no_probe and not reuse_probes))
    effective_reuse = (
        bool(reuse_probes)
        if reuse_probes is not None
        else bool(no_probe and not dry_run)
    )
    portal_log = probe_all_portals(
        session=session,
        candidates=dossier_summary["candidates"],
        dossiers_by_candidate=dossier_summary["dossiers_by_candidate"],
        output_dir=submissions_dir,
        submit_live=submit_live,
        dry_run=effective_dry_run,
        reuse_probes=effective_reuse,
    )

    isolation_summary: dict[str, int] | None = None
    if verify_isolation_flag:
        isolation_summary = verify_isolation(root_dir=ws_root, manifest_path=manifest_path)

    return {
        "selected_tracks": selected_tracks,
        "report_only": bool(report_only),
        "dry_run": bool(dry_run),
        "submit_live": bool(submit_live),
        "track_results": track_results,
        "track_errors": track_errors,
        "dossiers_written": dossier_summary["dossiers_written"],
        "dossiers_index_path": dossier_summary["index_path"],
        "track_summaries": dossier_summary["track_summaries"],
        "submission_log_path": portal_log["submission_log_path"],
        "submission_summary_path": portal_log["submission_summary_path"],
        "portal_errors": portal_log["errors"],
        "isolation_verified": isolation_summary is not None,
        "isolation_summary": isolation_summary,
    }


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the coordinated multi-track astronomical discovery pipeline."
    )
    parser.add_argument(
        "--tracks",
        type=str,
        default="all",
        help="Tracks to execute: 'all' or comma-separated subset of wd_debris,einstein_rings,hypervelocity",
    )
    parser.add_argument(
        "--max-candidates",
        type=int,
        default=None,
        help="Optional per-track cap on evaluated candidates",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run offline/dry-run without live network queries or live HTTP portal probes",
    )
    parser.add_argument(
        "--report-only",
        action="store_true",
        help="Do not execute tracks; regenerate dossiers and probe portals from existing track_*/ outputs",
    )
    parser.add_argument(
        "--verify-isolation",
        action="store_true",
        help="Verify baseline checksums for all protected swarm_*, results_*, and root .py files",
    )
    parser.add_argument(
        "--submit-live",
        action="store_true",
        help="Safely gated live submission flag (never submits to portals requiring login, CSRF, or CAPTCHA)",
    )
    parser.add_argument(
        "--no-probe",
        action="store_true",
        help="Skip outbound HTTP portal probing (reuses prior verified live probes if present)",
    )
    parser.add_argument(
        "--reuse-probes",
        action="store_true",
        help="Do not issue live HTTP probes; reuse verified live probe_results from existing submission_log.json",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    try:
        selected_tracks = parse_tracks_arg(args.tracks)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    try:
        summary = run_pipeline(
            tracks=selected_tracks,
            max_candidates=args.max_candidates,
            dry_run=args.dry_run,
            report_only=args.report_only,
            verify_isolation_flag=args.verify_isolation,
            submit_live=args.submit_live,
            no_probe=args.no_probe,
            reuse_probes=True if args.reuse_probes else None,
        )
    except IsolationError as exc:
        print(f"ISOLATION ERROR: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"PIPELINE ERROR: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
