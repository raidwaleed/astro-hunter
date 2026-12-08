"""Official submission portal registry, pre-filled payload builder, and safe non-destructive probes."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
from pathlib import Path
import re
import time
from typing import Any, Callable, Iterable, Mapping

import requests

from discovery_pipeline.common.config import (
    ALLOWED_TARGET_PORTALS,
    DEFAULT_PORTAL_PROBE_TIMEOUT_S,
    FOLLOWUP_DOSSIERS,
    PORTAL_DEFINITIONS,
    PRIMARY_PORTALS,
    SUBMISSIONS_DIR,
    USER_AGENT,
)
from discovery_pipeline.common.schemas import COMMON_CANDIDATE_COLUMNS, SchemaValidationError, utc_now_iso
from discovery_pipeline.common.tap_client import (
    RETRYABLE_STATUS_CODES,
    SandboxNetworkBlockedError,
    create_session,
    is_sandbox_policy_block,
)

PRIMARY_PORTAL_ORDER: tuple[str, ...] = (
    "BACKYARD_WORLDS_WD",
    "NASA_DISK_DETECTIVE",
    "EXOFOP_TESS_CTOI",
    "AAVSO_VSX",
    "SPACE_WARPS",
)
FOLLOWUP_PORTAL_ORDER: tuple[str, ...] = ("GAIA_SIMBAD_FOLLOWUP_DOSSIER",)

ZOONIVERSE_SIGNIN_URL = "https://www.zooniverse.org/users/sign_in"
PANOPTES_ACCEPT_HEADER = "application/vnd.api+json; version=1"

_CSRF_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("csrf_meta_token", re.compile(r'name=["\']csrf-token["\']', re.IGNORECASE)),
    ("authenticity_token", re.compile(r'authenticity_token', re.IGNORECASE)),
    ("csrfmiddlewaretoken", re.compile(r'csrfmiddlewaretoken', re.IGNORECASE)),
    ("request_verification_token", re.compile(r'__RequestVerificationToken', re.IGNORECASE)),
    ("google_form_fbzx", re.compile(r'name=["\']fbzx["\']', re.IGNORECASE)),
    ("xsrf_token", re.compile(r'xsrf[_-]?token', re.IGNORECASE)),
)

_LOGIN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("zooniverse_sign_in", re.compile(r'users/sign_in', re.IGNORECASE)),
    ("oauth_login", re.compile(r'oauth|/authorize\b', re.IGNORECASE)),
    ("login_form", re.compile(r'<input[^>]+type=["\']password["\']', re.IGNORECASE)),
    ("sign_in_prompt", re.compile(r'\b(sign\s*in|log\s*in|login\s+required)\b', re.IGNORECASE)),
    ("session_auth", re.compile(r'authenticity_token|session_id|login\.php', re.IGNORECASE)),
)

_CAPTCHA_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("g_recaptcha", re.compile(r'g-recaptcha|recaptcha/api\.js', re.IGNORECASE)),
    ("hcaptcha", re.compile(r'hcaptcha\.com|h-captcha', re.IGNORECASE)),
    ("turnstile", re.compile(r'challenges\.cloudflare\.com/turnstile|cf-turnstile', re.IGNORECASE)),
    ("generic_captcha", re.compile(r'\bcaptcha\b', re.IGNORECASE)),
)

_GOOGLE_FORM_LINK_RE = re.compile(
    r'https://docs\.google\.com/forms/d/e/[A-Za-z0-9_-]+/viewform[^\s"\'<>]*',
    re.IGNORECASE,
)


@dataclass
class PortalProbeResult:
    """Result of a single non-destructive HTTP GET probe against a portal endpoint."""

    url: str
    final_url: str = ""
    status_code: int | None = None
    reachable: bool = False
    redirected: bool = False
    redirect_chain: list[str] = field(default_factory=list)
    content_type: str = ""
    set_cookie_present: bool = False
    csrf_tokens_detected: list[str] = field(default_factory=list)
    login_wall_markers: list[str] = field(default_factory=list)
    captcha_markers: list[str] = field(default_factory=list)
    google_form_detected: bool = False
    discovered_form_urls: list[str] = field(default_factory=list)
    panoptes_metadata: dict[str, Any] | None = None
    sandbox_blocked: bool = False
    error: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_portal_key(portal_key: str) -> str:
    """Ensure portal_key belongs to ALLOWED_TARGET_PORTALS."""
    key = str(portal_key or "").strip()
    if key not in ALLOWED_TARGET_PORTALS:
        raise SchemaValidationError(
            f"Invalid target_portal {portal_key!r}; must be in {sorted(ALLOWED_TARGET_PORTALS)}"
        )
    return key


def get_portal_definition(portal_key: str) -> dict[str, Any]:
    """Return canonical portal metadata dict for a valid portal key."""
    key = validate_portal_key(portal_key)
    return dict(PORTAL_DEFINITIONS[key])


def _clean_scalar(val: Any) -> Any:
    if val is None:
        return ""
    if isinstance(val, float):
        return "" if math.isnan(val) or not math.isfinite(val) else val
    if isinstance(val, str):
        stripped = val.strip()
        return "" if stripped.lower() in {"nan", "none", "null"} else stripped
    try:
        # Handle numpy/pandas scalars cleanly
        if hasattr(val, "item"):
            scalar = val.item()
            if isinstance(scalar, float) and (math.isnan(scalar) or not math.isfinite(scalar)):
                return ""
            return scalar
    except Exception:
        pass
    return val


def _first_present(row: Mapping[str, Any], *keys: str, default: Any = "") -> Any:
    for k in keys:
        if k in row:
            cleaned = _clean_scalar(row[k])
            if cleaned != "":
                return cleaned
    return default


def _parse_secondary_portals(raw_val: Any) -> list[str]:
    cleaned = _clean_scalar(raw_val)
    if not cleaned:
        return []
    result: list[str] = []
    for item in str(cleaned).split(";"):
        key = item.strip()
        if not key:
            continue
        validate_portal_key(key)
        if key not in result:
            result.append(key)
    return result


def _portal_instructions(portal_key: str, form_fields: Mapping[str, Any]) -> list[str]:
    portal_def = get_portal_definition(portal_key)
    if portal_key == "BACKYARD_WORLDS_WD":
        return [
            f"Open the Backyard Worlds White Dwarf Candidates Google Form: {portal_def['form_url']}",
            "Optionally cross-post on Zooniverse Talk after signing in via OAuth: "
            f"{portal_def['talk_url']}",
            "Enter exact J2000.0 and Gaia DR3 J2016.0 ICRS coordinates, Gaia DR3 / AllWISE IDs, "
            "WISE W1/W2 magnitudes, and proper motion from the pre-filled fields.",
            "Attach or reference the local 4-panel verification cutout PNG and summarize the SIMBAD negative/novelty status.",
        ]
    if portal_key == "NASA_DISK_DETECTIVE":
        return [
            f"Sign in to Zooniverse via OAuth ({ZOONIVERSE_SIGNIN_URL}) and navigate to {portal_def['url']}.",
            f"Locate or discuss the target in Talk ({portal_def['talk_url']}) with tags #disk-candidate #white-dwarf.",
            "Provide J2000.0 coordinates, WISE designation, W1-W2 excess metrics, and multi-band cutout verification.",
        ]
    if portal_key == "EXOFOP_TESS_CTOI":
        target_url = form_fields.get("target_url") or portal_def["url"]
        return [
            f"Authenticate to ExoFOP-TESS ({portal_def['url']}) with your ExoFOP account session.",
            f"Open the TIC target page ({target_url}) and select 'Add Community TOI (cTOI)'.",
            "Paste the pre-filled period (days), transit epoch (BTJD), duration (hours), depth (ppm), "
            "and vetting metrics (BLS SDE, SAP/PDC ratio, CROWDSAP, centroid offset).",
            "Upload or attach the 3-panel TESS diagnostic light-curve PNG and cutout verification PNG.",
        ]
    if portal_key == "AAVSO_VSX":
        return [
            f"Sign in to AAVSO VSX ({portal_def['url']}) with an authenticated observer account.",
            "Open 'Submit a new variable star' (CSRF-protected web form) and fill in the J2000.0 coordinates, "
            "cross-identifications (Gaia DR3 / TIC), variability type, magnitude range, and dip/period remarks.",
            "Attach or cite the TESS light-curve verification plot and vetting summary.",
        ]
    if portal_key == "SPACE_WARPS":
        return [
            f"Sign in to Zooniverse via OAuth ({ZOONIVERSE_SIGNIN_URL}) and open Space Warps ({portal_def['url']}).",
            "Submit or annotate the candidate on the Space Warps Talk board with tags #einstein-ring #strong-lens.",
            "Provide Legacy Survey DR10 coordinates, deflector photometry/Sersic index, residual arc S/N, "
            "azimuthal coverage, tangential alignment, and attach the 4-panel LS-DR10 + Tractor residual PNG.",
        ]
    return [
        "No citizen-science portal ingestion applies to non-WD hypervelocity stars; retain this local "
        "follow-up spectroscopy dossier for telescope/proposal submission.",
        f"Verify SIMBAD status at {portal_def['url']} using both J2016.0 and J2000.0 coordinates.",
        "Use the Gaia DR3 astrometry (v_tan, v_tan_low1sig, v_tan_zp, v_gal_min, RUWE) and multi-epoch "
        "DSS2 vs LS-DR10/PS1 PNGs to propose spectroscopic radial-velocity confirmation.",
    ]


def _build_fields_for_portal(portal_key: str, row: Mapping[str, Any]) -> dict[str, Any]:
    portal_def = get_portal_definition(portal_key)
    cand_id = str(_first_present(row, "candidate_id"))
    primary_id = str(_first_present(row, "primary_catalog_id"))
    secondary_ids = str(_first_present(row, "secondary_catalog_ids"))
    ra_j2000_deg = _first_present(row, "ra_j2000_deg", "ra_deg")
    dec_j2000_deg = _first_present(row, "dec_j2000_deg", "dec_deg")
    ra_j2000_hms = _first_present(row, "ra_j2000_hms", "ra_hms")
    dec_j2000_dms = _first_present(row, "dec_j2000_dms", "dec_dms")
    ra_j2016_deg = _first_present(row, "ra_j2016_deg")
    dec_j2016_deg = _first_present(row, "dec_j2016_deg")
    simbad_status = str(_first_present(row, "simbad_status", default="NOT_IN_SIMBAD"))
    novelty_status = str(_first_present(row, "novelty_status", default="NOVEL_CANDIDATE"))

    if portal_key == "BACKYARD_WORLDS_WD":
        return {
            "form_url": portal_def.get("form_url", portal_def["url"]),
            "talk_url": portal_def.get("talk_url", portal_def["url"]),
            "candidate_id": cand_id,
            "gaia_dr3_source_id": _first_present(row, "source_id", "gaia_source_id", default=primary_id),
            "wise_designation": _first_present(row, "allwise_designation", "wise_id", default=secondary_ids),
            "ra_j2000_deg": ra_j2000_deg,
            "dec_j2000_deg": dec_j2000_deg,
            "ra_j2000_hms": ra_j2000_hms,
            "dec_j2000_dms": dec_j2000_dms,
            "ra_j2016_deg": ra_j2016_deg,
            "dec_j2016_deg": dec_j2016_deg,
            "phot_g_mean_mag": _first_present(row, "phot_g_mean_mag", "g_mag"),
            "bp_rp": _first_present(row, "bp_rp"),
            "w1mpro": _first_present(row, "w1mpro", "w1_mag"),
            "w2mpro": _first_present(row, "w2mpro", "w2_mag"),
            "w1_minus_w2": _first_present(row, "w1_w2", "w1_minus_w2"),
            "sigma_w1_w2": _first_present(row, "sigma_w1_w2"),
            "sigma_g_w2": _first_present(row, "sigma_g_w2"),
            "pmra_mas_yr": _first_present(row, "pmra", "pmra_mas_yr"),
            "pmdec_mas_yr": _first_present(row, "pmdec", "pmdec_mas_yr"),
            "parallax_mas": _first_present(row, "parallax", "parallax_mas"),
            "simbad_status": simbad_status,
            "novelty_status": novelty_status,
            "recommended_talk_tags": ["#white-dwarf", "#ir-excess", "#vetted"],
            "comments": (
                f"Candidate {cand_id} ({primary_id}) at J2000 {ra_j2000_hms} {dec_j2000_dms}. "
                f"SIMBAD: {simbad_status}; Novelty: {novelty_status}."
            ),
        }

    if portal_key == "NASA_DISK_DETECTIVE":
        return {
            "project_url": portal_def["url"],
            "talk_url": portal_def.get("talk_url", portal_def["url"]),
            "candidate_id": cand_id,
            "wise_designation": _first_present(row, "allwise_designation", "wise_id", default=primary_id),
            "gaia_dr3_source_id": _first_present(row, "source_id", "gaia_source_id", default=primary_id),
            "ra_j2000_deg": ra_j2000_deg,
            "dec_j2000_deg": dec_j2000_deg,
            "ra_j2000_hms": ra_j2000_hms,
            "dec_j2000_dms": dec_j2000_dms,
            "w1mpro": _first_present(row, "w1mpro", "w1_mag"),
            "w2mpro": _first_present(row, "w2mpro", "w2_mag"),
            "sigma_w1_w2": _first_present(row, "sigma_w1_w2"),
            "sigma_g_w2": _first_present(row, "sigma_g_w2"),
            "phot_g_mean_mag": _first_present(row, "phot_g_mean_mag", "g_mag"),
            "simbad_status": simbad_status,
            "recommended_talk_tags": ["#disk-candidate", "#white-dwarf", "#wise-excess"],
            "notes": f"IR-excess WD disk candidate {cand_id}; unblended in Gaia/PS1/WISE.",
        }

    if portal_key == "EXOFOP_TESS_CTOI":
        tic_id = _first_present(row, "tic_id", "TIC")
        tic_digits = re.sub(r"\D+", "", str(tic_id)) if tic_id != "" else ""
        target_url = (
            portal_def["target_url_template"].format(tic_id=tic_digits)
            if tic_digits and "target_url_template" in portal_def
            else portal_def["url"]
        )
        return {
            "portal_url": portal_def["url"],
            "target_url": target_url,
            "tic_id": tic_id,
            "gaia_dr3_source_id": _first_present(row, "source_id", "gaia_source_id", default=primary_id),
            "ra_j2000_deg": ra_j2000_deg,
            "dec_j2000_deg": dec_j2000_deg,
            "ra_j2000_hms": ra_j2000_hms,
            "dec_j2000_dms": dec_j2000_dms,
            "period_days": _first_present(row, "bls_period_d", "period_d", "period_days"),
            "transit_epoch_btjd": _first_present(row, "bls_t0_btjd", "dip_t0_btjd", "epoch_btjd"),
            "duration_hours": _first_present(row, "dip_duration_hr", "bls_duration_hr", "duration_hr"),
            "depth_ppm": _first_present(row, "bls_depth_ppm", "dip_depth_ppm", "depth_ppm"),
            "bls_sde": _first_present(row, "bls_sde"),
            "dip_snr": _first_present(row, "dip_snr"),
            "sap_pdc_ratio": _first_present(row, "sap_pdc_ratio"),
            "crowdsap": _first_present(row, "crowdsap"),
            "tess_author": _first_present(row, "tess_author"),
            "ctoi_notes": (
                f"WD planetary debris transit-dip candidate {cand_id}; SIMBAD={simbad_status}; "
                f"artifact rubric pass={row.get('artifact_rubric_pass', '')}."
            ),
        }

    if portal_key == "AAVSO_VSX":
        return {
            "portal_url": portal_def["url"],
            "proposed_name": cand_id,
            "cross_ids": ", ".join(x for x in (primary_id, secondary_ids) if x),
            "ra_j2000_deg": ra_j2000_deg,
            "dec_j2000_deg": dec_j2000_deg,
            "ra_j2000_hms": ra_j2000_hms,
            "dec_j2000_dms": dec_j2000_dms,
            "variability_type": _first_present(row, "vsx_var_type", default="WD+DB/VAR"),
            "mag_band": "TESS" if _first_present(row, "tic_id") != "" else "G",
            "reference_mag": _first_present(row, "phot_g_mean_mag", "tess_mag"),
            "period_days": _first_present(row, "bls_period_d", "period_d"),
            "dip_snr": _first_present(row, "dip_snr"),
            "dip_depth_ppm": _first_present(row, "dip_depth_ppm", "bls_depth_ppm"),
            "dip_duration_hr": _first_present(row, "dip_duration_hr"),
            "simbad_status": simbad_status,
            "remarks": (
                f"Vetted WD debris dip/variability candidate {cand_id} ({primary_id}); "
                f"SAP/PDC & centroid vetted."
            ),
        }

    if portal_key == "SPACE_WARPS":
        return {
            "project_url": portal_def["url"],
            "legacy_url": portal_def.get("legacy_url", ""),
            "candidate_id": cand_id,
            "ls_dr10_id": _first_present(row, "ls_objid", "ls_id", default=primary_id),
            "brickid": _first_present(row, "brickid"),
            "objid": _first_present(row, "objid"),
            "ra_j2000_deg": ra_j2000_deg,
            "dec_j2000_deg": dec_j2000_deg,
            "ra_j2000_hms": ra_j2000_hms,
            "dec_j2000_dms": dec_j2000_dms,
            "dered_mag_g": _first_present(row, "dered_mag_g", "g_mag"),
            "dered_mag_r": _first_present(row, "dered_mag_r", "r_mag"),
            "dered_mag_z": _first_present(row, "dered_mag_z", "z_mag"),
            "sersic": _first_present(row, "sersic"),
            "ellipticity": _first_present(row, "ellipticity"),
            "arc_peak_snr": _first_present(row, "arc_peak_snr"),
            "ring_az_coverage": _first_present(row, "ring_az_coverage"),
            "arc_clump_contrast": _first_present(row, "arc_clump_contrast"),
            "delta_gr_color": _first_present(row, "delta_gr_color"),
            "tangential_alignment": _first_present(row, "tangential_alignment"),
            "simbad_status": simbad_status,
            "recommended_talk_tags": ["#einstein-ring", "#strong-lens", "#ls-dr10"],
            "notes": f"Strong-lensing Einstein ring candidate {cand_id} in LS-DR10.",
        }

    # GAIA_SIMBAD_FOLLOWUP_DOSSIER
    return {
        "reference_url": portal_def["url"],
        "candidate_id": cand_id,
        "gaia_dr3_source_id": _first_present(row, "source_id", "gaia_source_id", default=primary_id),
        "ra_j2016_deg": ra_j2016_deg,
        "dec_j2016_deg": dec_j2016_deg,
        "ra_j2000_deg": ra_j2000_deg,
        "dec_j2000_deg": dec_j2000_deg,
        "ra_j2000_hms": ra_j2000_hms,
        "dec_j2000_dms": dec_j2000_dms,
        "parallax_mas": _first_present(row, "parallax", "parallax_mas"),
        "parallax_error_mas": _first_present(row, "parallax_error_mas", "parallax_error"),
        "parallax_over_error": _first_present(row, "parallax_over_error"),
        "pmra_mas_yr": _first_present(row, "pmra", "pmra_mas_yr"),
        "pmdec_mas_yr": _first_present(row, "pmdec", "pmdec_mas_yr"),
        "v_tan_km_s": _first_present(row, "v_tan", "v_tan_km_s"),
        "v_tan_low1sig_km_s": _first_present(row, "v_tan_low1sig_km_s", "v_tan_low1sig"),
        "v_tan_zp_km_s": _first_present(row, "v_tan_zp_km_s", "v_tan_zp"),
        "v_gal_min_km_s": _first_present(row, "v_gal_min_km_s", "v_gal_min"),
        "velocity_tier": _first_present(row, "velocity_tier"),
        "ruwe": _first_present(row, "ruwe"),
        "phot_g_mean_mag": _first_present(row, "phot_g_mean_mag", "g_mag"),
        "bp_rp": _first_present(row, "bp_rp"),
        "simbad_status": simbad_status,
        "followup_notes": (
            f"Uncatalogued high-tangential-velocity star {cand_id}; recommended for radial-velocity "
            "and spectroscopic abundance follow-up."
        ),
    }


def build_portal_payload(candidate_row: Mapping[str, Any]) -> dict[str, Any]:
    """Construct a complete, JSON-serializable pre-filled submission payload for a vetted candidate."""
    target_portal = validate_portal_key(str(_first_present(candidate_row, "target_portal")))
    secondary_portals = _parse_secondary_portals(candidate_row.get("secondary_portals", ""))
    portal_def = get_portal_definition(target_portal)

    common_set = set(COMMON_CANDIDATE_COLUMNS)
    measurements: dict[str, Any] = {}
    for col, raw_val in candidate_row.items():
        if col in common_set:
            continue
        cleaned = _clean_scalar(raw_val)
        if cleaned != "":
            measurements[col] = cleaned

    primary_fields = _build_fields_for_portal(target_portal, candidate_row)
    secondary_fields = {
        sec_key: _build_fields_for_portal(sec_key, candidate_row) for sec_key in secondary_portals
    }

    artifact_pass_raw = candidate_row.get("artifact_rubric_pass", False)
    if isinstance(artifact_pass_raw, str):
        artifact_pass = artifact_pass_raw.strip().lower() in {"true", "1", "yes"}
    else:
        artifact_pass = bool(artifact_pass_raw)

    return {
        "schema_version": "1.0",
        "generated_at_utc": utc_now_iso(),
        "candidate_id": str(_first_present(candidate_row, "candidate_id")),
        "track": str(_first_present(candidate_row, "track")),
        "coord_epoch": str(_first_present(candidate_row, "coord_epoch")),
        "coordinates": {
            "primary_epoch": str(_first_present(candidate_row, "coord_epoch")),
            "ra_deg": _first_present(candidate_row, "ra_deg"),
            "dec_deg": _first_present(candidate_row, "dec_deg"),
            "ra_hms": _first_present(candidate_row, "ra_hms"),
            "dec_dms": _first_present(candidate_row, "dec_dms"),
            "ra_j2000_deg": _first_present(candidate_row, "ra_j2000_deg"),
            "dec_j2000_deg": _first_present(candidate_row, "dec_j2000_deg"),
            "ra_j2000_hms": _first_present(candidate_row, "ra_j2000_hms"),
            "dec_j2000_dms": _first_present(candidate_row, "dec_j2000_dms"),
            "ra_j2016_deg": _first_present(candidate_row, "ra_j2016_deg"),
            "dec_j2016_deg": _first_present(candidate_row, "dec_j2016_deg"),
        },
        "catalog_ids": {
            "primary_catalog_id": _first_present(candidate_row, "primary_catalog_id"),
            "secondary_catalog_ids": _first_present(candidate_row, "secondary_catalog_ids"),
        },
        "simbad": {
            "simbad_status": _first_present(candidate_row, "simbad_status"),
            "simbad_main_id": _first_present(candidate_row, "simbad_main_id"),
            "simbad_otype": _first_present(candidate_row, "simbad_otype"),
            "simbad_sep_arcsec": _first_present(candidate_row, "simbad_sep_arcsec"),
        },
        "novelty_status": _first_present(candidate_row, "novelty_status"),
        "vetting_status": _first_present(candidate_row, "vetting_status"),
        "artifact_rubric": {
            "pass": artifact_pass,
            "notes": _first_present(candidate_row, "artifact_rubric_notes"),
        },
        "artifacts": {
            "cutout_png_path": _first_present(candidate_row, "cutout_png_path"),
            "lightcurve_png_path": _first_present(candidate_row, "lightcurve_png_path"),
        },
        "measurements": measurements,
        "target_portal": target_portal,
        "portal_official_name": portal_def["official_name"],
        "portal_tier": portal_def["tier"],
        "portal_url": portal_def["url"],
        "secondary_portals": secondary_portals,
        "portal_form_fields": primary_fields,
        "secondary_portal_fields": secondary_fields,
        "submission_instructions": _portal_instructions(target_portal, primary_fields),
    }


def _safe_headers_dict(resp: Any) -> dict[str, str]:
    raw_headers = getattr(resp, "headers", None)
    if raw_headers is None:
        return {}
    try:
        return {str(k): str(v) for k, v in dict(raw_headers).items()}
    except Exception:
        return {}


def _safe_redirect_chain(resp: Any) -> list[str]:
    history = getattr(resp, "history", None)
    if not isinstance(history, (list, tuple)):
        return []
    chain: list[str] = []
    for item in history:
        url_val = getattr(item, "url", None)
        status_val = getattr(item, "status_code", None)
        if url_val:
            chain.append(f"{status_val}:{url_val}" if status_val is not None else str(url_val))
    return chain


def _safe_get_probe(
    url: str,
    *,
    session: requests.Session,
    headers: dict[str, str],
    timeout: float,
    max_attempts: int = 2,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> requests.Response:
    """Execute a non-destructive GET probe with transient retry and sandbox-403 detection."""
    last_exc: Exception | None = None
    attempts = max(1, int(max_attempts))
    for attempt in range(attempts):
        try:
            resp = session.get(url, headers=headers, timeout=timeout, allow_redirects=True)
        except (requests.ConnectionError, requests.ReadTimeout, requests.Timeout) as exc:
            last_exc = exc
            if attempt + 1 >= attempts:
                raise
            sleep_fn(1.0 * (attempt + 1))
            continue

        if is_sandbox_policy_block(resp):
            raise SandboxNetworkBlockedError(
                f"Outbound network blocked by sandbox proxy policy (HTTP 403) for {url}: "
                f"{(getattr(resp, 'text', '') or '').strip()[:240]}"
            )

        status = int(getattr(resp, "status_code", 0) or 0)
        if status in RETRYABLE_STATUS_CODES and attempt + 1 < attempts:
            sleep_fn(1.0 * (attempt + 1))
            continue
        return resp

    assert last_exc is not None
    raise last_exc


def _inspect_http_response(url: str, resp: requests.Response) -> PortalProbeResult:
    headers = _safe_headers_dict(resp)
    headers_lower = {k.lower(): v for k, v in headers.items()}
    status_code = int(getattr(resp, "status_code", 0) or 0)
    final_url = str(getattr(resp, "url", "") or url)
    text = str(getattr(resp, "text", "") or "")
    content_type = headers_lower.get("content-type", "")
    redirect_chain = _safe_redirect_chain(resp)

    cookies_obj = getattr(resp, "cookies", None)
    has_cookies = "set-cookie" in headers_lower
    if not has_cookies and cookies_obj is not None:
        try:
            has_cookies = len(cookies_obj) > 0
        except Exception:
            has_cookies = False

    csrf_hits = [name for name, pat in _CSRF_PATTERNS if pat.search(text)]
    combined_for_login = f"{final_url}\n{text[:40000]}"
    login_hits = [name for name, pat in _LOGIN_PATTERNS if pat.search(combined_for_login)]
    captcha_hits = [name for name, pat in _CAPTCHA_PATTERNS if pat.search(text[:40000])]

    google_form_detected = (
        "docs.google.com/forms" in final_url.lower()
        or "docs.google.com/forms" in url.lower()
        or "formresponse" in text.lower()
        or "google_form_fbzx" in csrf_hits
    )
    discovered_forms = sorted(set(_GOOGLE_FORM_LINK_RE.findall(text[:80000])))

    panoptes_meta: dict[str, Any] | None = None
    if "zooniverse.org/api/" in url.lower() and status_code < 400:
        try:
            payload = resp.json()
            if isinstance(payload, dict):
                projects = payload.get("projects")
                if isinstance(projects, list) and projects:
                    proj = projects[0]
                    if isinstance(proj, dict):
                        panoptes_meta = {
                            "id": proj.get("id"),
                            "slug": proj.get("slug"),
                            "display_name": proj.get("display_name"),
                            "live": proj.get("live"),
                            "launch_approved": proj.get("launch_approved"),
                            "classifications_count": proj.get("classifications_count"),
                            "subjects_count": proj.get("subjects_count"),
                            "talk_disabled": proj.get("talk_disabled"),
                        }
        except Exception:
            panoptes_meta = None

    return PortalProbeResult(
        url=url,
        final_url=final_url,
        status_code=status_code,
        reachable=(200 <= status_code < 400),
        redirected=bool(redirect_chain) or (final_url.rstrip("/") != url.rstrip("/")),
        redirect_chain=redirect_chain,
        content_type=content_type,
        set_cookie_present=has_cookies,
        csrf_tokens_detected=csrf_hits,
        login_wall_markers=login_hits,
        captcha_markers=captcha_hits,
        google_form_detected=google_form_detected,
        discovered_form_urls=discovered_forms,
        panoptes_metadata=panoptes_meta,
    )


def _probe_urls_for_portal(portal_key: str) -> list[str]:
    portal_def = get_portal_definition(portal_key)
    urls = list(portal_def.get("probe_endpoints", []))
    # Also ensure main web URL & Zooniverse sign_in are probed where applicable.
    main_url = portal_def.get("url", "")
    if portal_def.get("tier") == "PRIMARY" and main_url and main_url not in urls:
        urls.insert(0, main_url)
    if portal_key in {"BACKYARD_WORLDS_WD", "NASA_DISK_DETECTIVE", "SPACE_WARPS"}:
        if ZOONIVERSE_SIGNIN_URL not in urls:
            urls.append(ZOONIVERSE_SIGNIN_URL)
    return urls


def _summarize_constraints(
    portal_key: str,
    probe_results: list[PortalProbeResult],
    *,
    dry_run: bool = False,
) -> tuple[str, list[str], str]:
    portal_def = get_portal_definition(portal_key)
    if portal_def["tier"] == "FOLLOWUP_DOSSIER":
        return (
            "FOLLOWUP_DOSSIER_LOCAL",
            ["LOCAL_FOLLOWUP_DOSSIER_ONLY"],
            portal_def["submission_mechanism"],
        )

    if dry_run:
        return (
            "SKIPPED_DRY_RUN",
            ["DRY_RUN_NO_NETWORK"],
            f"Dry-run mode skipped live HTTP probes; expected constraint: {portal_def['submission_mechanism']}",
        )

    if probe_results and all(p.sandbox_blocked for p in probe_results):
        return (
            "PROBE_BLOCKED_SANDBOX_PROXY",
            ["SANDBOX_NETWORK_BLOCKED"],
            f"Outbound probe blocked by sandbox proxy (HTTP 403); expected constraint: {portal_def['submission_mechanism']}",
        )

    constraints: list[str] = []
    if any(p.google_form_detected or p.discovered_form_urls for p in probe_results):
        constraints.append("MANUAL_GOOGLE_FORM")
    if any("zooniverse_sign_in" in p.login_wall_markers or "oauth_login" in p.login_wall_markers for p in probe_results):
        constraints.append("ZOONIVERSE_OAUTH_LOGIN_REQUIRED")
    elif any(p.login_wall_markers for p in probe_results):
        constraints.append("LOGIN_AUTHENTICATION_REQUIRED")
    if any(p.csrf_tokens_detected for p in probe_results):
        constraints.append("CSRF_TOKEN_REQUIRED")
    if any(p.captcha_markers for p in probe_results):
        constraints.append("CAPTCHA_REQUIRED")
    if any(p.set_cookie_present for p in probe_results):
        constraints.append("SESSION_COOKIE_REQUIRED")
    if any(p.status_code in {401, 403} for p in probe_results):
        constraints.append("HTTP_AUTH_REQUIRED")
    if not constraints:
        if all(p.error and not p.reachable for p in probe_results):
            constraints.append("PROBE_NETWORK_ERROR")
            return (
                "PROBE_ERROR_NETWORK",
                constraints,
                f"Live probe failed ({probe_results[0].error}); expected constraint: {portal_def['submission_mechanism']}",
            )
        constraints.append("MANUAL_WEB_SUBMISSION_REQUIRED")

    reachable_codes = [f"{p.url} -> HTTP {p.status_code}" for p in probe_results if p.status_code is not None]
    summary = (
        f"{portal_def['submission_mechanism']} | Observed: {', '.join(constraints)}"
        + (f" | Probes: {'; '.join(reachable_codes[:4])}" if reachable_codes else "")
    )
    return "MANUAL_SUBMISSION_REQUIRED", constraints, summary


def probe_portal(
    portal_key: str,
    *,
    session: requests.Session | None = None,
    timeout: float = DEFAULT_PORTAL_PROBE_TIMEOUT_S,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Safely probe a single portal via non-destructive HTTP GET requests."""
    key = validate_portal_key(portal_key)
    portal_def = get_portal_definition(key)
    sess = session or create_session()

    probe_results: list[PortalProbeResult] = []
    if not dry_run and portal_def["tier"] == "PRIMARY":
        for url in _probe_urls_for_portal(key):
            headers = {"User-Agent": USER_AGENT}
            if "zooniverse.org/api/" in url.lower():
                headers["Accept"] = PANOPTES_ACCEPT_HEADER
            try:
                resp = _safe_get_probe(url, session=sess, headers=headers, timeout=timeout)
                probe_results.append(_inspect_http_response(url, resp))
            except SandboxNetworkBlockedError as exc:
                probe_results.append(
                    PortalProbeResult(
                        url=url,
                        status_code=403,
                        sandbox_blocked=True,
                        error=str(exc),
                    )
                )
            except Exception as exc:
                probe_results.append(PortalProbeResult(url=url, error=str(exc)))

    submission_status, detected_constraints, constraint_summary = _summarize_constraints(
        key,
        probe_results,
        dry_run=dry_run,
    )

    return {
        "portal_key": key,
        "official_name": portal_def["official_name"],
        "tier": portal_def["tier"],
        "url": portal_def["url"],
        "applicable_tracks": list(portal_def["applicable_tracks"]),
        "supports_unauthenticated_post": bool(portal_def.get("supports_unauthenticated_post", False)),
        "programmatic_post_attempted": False,
        "programmatic_post_succeeded": False,
        "submission_status": submission_status,
        "detected_constraints": detected_constraints,
        "constraint_summary": constraint_summary,
        "probe_results": [p.to_dict() for p in probe_results],
    }


