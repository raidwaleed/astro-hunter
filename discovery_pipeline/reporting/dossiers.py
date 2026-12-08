"""Offline candidate dossier generator (Markdown + JSON payloads + master index)."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any, Mapping

import pandas as pd

from discovery_pipeline.common.config import DOSSIERS_DIR, TRACK_OUTPUT_DIRS, WORKSPACE_ROOT
from discovery_pipeline.common.schemas import COMMON_CANDIDATE_COLUMNS, utc_now_iso

from .portals import build_portal_payload, get_portal_definition

TRACK_ORDER: tuple[str, ...] = ("wd_debris", "einstein_rings", "hypervelocity")

TRACK_LABELS: dict[str, str] = {
    "wd_debris": "Track 1 — White Dwarf Planetary Debris / IR-Excess WDs",
    "einstein_rings": "Track 2 — Einstein Rings / Strong Gravitational Lenses",
    "hypervelocity": "Track 3 — Hypervelocity 'Runaway' Stars",
}


def _clean_val(val: Any) -> Any:
    if val is None:
        return ""
    if isinstance(val, float):
        return "" if math.isnan(val) or not math.isfinite(val) else val
    if isinstance(val, str):
        stripped = val.strip()
        return "" if stripped.lower() in {"nan", "none", "null"} else stripped
    if hasattr(val, "item"):
        try:
            scalar = val.item()
            if isinstance(scalar, float) and (math.isnan(scalar) or not math.isfinite(scalar)):
                return ""
            return scalar
        except Exception:
            pass
    return val


def load_query_funnel(track_dir: Path | str) -> dict[str, Any]:
    """Load query_funnel.json from a track directory offline (empty dict if absent)."""
    path = Path(track_dir) / "query_funnel.json"
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_vetting_audit(track_dir: Path | str) -> dict[str, Any]:
    """Load vetting_audit.json from a track directory offline (empty dict if absent)."""
    path = Path(track_dir) / "vetting_audit.json"
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_vetted_candidates(track_dir: Path | str) -> list[dict[str, Any]]:
    """Load VETTED_SUBMISSION_READY rows from track_*/vetted_candidates.csv offline."""
    csv_path = Path(track_dir) / "vetted_candidates.csv"
    if not csv_path.is_file():
        return []
    df = pd.read_csv(
        csv_path,
        dtype={"candidate_id": str, "primary_catalog_id": str},
        keep_default_na=True,
    )
    if df.empty:
        return []
    rows: list[dict[str, Any]] = []
    for _, series in df.iterrows():
        row = {str(k): _clean_val(v) for k, v in series.to_dict().items()}
        status = str(row.get("vetting_status", "")).strip()
        if status and status != "VETTED_SUBMISSION_READY":
            continue
        rows.append(row)
    return rows


def _resolve_artifact_paths(
    raw_path: Any,
    *,
    dossier_dir: Path,
    workspace_root: Path,
) -> dict[str, Any]:
    cleaned = str(_clean_val(raw_path) or "").strip()
    if not cleaned:
        return {
            "present": False,
            "raw_path": "",
            "workspace_relative_path": "",
            "dossier_relative_path": "",
            "absolute_path": "",
            "exists_on_disk": False,
        }
    p = Path(cleaned)
    abs_path = p if p.is_absolute() else (workspace_root / p).resolve()
    try:
        ws_rel = abs_path.relative_to(workspace_root.resolve()).as_posix()
    except ValueError:
        ws_rel = os.path.relpath(abs_path, workspace_root.resolve())
    dossier_rel = os.path.relpath(abs_path, dossier_dir.resolve())
    return {
        "present": True,
        "raw_path": cleaned,
        "workspace_relative_path": ws_rel,
        "dossier_relative_path": Path(dossier_rel).as_posix(),
        "absolute_path": str(abs_path),
        "exists_on_disk": abs_path.is_file(),
    }


def _format_coord_value(val: Any) -> str:
    if val == "" or val is None:
        return "N/A"
    if isinstance(val, float):
        return f"{val:.8f}"
    return str(val)


def _render_candidate_dossier_md(
    payload: Mapping[str, Any],
    *,
    cutout_info: Mapping[str, Any],
    lightcurve_info: Mapping[str, Any],
    funnel_data: Mapping[str, Any] | None = None,
) -> str:
    cand_id = payload["candidate_id"]
    track = payload["track"]
    coords = payload["coordinates"]
    cat_ids = payload["catalog_ids"]
    simbad = payload["simbad"]
    rubric = payload["artifact_rubric"]
    measurements = payload["measurements"]
    secondary_portals = payload.get("secondary_portals", [])

    lines: list[str] = [
        f"# Candidate Dossier: `{cand_id}`",
        "",
        f"- **Track:** `{track}` ({TRACK_LABELS.get(track, track)})",
        f"- **Vetting Status:** `{payload['vetting_status']}`",
        f"- **Novelty Status:** `{payload['novelty_status']}`",
        f"- **Generated (UTC):** `{payload['generated_at_utc']}`",
        "",
        "## 1. Exact ICRS Coordinates",
        "",
        "| Reference Frame / Epoch | RA (deg) | Dec (deg) | RA (HMS) | Dec (DMS) |",
        "| :--- | ---: | ---: | :--- | :--- |",
        (
            f"| Primary (`{coords['primary_epoch']}`) | {_format_coord_value(coords['ra_deg'])} | "
            f"{_format_coord_value(coords['dec_deg'])} | `{coords['ra_hms']}` | `{coords['dec_dms']}` |"
        ),
        (
            f"| ICRS J2000.0 | {_format_coord_value(coords['ra_j2000_deg'])} | "
            f"{_format_coord_value(coords['dec_j2000_deg'])} | `{coords['ra_j2000_hms']}` | "
            f"`{coords['dec_j2000_dms']}` |"
        ),
    ]
    if coords.get("ra_j2016_deg") != "" and coords.get("dec_j2016_deg") != "":
        lines.append(
            f"| Gaia DR3 J2016.0 | {_format_coord_value(coords['ra_j2016_deg'])} | "
            f"{_format_coord_value(coords['dec_j2016_deg'])} | `—` | `—` |"
        )

    lines.extend(
        [
            "",
            "## 2. Catalog Identifiers & Cross-Match Status",
            "",
            "| Field | Value |",
            "| :--- | :--- |",
            f"| Primary Catalog ID | `{cat_ids['primary_catalog_id']}` |",
            f"| Secondary Catalog IDs | `{cat_ids['secondary_catalog_ids'] or 'N/A'}` |",
            f"| SIMBAD Status | `{simbad['simbad_status']}` |",
            f"| SIMBAD Main ID | `{simbad['simbad_main_id'] or 'N/A'}` |",
            f"| SIMBAD Object Type | `{simbad['simbad_otype'] or 'N/A'}` |",
            f"| SIMBAD Separation (arcsec) | `{simbad['simbad_sep_arcsec'] if simbad['simbad_sep_arcsec'] != '' else 'N/A'}` |",
            "",
            "## 3. Quantitative Measurements & Uncertainties",
            "",
        ]
    )

    if measurements:
        lines.extend(["| Metric | Value |", "| :--- | :--- |"])
        for k, v in measurements.items():
            if isinstance(v, float):
                val_str = f"{v:.6g}"
            else:
                val_str = str(v)
            lines.append(f"| `{k}` | `{val_str}` |")
    else:
        lines.append("_No additional track-specific measurement columns populated._")

    lines.extend(
        [
            "",
            "## 4. Vetting & Artifact Rubric Summary",
            "",
            f"- **Artifact Rubric Pass:** `{rubric['pass']}`",
            f"- **Artifact Rubric Notes:** {rubric['notes'] or 'Passed all configured checks.'}",
        ]
    )
    if funnel_data:
        thresholds = funnel_data.get("cut_thresholds", {})
        if thresholds:
            thresh_str = ", ".join(f"`{k}={v}`" for k, v in sorted(thresholds.items()))
            lines.append(f"- **Track Selection Thresholds:** {thresh_str}")
        steps = funnel_data.get("funnel_steps", [])
        if steps:
            lines.append(
                f"- **Track Funnel Summary:** {len(steps)} selection steps; "
                f"final_vetted_count=`{funnel_data.get('final_vetted_count', 0)}`, "
                f"known_recovered_count=`{funnel_data.get('known_recovered_count', 0)}`"
            )

    lines.extend(["", "## 5. Visual Verification Artifacts", ""])
    if cutout_info["present"]:
        lines.extend(
            [
                f"- **Cutout PNG (workspace-relative):** `{cutout_info['workspace_relative_path']}`",
                f"- **Cutout PNG (dossier-relative):** `{cutout_info['dossier_relative_path']}`",
                f"- **Cutout PNG (absolute):** `{cutout_info['absolute_path']}` (exists={cutout_info['exists_on_disk']})",
            ]
        )
    else:
        lines.append("- **Cutout PNG:** `N/A`")

    if lightcurve_info["present"]:
        lines.extend(
            [
                f"- **Light-Curve PNG (workspace-relative):** `{lightcurve_info['workspace_relative_path']}`",
                f"- **Light-Curve PNG (dossier-relative):** `{lightcurve_info['dossier_relative_path']}`",
                f"- **Light-Curve PNG (absolute):** `{lightcurve_info['absolute_path']}` (exists={lightcurve_info['exists_on_disk']})",
            ]
        )
    else:
        lines.append("- **Light-Curve PNG:** `N/A`")

    sec_links: list[str] = []
    for sec_key in secondary_portals:
        sec_def = get_portal_definition(sec_key)
        sec_links.append(f"`{sec_key}` ({sec_def['official_name']}: {sec_def['url']})")

    lines.extend(
        [
            "",
            "## 6. Target Portal & Pre-Filled Submission Payload",
            "",
            f"- **Primary Target Portal:** `{payload['target_portal']}` — **{payload['portal_official_name']}**",
            f"- **Portal URL:** {payload['portal_url']}",
            f"- **Secondary Portals:** {', '.join(sec_links) if sec_links else 'None'}",
            "",
            "### Pre-Filled Form Fields (`portal_form_fields`)",
            "",
            "```json",
            json.dumps(payload["portal_form_fields"], indent=2),
            "```",
            "",
            "### Step-by-Step Submission Instructions",
            "",
        ]
    )
    for idx, step in enumerate(payload.get("submission_instructions", []), start=1):
        lines.append(f"{idx}. {step}")

    if payload.get("secondary_portal_fields"):
        lines.extend(
            [
                "",
                "### Secondary Portal Fields",
                "",
                "```json",
                json.dumps(payload["secondary_portal_fields"], indent=2),
                "```",
            ]
        )

    lines.append("")
    return "\n".join(lines)


def generate_candidate_dossier(
    candidate_row: Mapping[str, Any],
    *,
    dossiers_root: Path | str = DOSSIERS_DIR,
    workspace_root: Path | str = WORKSPACE_ROOT,
    funnel_data: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate dossier.md and payload.json for a single vetted candidate."""
    ws_root = Path(workspace_root).resolve()
    d_root = Path(dossiers_root).resolve()

    payload = build_portal_payload(candidate_row)
    track = payload["track"]
    cand_id = payload["candidate_id"]
    cand_dir = d_root / track / cand_id
    cand_dir.mkdir(parents=True, exist_ok=True)

    cutout_info = _resolve_artifact_paths(
        candidate_row.get("cutout_png_path", ""),
        dossier_dir=cand_dir,
        workspace_root=ws_root,
    )
    lightcurve_info = _resolve_artifact_paths(
        candidate_row.get("lightcurve_png_path", ""),
        dossier_dir=cand_dir,
        workspace_root=ws_root,
    )

    enriched_payload = dict(payload)
    enriched_payload["artifacts"] = {
        "cutout_png": cutout_info,
        "lightcurve_png": lightcurve_info,
    }

    payload_path = cand_dir / "payload.json"
    dossier_path = cand_dir / "dossier.md"
    payload_path.write_text(json.dumps(enriched_payload, indent=2) + "\n", encoding="utf-8")
    dossier_path.write_text(
        _render_candidate_dossier_md(
            enriched_payload,
            cutout_info=cutout_info,
            lightcurve_info=lightcurve_info,
            funnel_data=funnel_data,
        ),
        encoding="utf-8",
    )

    try:
        rel_dossier = dossier_path.relative_to(ws_root).as_posix()
        rel_payload = payload_path.relative_to(ws_root).as_posix()
    except ValueError:
        rel_dossier = str(dossier_path)
        rel_payload = str(payload_path)

    return {
        "candidate_id": cand_id,
        "track": track,
        "target_portal": enriched_payload["target_portal"],
        "secondary_portals": enriched_payload["secondary_portals"],
        "dossier_path": str(dossier_path),
        "payload_path": str(payload_path),
        "workspace_relative_dossier_path": rel_dossier,
        "workspace_relative_payload_path": rel_payload,
        "dossier_relative_to_root": f"{track}/{cand_id}/dossier.md",
        "payload_relative_to_root": f"{track}/{cand_id}/payload.json",
        "ra_j2000_hms": enriched_payload["coordinates"]["ra_j2000_hms"],
        "dec_j2000_dms": enriched_payload["coordinates"]["dec_j2000_dms"],
    }


