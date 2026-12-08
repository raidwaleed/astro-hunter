"""Reporting, portal probing, and candidate dossier generation."""

from __future__ import annotations

from .dossiers import (
    generate_all_dossiers,
    generate_candidate_dossier,
    load_query_funnel,
    load_vetted_candidates,
)
from .portals import (
    ALLOWED_TARGET_PORTALS,
    FOLLOWUP_DOSSIERS,
    PORTAL_DEFINITIONS,
    PRIMARY_PORTALS,
    PortalProbeResult,
    build_portal_payload,
    get_portal_definition,
    load_prior_live_probes,
    probe_all_portals,
    probe_portal,
)

__all__ = [
    "ALLOWED_TARGET_PORTALS",
    "FOLLOWUP_DOSSIERS",
    "PORTAL_DEFINITIONS",
    "PRIMARY_PORTALS",
    "PortalProbeResult",
    "build_portal_payload",
    "generate_all_dossiers",
    "generate_candidate_dossier",
    "get_portal_definition",
    "load_prior_live_probes",
    "load_query_funnel",
    "load_vetted_candidates",
    "probe_all_portals",
    "probe_portal",
]
