"""Standard data contracts, dataclasses, CSV/JSON writers, and schema validators."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sys
from typing import Any, Iterable

import pandas as pd

from .config import (
    ALLOWED_TARGET_PORTALS,
    format_icrs_sexagesimal,
    propagate_coordinates,
)

VALID_TRACKS: frozenset[str] = frozenset({"wd_debris", "einstein_rings", "hypervelocity"})

COMMON_CANDIDATE_COLUMNS: tuple[str, ...] = (
    "candidate_id",
    "track",
    "coord_epoch",
    "ra_deg",
    "dec_deg",
    "ra_hms",
    "dec_dms",
    "ra_j2000_deg",
    "dec_j2000_deg",
    "ra_j2000_hms",
    "dec_j2000_dms",
    "ra_j2016_deg",
    "dec_j2016_deg",
    "primary_catalog_id",
    "secondary_catalog_ids",
    "simbad_status",
    "simbad_main_id",
    "simbad_otype",
    "simbad_sep_arcsec",
    "novelty_status",
    "target_portal",
    "secondary_portals",
    "cutout_png_path",
    "lightcurve_png_path",
    "artifact_rubric_pass",
    "artifact_rubric_notes",
    "vetting_status",
)

TRACK_RESULT_REQUIRED_KEYS: tuple[str, ...] = (
    "track",
    "output_dir",
    "funnel_path",
    "raw_csv_path",
    "vetted_csv_path",
    "audit_json_path",
    "vetted_count",
    "known_recovered_count",
    "errors",
)


class SchemaValidationError(ValueError):
    """Raised when a pipeline output artifact fails schema validation."""


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _is_finite(val: Any) -> bool:
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return False
    try:
        return math.isfinite(float(val))
    except (TypeError, ValueError):
        return False


def _is_empty_cell(val: Any) -> bool:
    if val is None:
        return True
    if isinstance(val, float) and math.isnan(val):
        return True
    return str(val).strip() == ""


@dataclass
class QueryRecord:
    """Provenance record for a single external query."""

    name: str
    endpoint: str
    adql_or_params: str
    rows_returned: int
    elapsed_s: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class FunnelStep:
    """Quantitative selection/rejection step in a track query funnel."""

    step: str
    criterion: str
    count_in: int
    count_out: int
    rejected: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class QueryFunnel:
    """Standard per-track query_funnel.json structure."""

    track: str
    run_timestamp_utc: str = field(default_factory=utc_now_iso)
    python_executable: str = field(default_factory=lambda: sys.executable)
    queries: list[QueryRecord | dict[str, Any]] = field(default_factory=list)
    funnel_steps: list[FunnelStep | dict[str, Any]] = field(default_factory=list)
    cut_thresholds: dict[str, Any] = field(default_factory=dict)
    final_vetted_count: int = 0
    known_recovered_count: int = 0
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "track": self.track,
            "run_timestamp_utc": self.run_timestamp_utc,
            "python_executable": self.python_executable,
            "queries": [q.to_dict() if isinstance(q, QueryRecord) else dict(q) for q in self.queries],
            "funnel_steps": [
                s.to_dict() if isinstance(s, FunnelStep) else dict(s) for s in self.funnel_steps
            ],
            "cut_thresholds": dict(self.cut_thresholds),
            "final_vetted_count": int(self.final_vetted_count),
            "known_recovered_count": int(self.known_recovered_count),
            "errors": [str(e) for e in self.errors],
        }


@dataclass
class CandidateRecord:
    """Canonical candidate row spanning common columns + track-specific fields."""

    candidate_id: str
    track: str
    coord_epoch: str
    ra_deg: float
    dec_deg: float
    ra_hms: str
    dec_dms: str
    ra_j2000_deg: float
    dec_j2000_deg: float
    ra_j2000_hms: str
    dec_j2000_dms: str
    ra_j2016_deg: float | str | None
    dec_j2016_deg: float | str | None
    primary_catalog_id: str
    secondary_catalog_ids: str = ""
    simbad_status: str = "NOT_IN_SIMBAD"
    simbad_main_id: str = ""
    simbad_otype: str = ""
    simbad_sep_arcsec: float | str = ""
    novelty_status: str = "NOVEL_CANDIDATE"
    target_portal: str = "GAIA_SIMBAD_FOLLOWUP_DOSSIER"
    secondary_portals: str = ""
    cutout_png_path: str = ""
    lightcurve_png_path: str = ""
    artifact_rubric_pass: bool = False
    artifact_rubric_notes: str = ""
    vetting_status: str = "PENDING"
    extra_fields: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_coordinates(
        cls,
        *,
        candidate_id: str,
        track: str,
        coord_epoch: str,
        ra_deg: float,
        dec_deg: float,
        primary_catalog_id: str,
        pmra_mas_yr: float | None = None,
        pmdec_mas_yr: float | None = None,
        parallax_mas: float | None = None,
        radial_velocity_km_s: float | None = None,
        **kwargs: Any,
    ) -> "CandidateRecord":
        """Build a CandidateRecord computing sexagesimal and J2000/J2016 coordinates automatically."""
        ra_val = float(ra_deg)
        dec_val = float(dec_deg)
        ra_hms, dec_dms = format_icrs_sexagesimal(ra_val, dec_val)

        if "2016" in coord_epoch:
            ra_j2016: float | str = round(ra_val, 8)
            dec_j2016: float | str = round(dec_val, 8)
            ra_j2000, dec_j2000 = propagate_coordinates(
                ra_val,
                dec_val,
                pmra_mas_yr=pmra_mas_yr,
                pmdec_mas_yr=pmdec_mas_yr,
                parallax_mas=parallax_mas,
                radial_velocity_km_s=radial_velocity_km_s,
                from_epoch=2016.0,
                to_epoch=2000.0,
            )
        else:
            ra_j2016 = kwargs.pop("ra_j2016_deg", "")
            dec_j2016 = kwargs.pop("dec_j2016_deg", "")
            ra_j2000 = ra_val
            dec_j2000 = dec_val

        ra_j2000_hms, dec_j2000_dms = format_icrs_sexagesimal(ra_j2000, dec_j2000)
        extra_fields = kwargs.pop("extra_fields", {})
        return cls(
            candidate_id=candidate_id,
            track=track,
            coord_epoch=coord_epoch,
            ra_deg=round(ra_val, 8),
            dec_deg=round(dec_val, 8),
            ra_hms=ra_hms,
            dec_dms=dec_dms,
            ra_j2000_deg=round(ra_j2000, 8),
            dec_j2000_deg=round(dec_j2000, 8),
            ra_j2000_hms=ra_j2000_hms,
            dec_j2000_dms=dec_j2000_dms,
            ra_j2016_deg=ra_j2016,
            dec_j2016_deg=dec_j2016,
            primary_catalog_id=primary_catalog_id,
            extra_fields=dict(extra_fields),
            **kwargs,
        )

    def to_row(self) -> dict[str, Any]:
        row = {col: getattr(self, col) for col in COMMON_CANDIDATE_COLUMNS}
        row.update(self.extra_fields)
        return row


@dataclass
class VettingAuditRecord:
    """Single evaluated candidate entry inside vetting_audit.json."""

    candidate_id: str
    track: str
    vetting_status: str
    novelty_status: str
    simbad_status: str
    target_portal: str
    checks: dict[str, Any] = field(default_factory=dict)
    rejection_reasons: list[str] = field(default_factory=list)
    measurements: dict[str, Any] = field(default_factory=dict)
    coordinates: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class VettingAudit:
    """Full track vetting_audit.json container."""

    track: str
    run_timestamp_utc: str = field(default_factory=utc_now_iso)
    records: list[VettingAuditRecord | dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        serialized = [r.to_dict() if isinstance(r, VettingAuditRecord) else dict(r) for r in self.records]
        vetted_count = sum(1 for r in serialized if r.get("vetting_status") == "VETTED_SUBMISSION_READY")
        known_count = sum(
            1
            for r in serialized
            if str(r.get("vetting_status", "")).startswith("KNOWN_")
            or str(r.get("novelty_status", "")).startswith("KNOWN_DEBRIS")
            or str(r.get("novelty_status", "")).startswith("KNOWN_LENS")
            or str(r.get("novelty_status", "")).startswith("KNOWN_HVS")
        )
        rejected_count = sum(1 for r in serialized if str(r.get("vetting_status", "")).startswith("REJECTED_"))
        return {
            "track": self.track,
            "run_timestamp_utc": self.run_timestamp_utc,
            "total_evaluated": len(serialized),
            "vetted_count": vetted_count,
            "rejected_count": rejected_count,
            "known_recovered_count": known_count,
            "records": serialized,
        }


@dataclass
class TrackResult:
    """Uniform return contract for run_track() across M2–M4 -> M5."""

    track: str
    output_dir: str
    funnel_path: str
    raw_csv_path: str
    vetted_csv_path: str
    audit_json_path: str
    vetted_count: int = 0
    known_recovered_count: int = 0
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_query_funnel(data: dict[str, Any]) -> None:
    """Validate query_funnel.json dictionary schema."""
    required = {
        "track",
        "run_timestamp_utc",
        "python_executable",
        "queries",
        "funnel_steps",
        "cut_thresholds",
        "final_vetted_count",
        "known_recovered_count",
        "errors",
    }
    missing = sorted(required - set(data.keys()))
    if missing:
        raise SchemaValidationError(f"query_funnel missing keys: {missing}")
    if data["track"] not in VALID_TRACKS:
        raise SchemaValidationError(f"Invalid track in query_funnel: {data['track']!r}")
    if not isinstance(data["queries"], list):
        raise SchemaValidationError("query_funnel.queries must be a list")
    for idx, q in enumerate(data["queries"]):
        if not isinstance(q, dict) or not {"name", "endpoint", "adql_or_params", "rows_returned", "elapsed_s"}.issubset(
            q.keys()
        ):
            raise SchemaValidationError(f"query_funnel.queries[{idx}] missing required fields")
    if not isinstance(data["funnel_steps"], list):
        raise SchemaValidationError("query_funnel.funnel_steps must be a list")
    for idx, s in enumerate(data["funnel_steps"]):
        if not isinstance(s, dict) or not {"step", "criterion", "count_in", "count_out", "rejected"}.issubset(
            s.keys()
        ):
            raise SchemaValidationError(f"query_funnel.funnel_steps[{idx}] missing required fields")
    if not isinstance(data["cut_thresholds"], dict):
        raise SchemaValidationError("query_funnel.cut_thresholds must be a dict")
    if not isinstance(data["errors"], list):
        raise SchemaValidationError("query_funnel.errors must be a list")


def validate_candidate_row(row: dict[str, Any], require_vetted: bool = False) -> None:
    """Validate a single candidate dictionary against common schema constraints."""
    missing = [col for col in COMMON_CANDIDATE_COLUMNS if col not in row]
    if missing:
        raise SchemaValidationError(f"Candidate row missing common columns: {missing}")

    track = str(row["track"]).strip()
    if track not in VALID_TRACKS:
        raise SchemaValidationError(f"Invalid candidate track: {track!r}")

    if _is_empty_cell(row["candidate_id"]):
        raise SchemaValidationError("candidate_id must not be empty")
    if _is_empty_cell(row["coord_epoch"]):
        raise SchemaValidationError("coord_epoch must not be empty")

    for coord_col in ("ra_deg", "dec_deg", "ra_j2000_deg", "dec_j2000_deg"):
        if not _is_finite(row[coord_col]):
            raise SchemaValidationError(f"Candidate {row['candidate_id']} has non-finite {coord_col}")

    ra_deg = float(row["ra_deg"])
    dec_deg = float(row["dec_deg"])
    if not (0.0 <= ra_deg <= 360.0) or not (-90.0 <= dec_deg <= 90.0):
        raise SchemaValidationError(
            f"Candidate {row['candidate_id']} coordinates out of range: ({ra_deg}, {dec_deg})"
        )

    for s_col in ("ra_hms", "dec_dms", "ra_j2000_hms", "dec_j2000_dms"):
        if _is_empty_cell(row[s_col]):
            raise SchemaValidationError(f"Candidate {row['candidate_id']} missing sexagesimal {s_col}")

    if track in {"wd_debris", "hypervelocity"}:
        if not _is_finite(row["ra_j2016_deg"]) or not _is_finite(row["dec_j2016_deg"]):
            raise SchemaValidationError(
                f"Gaia-anchored candidate {row['candidate_id']} missing J2016.0 coordinates"
            )

    portal = str(row["target_portal"]).strip()
    if portal not in ALLOWED_TARGET_PORTALS:
        raise SchemaValidationError(
            f"Candidate {row['candidate_id']} has invalid target_portal {portal!r}; "
            f"must be in {sorted(ALLOWED_TARGET_PORTALS)}"
        )

    sec_raw = "" if _is_empty_cell(row["secondary_portals"]) else str(row["secondary_portals"]).strip()
    if sec_raw:
        for item in [p.strip() for p in sec_raw.split(";") if p.strip()]:
            if item not in ALLOWED_TARGET_PORTALS:
                raise SchemaValidationError(
                    f"Candidate {row['candidate_id']} has invalid secondary_portal {item!r}"
                )

    if require_vetted and str(row["vetting_status"]).strip() != "VETTED_SUBMISSION_READY":
        raise SchemaValidationError(
            f"Candidate {row['candidate_id']} in vetted CSV has vetting_status={row['vetting_status']!r}"
        )


def validate_vetted_csv(
    csv_path: Path | str,
    *,
    required_extra_columns: Iterable[str] = (),
    require_vetted_status: bool = True,
) -> pd.DataFrame:
    """Validate a vetted_candidates.csv (including empty header-only CSVs)."""
    path = Path(csv_path)
    if not path.is_file():
        raise SchemaValidationError(f"Candidate CSV not found: {path}")
    df = pd.read_csv(path, dtype={"candidate_id": str, "primary_catalog_id": str}, keep_default_na=True)
    cols = set(df.columns)
    missing_common = [c for c in COMMON_CANDIDATE_COLUMNS if c not in cols]
    if missing_common:
        raise SchemaValidationError(f"{path} missing common columns: {missing_common}")
    missing_extra = [c for c in required_extra_columns if c not in cols]
    if missing_extra:
        raise SchemaValidationError(f"{path} missing required track columns: {missing_extra}")

    for _, series in df.iterrows():
        validate_candidate_row(series.to_dict(), require_vetted=require_vetted_status)
    return df


def validate_vetting_audit(data: dict[str, Any]) -> None:
    """Validate vetting_audit.json dictionary schema."""
    required = {"track", "run_timestamp_utc", "total_evaluated", "vetted_count", "rejected_count", "known_recovered_count", "records"}
    missing = sorted(required - set(data.keys()))
    if missing:
        raise SchemaValidationError(f"vetting_audit missing keys: {missing}")
    if data["track"] not in VALID_TRACKS:
        raise SchemaValidationError(f"Invalid track in vetting_audit: {data['track']!r}")
    if not isinstance(data["records"], list):
        raise SchemaValidationError("vetting_audit.records must be a list")


def validate_track_result(result: dict[str, Any]) -> None:
    """Validate the return dictionary contract from track run_track()."""
    missing = [k for k in TRACK_RESULT_REQUIRED_KEYS if k not in result]
    if missing:
        raise SchemaValidationError(f"TrackResult missing required keys: {missing}")
    if result["track"] not in VALID_TRACKS:
        raise SchemaValidationError(f"Invalid TrackResult track: {result['track']!r}")
    if not isinstance(result["errors"], list):
        raise SchemaValidationError("TrackResult.errors must be a list")


def write_query_funnel(funnel: QueryFunnel | dict[str, Any], path: Path | str) -> Path:
    """Validate and write query_funnel.json."""
    payload = funnel.to_dict() if isinstance(funnel, QueryFunnel) else dict(funnel)
    validate_query_funnel(payload)
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return out


def write_candidates_csv(
    candidates: Iterable[CandidateRecord | dict[str, Any]],
    path: Path | str,
    *,
    extra_columns: Iterable[str] = (),
    require_vetted: bool = False,
) -> Path:
    """Write candidates to CSV, preserving full header even when candidates is empty."""
    rows = [c.to_row() if isinstance(c, CandidateRecord) else dict(c) for c in candidates]

    ordered_cols: list[str] = list(COMMON_CANDIDATE_COLUMNS)
    for col in extra_columns:
        if col not in ordered_cols:
            ordered_cols.append(col)
    for row in rows:
        for col in row.keys():
            if col not in ordered_cols:
                ordered_cols.append(col)

    for row in rows:
        for col in ordered_cols:
            row.setdefault(col, "")
        validate_candidate_row(row, require_vetted=require_vetted)

    df = pd.DataFrame(rows, columns=ordered_cols)
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    return out


def write_vetting_audit(audit: VettingAudit | dict[str, Any], path: Path | str) -> Path:
    """Validate and write vetting_audit.json."""
    payload = audit.to_dict() if isinstance(audit, VettingAudit) else dict(audit)
    validate_vetting_audit(payload)
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return out