def _render_readme_index(
    *,
    generated_at_utc: str,
    track_summaries: list[dict[str, Any]],
    dossier_entries: list[dict[str, Any]],
) -> str:
    lines: list[str] = [
        "# Astronomical Discovery Candidate Dossiers — Master Index",
        "",
        f"- **Generated (UTC):** `{generated_at_utc}`",
        f"- **Total Submission-Ready Dossiers:** `{len(dossier_entries)}`",
        "",
        "## Track Funnel & Yield Summary",
        "",
        "| Track | Funnel Status | Vetted Submission-Ready | Known Controls Recovered | Errors |",
        "| :--- | :--- | ---: | ---: | ---: |",
    ]
    for ts in track_summaries:
        lines.append(
            f"| `{ts['track']}` ({TRACK_LABELS.get(ts['track'], ts['track'])}) | "
            f"`{ts['status']}` | {ts['vetted_count']} | {ts['known_recovered_count']} | {ts['error_count']} |"
        )

    lines.extend(["", "## Submission-Ready Candidate Dossiers", ""])
    if dossier_entries:
        lines.extend(
            [
                "| Track | Candidate ID | J2000.0 (RA / Dec) | Primary Portal | Secondary Portals | Dossier | Payload |",
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for entry in dossier_entries:
            sec_str = ", ".join(f"`{s}`" for s in entry["secondary_portals"]) if entry["secondary_portals"] else "—"
            lines.append(
                f"| `{entry['track']}` | `{entry['candidate_id']}` | "
                f"`{entry['ra_j2000_hms']} {entry['dec_j2000_dms']}` | `{entry['target_portal']}` | "
                f"{sec_str} | [dossier.md]({entry['dossier_relative_to_root']}) | "
                f"[payload.json]({entry['payload_relative_to_root']}) |"
            )
    else:
        lines.append(
            "_No `VETTED_SUBMISSION_READY` candidates were present in `track_*/vetted_candidates.csv` "
            "at generation time._"
        )

    lines.append("")
    return "\n".join(lines)


def generate_all_dossiers(
    track_dirs: Mapping[str, Path | str] | None = None,
    *,
    dossiers_root: Path | str = DOSSIERS_DIR,
    workspace_root: Path | str = WORKSPACE_ROOT,
) -> dict[str, Any]:
    """Generate dossiers for all tracks offline from track_*/vetted_candidates.csv and query_funnel.json."""
    ws_root = Path(workspace_root).resolve()
    d_root = Path(dossiers_root).resolve()
    d_root.mkdir(parents=True, exist_ok=True)

    dirs_map = {k: Path(v) for k, v in (track_dirs or TRACK_OUTPUT_DIRS).items()}
    ordered_tracks = [t for t in TRACK_ORDER if t in dirs_map] + [
        t for t in sorted(dirs_map) if t not in TRACK_ORDER
    ]

    track_summaries: list[dict[str, Any]] = []
    dossier_entries: list[dict[str, Any]] = []
    all_candidate_rows: list[dict[str, Any]] = []
    dossiers_by_candidate: dict[str, str] = {}

    for track in ordered_tracks:
        tdir = dirs_map[track]
        funnel = load_query_funnel(tdir)
        audit = load_vetting_audit(tdir)
        rows = load_vetted_candidates(tdir)

        if not tdir.is_dir():
            status = "TRACK_DIR_NOT_FOUND"
        elif not funnel and not (tdir / "vetted_candidates.csv").is_file():
            status = "NO_OUTPUTS_YET"
        elif rows:
            status = "READY_WITH_CANDIDATES"
        else:
            status = "EMPTY_ZERO_VETTED"

        known_count = int(
            funnel.get("known_recovered_count", audit.get("known_recovered_count", 0)) or 0
        )
        errors_list = funnel.get("errors", []) if isinstance(funnel.get("errors"), list) else []

        track_summaries.append(
            {
                "track": track,
                "track_dir": str(tdir),
                "status": status,
                "vetted_count": len(rows),
                "known_recovered_count": known_count,
                "error_count": len(errors_list),
            }
        )

        for row in rows:
            # Ensure track column defaults properly if omitted in synthetic tests
            row.setdefault("track", track)
            all_candidate_rows.append(row)
            entry = generate_candidate_dossier(
                row,
                dossiers_root=d_root,
                workspace_root=ws_root,
                funnel_data=funnel,
            )
            dossier_entries.append(entry)
            dossiers_by_candidate[entry["candidate_id"]] = entry["workspace_relative_dossier_path"]

    generated_at = utc_now_iso()
    index_path = d_root / "README_INDEX.md"
    index_path.write_text(
        _render_readme_index(
            generated_at_utc=generated_at,
            track_summaries=track_summaries,
            dossier_entries=dossier_entries,
        ),
        encoding="utf-8",
    )

    return {
        "generated_at_utc": generated_at,
        "dossiers_root": str(d_root),
        "index_path": str(index_path),
        "dossiers_written": len(dossier_entries),
        "track_summaries": track_summaries,
        "dossier_entries": dossier_entries,
        "candidates": all_candidate_rows,
        "dossiers_by_candidate": dossiers_by_candidate,
    }