def _collect_candidates_by_portal(
    candidates: Iterable[Mapping[str, Any]] | None,
) -> tuple[dict[str, list[str]], dict[str, list[str]], int]:
    primary_map: dict[str, list[str]] = {k: [] for k in ALLOWED_TARGET_PORTALS}
    secondary_map: dict[str, list[str]] = {k: [] for k in ALLOWED_TARGET_PORTALS}
    total = 0
    if not candidates:
        return primary_map, secondary_map, total

    for row in candidates:
        cand_id = str(_first_present(row, "candidate_id"))
        portal_key = validate_portal_key(str(_first_present(row, "target_portal")))
        if cand_id and cand_id not in primary_map[portal_key]:
            primary_map[portal_key].append(cand_id)
        for sec_key in _parse_secondary_portals(row.get("secondary_portals", "")):
            if cand_id and cand_id not in secondary_map[sec_key]:
                secondary_map[sec_key].append(cand_id)
        total += 1
    return primary_map, secondary_map, total


def _render_submission_summary_md(log_payload: Mapping[str, Any]) -> str:
    lines: list[str] = [
        "# Submission Readiness & Portal Probe Summary",
        "",
        f"- **Generated (UTC):** `{log_payload['generated_at_utc']}`",
        f"- **Live Submit Requested (`--submit-live`):** `{log_payload['submit_live_requested']}`",
        f"- **Total Vetted Submission-Ready Candidates:** `{log_payload['total_vetted_candidates']}`",
        f"- **Primary Portals Probed:** `{log_payload['primary_portals_count']}`",
        "",
        "## Primary Citizen-Science & Astronomical Portals",
        "",
        "| Portal Key | Official Name | Status | HTTP Probes | Matched Candidates | Dossiers | Constraint Summary |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for key in PRIMARY_PORTAL_ORDER:
        entry = log_payload["portals"][key]
        probes_str = ", ".join(
            f"{p.get('status_code') if p.get('status_code') is not None else 'ERR'}"
            for p in entry.get("probe_results", [])
        ) or "none"
        matched_ids = ", ".join(entry.get("matched_candidate_ids", [])) or "none (0 matched)"
        dossiers = ", ".join(entry.get("matched_dossier_paths", [])) or "none"
        constraint = str(entry.get("constraint_summary", "")).replace("|", "\\|")
        lines.append(
            f"| `{key}` | {entry['official_name']} | `{entry['submission_status']}` | {probes_str} | "
            f"{matched_ids} | {dossiers} | {constraint} |"
        )

    lines.extend(
        [
            "",
            "## Tier-2 Follow-Up Dossier Targets",
            "",
            "| Target Key | Name | Status | Matched Candidates | Dossiers | Notes |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    for key in FOLLOWUP_PORTAL_ORDER:
        entry = log_payload["followup_dossiers"][key]
        matched_ids = ", ".join(entry.get("matched_candidate_ids", [])) or "none (0 matched)"
        dossiers = ", ".join(entry.get("matched_dossier_paths", [])) or "none"
        lines.append(
            f"| `{key}` | {entry['official_name']} | `{entry['submission_status']}` | "
            f"{matched_ids} | {dossiers} | {entry['constraint_summary']} |"
        )

    if log_payload.get("errors"):
        lines.extend(["", "## Errors", ""])
        for err in log_payload["errors"]:
            lines.append(f"- {err}")

    lines.append("")
    return "\n".join(lines)


def _has_verified_live_probes(entry: Mapping[str, Any]) -> bool:
    status = str(entry.get("submission_status", ""))
    if status in {"SKIPPED_DRY_RUN", "PROBE_BLOCKED_SANDBOX_PROXY", "PROBE_ERROR_NETWORK"}:
        return False
    probes = entry.get("probe_results")
    if not isinstance(probes, list) or not probes:
        return False
    return any(
        isinstance(p, Mapping) and p.get("status_code") is not None and not p.get("sandbox_blocked")
        for p in probes
    )


def load_prior_live_probes(log_path: Path | str) -> tuple[dict[str, dict[str, Any]], str]:
    """Load verified live portal probe entries from an existing submission_log.json."""
    path = Path(log_path)
    if not path.is_file():
        return {}, ""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}, ""
    if not isinstance(raw, Mapping):
        return {}, ""
    prior_ts = str(raw.get("generated_at_utc", ""))
    portals = raw.get("portals", {})
    if not isinstance(portals, Mapping):
        return {}, ""
    reusable: dict[str, dict[str, Any]] = {}
    for key, entry in portals.items():
        if isinstance(entry, Mapping) and _has_verified_live_probes(entry):
            reusable[str(key)] = dict(entry)
    return reusable, prior_ts


def probe_all_portals(
    *,
    session: requests.Session | None = None,
    candidates_by_portal: Mapping[str, Iterable[str]] | None = None,
    candidates: Iterable[Mapping[str, Any]] | None = None,
    dossiers_by_candidate: Mapping[str, str] | None = None,
    output_dir: Path | str = SUBMISSIONS_DIR,
    submit_live: bool = False,
    dry_run: bool = False,
    reuse_probes: bool = False,
    timeout: float = DEFAULT_PORTAL_PROBE_TIMEOUT_S,
) -> dict[str, Any]:
    """Probe all 5 primary portals (+ follow-up metadata) and write submission_log.json & summary."""
    sess = session or create_session()
    out_dir = Path(output_dir)
    log_path = out_dir / "submission_log.json"
    summary_path = out_dir / "submission_summary.md"
    dossiers_lookup = {str(k): str(v) for k, v in (dossiers_by_candidate or {}).items()}

    should_reuse = bool(reuse_probes)
    prior_probes: dict[str, dict[str, Any]] = {}
    prior_ts = ""
    if should_reuse:
        prior_probes, prior_ts = load_prior_live_probes(log_path)

    if candidates_by_portal is not None:
        primary_map: dict[str, list[str]] = {k: [] for k in ALLOWED_TARGET_PORTALS}
        secondary_map: dict[str, list[str]] = {k: [] for k in ALLOWED_TARGET_PORTALS}
        seen_ids: set[str] = set()
        for portal_key, cand_ids in candidates_by_portal.items():
            key = validate_portal_key(portal_key)
            for cid in cand_ids:
                cid_str = str(cid).strip()
                if cid_str and cid_str not in primary_map[key]:
                    primary_map[key].append(cid_str)
                    seen_ids.add(cid_str)
        total_candidates = len(seen_ids)
    else:
        primary_map, secondary_map, total_candidates = _collect_candidates_by_portal(candidates)

    portals_payload: dict[str, dict[str, Any]] = {}
    followup_payload: dict[str, dict[str, Any]] = {}
    errors: list[str] = []

    for key in PRIMARY_PORTAL_ORDER:
        if should_reuse and key in prior_probes:
            entry = dict(prior_probes[key])
            entry["probe_source"] = "REUSED_PRIOR_LIVE_PROBE"
            if prior_ts:
                entry["prior_probe_timestamp_utc"] = entry.get("prior_probe_timestamp_utc") or prior_ts
        else:
            entry = probe_portal(key, session=sess, timeout=timeout, dry_run=dry_run)
            entry["probe_source"] = "DRY_RUN_SKIPPED" if dry_run else "LIVE_HTTP_GET"

        matched_ids = list(primary_map.get(key, []))
        sec_ids = list(secondary_map.get(key, []))
        matched_dossiers = [dossiers_lookup[cid] for cid in matched_ids if cid in dossiers_lookup]
        entry["matched_candidate_ids"] = matched_ids
        entry["secondary_candidate_ids"] = sec_ids
        entry["matched_dossier_paths"] = matched_dossiers

        # Strict live-submission guard: never POST when supports_unauthenticated_post is False
        # or any auth/CAPTCHA/login/manual-form constraint is present.
        if submit_live and matched_ids:
            if not entry["supports_unauthenticated_post"]:
                entry["programmatic_post_attempted"] = False
                entry["programmatic_post_succeeded"] = False
                entry["live_submit_note"] = (
                    "Programmatic POST blocked by safety policy: portal requires authentication, "
                    "OAuth, CSRF session, CAPTCHA, or manual Google Form entry."
                )
        for p in entry["probe_results"]:
            if p.get("error"):
                errors.append(f"{key} ({p['url']}): {p['error']}")
        portals_payload[key] = entry

    for key in FOLLOWUP_PORTAL_ORDER:
        entry = probe_portal(key, session=sess, timeout=timeout, dry_run=True)
        matched_ids = list(primary_map.get(key, []))
        sec_ids = list(secondary_map.get(key, []))
        matched_dossiers = [dossiers_lookup[cid] for cid in matched_ids if cid in dossiers_lookup]
        entry["matched_candidate_ids"] = matched_ids
        entry["secondary_candidate_ids"] = sec_ids
        entry["matched_dossier_paths"] = matched_dossiers
        followup_payload[key] = entry

    log_payload: dict[str, Any] = {
        "schema_version": "1.0",
        "generated_at_utc": utc_now_iso(),
        "submit_live_requested": bool(submit_live),
        "dry_run": bool(dry_run),
        "total_vetted_candidates": int(total_candidates),
        "primary_portals_count": len(PRIMARY_PORTAL_ORDER),
        "portals": portals_payload,
        "followup_dossiers": followup_payload,
        "errors": errors,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(log_payload, indent=2) + "\n", encoding="utf-8")
    summary_path.write_text(_render_submission_summary_md(log_payload), encoding="utf-8")

    log_payload["submission_log_path"] = str(log_path)
    log_payload["submission_summary_path"] = str(summary_path)
    return log_payload
