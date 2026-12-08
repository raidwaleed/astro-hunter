"""Shared infrastructure modules for the coordinated discovery pipeline."""

from __future__ import annotations

import importlib
from typing import Any

_SUBMODULE_EXPORTS: dict[str, tuple[str, ...]] = {
    ".config": (
        "ALLOWED_TARGET_PORTALS",
        "BASELINE_CHECKSUMS_PATH",
        "DATALAB_TAP_ASYNC",
        "DATALAB_TAP_SYNC",
        "DOSSIERS_DIR",
        "FOLLOWUP_DOSSIERS",
        "GAIA_TAP_ASYNC",
        "GAIA_TAP_FALLBACKS",
        "GAIA_TAP_SYNC",
        "IRSA_TAP_ASYNC",
        "IRSA_TAP_SYNC",
        "PORTAL_DEFINITIONS",
        "PRIMARY_PORTALS",
        "SIMBAD_TAP_ASYNC",
        "SIMBAD_TAP_FALLBACKS",
        "SIMBAD_TAP_SYNC",
        "SUBMISSIONS_DIR",
        "TAP_ENDPOINTS",
        "TRACK_OUTPUT_DIRS",
        "USER_AGENT",
        "VIZIER_TAP_ASYNC",
        "VIZIER_TAP_SYNC",
        "WORKSPACE_ROOT",
        "configure_matplotlib_agg",
        "format_dec_dms",
        "format_icrs_sexagesimal",
        "format_ra_hms",
        "galactic_lb",
        "propagate_coordinates",
    ),
    ".cutouts": (
        "evaluate_cutout_rubric",
        "extract_fits_epoch",
        "fetch_dss2_fits",
        "fetch_legacysurvey_fits",
        "fetch_legacysurvey_jpeg",
        "fetch_ps1_cutout",
        "fetch_unwise_cutout",
        "plot_multipanel_cutout",
        "plot_tess_lightcurve_3panel",
    ),
    ".isolation": (
        "IsolationError",
        "PROTECTED_DIRS",
        "PROTECTED_FILES",
        "collect_protected_inventory",
        "snapshot_baseline",
        "verify_isolation",
    ),
    ".schemas": (
        "COMMON_CANDIDATE_COLUMNS",
        "CandidateRecord",
        "FunnelStep",
        "QueryFunnel",
        "QueryRecord",
        "SchemaValidationError",
        "TRACK_RESULT_REQUIRED_KEYS",
        "TrackResult",
        "VALID_TRACKS",
        "VettingAudit",
        "VettingAuditRecord",
        "utc_now_iso",
        "validate_candidate_row",
        "validate_query_funnel",
        "validate_track_result",
        "validate_vetted_csv",
        "validate_vetting_audit",
        "write_candidates_csv",
        "write_query_funnel",
        "write_vetting_audit",
    ),
    ".tap_client": (
        "ChunkedQueryResult",
        "SandboxNetworkBlockedError",
        "TapQueryError",
        "create_session",
        "get_shared_session",
        "is_sandbox_policy_block",
        "parse_tap_response",
        "query_chunked",
        "request_with_retry",
        "run_tap_async",
        "run_tap_sync",
    ),
}

_SYMBOL_TO_MODULE: dict[str, str] = {
    symbol: mod for mod, symbols in _SUBMODULE_EXPORTS.items() for symbol in symbols
}


def __getattr__(name: str) -> Any:
    mod_name = _SYMBOL_TO_MODULE.get(name)
    if mod_name is not None:
        module = importlib.import_module(mod_name, __name__)
        return getattr(module, name)
    if f".{name}" in _SUBMODULE_EXPORTS:
        return importlib.import_module(f".{name}", __name__)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = sorted(_SYMBOL_TO_MODULE.keys())
