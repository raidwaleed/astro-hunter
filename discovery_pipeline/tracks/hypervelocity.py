"""Track 3: Hypervelocity 'Runaway' Stars search and vetting pipeline."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import math
from pathlib import Path
import re
import threading
from typing import Any, Callable, Sequence

from astropy.coordinates import Galactocentric, SkyCoord
from astropy.stats import sigma_clipped_stats
import astropy.units as u
from astropy.wcs import WCS
import numpy as np
import pandas as pd
import requests

from ..common.config import (
    DEFAULT_ASYNC_TIMEOUT_S,
    DEFAULT_TAP_TIMEOUT_S,
    GAIA_TAP_ASYNC,
    GAIA_TAP_FALLBACKS,
    GAIA_TAP_SYNC,
    SIMBAD_TAP_FALLBACKS,
    SIMBAD_TAP_SYNC,
    TRACK_OUTPUT_DIRS,
    VIZIER_TAP_SYNC,
    galactic_lb,
    propagate_coordinates,
)
from ..common.cutouts import (
    evaluate_cutout_rubric,
    extract_fits_epoch,
    fetch_dss2_fits,
    fetch_legacysurvey_fits,
    fetch_legacysurvey_jpeg,
    fetch_ps1_cutout,
    plot_multipanel_cutout,
)
from ..common.schemas import (
    CandidateRecord,
    FunnelStep,
    QueryFunnel,
    QueryRecord,
    TrackResult,
    VettingAudit,
    VettingAuditRecord,
    write_candidates_csv,
    write_query_funnel,
    write_vetting_audit,
)
from ..common.tap_client import (
    SandboxNetworkBlockedError,
    TapQueryError,
    create_session,
    get_shared_session,
    query_chunked,
    request_with_retry,
    run_tap_sync,
)

# Tangential velocity constant: 1 AU/yr in km/s = 4.740470463533348
K_VTAN_KM_S = 4.740470463533348
GAIA_ZP_OFFSET_MAS = 0.03
VIZIER_ASU_TSV_URL = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

# Parallax shells (matching Spec 4.3) to partition 1.8B-row Gaia DR3 queries.
# Sub-split by Galactic hemisphere and magnitude bins (with implied pm lower bounds
# pm > 450 * plx_min / 4.74047) so ORDER BY v_tan DESC never hits 60s TAP timeouts.
PARALLAX_SHELLS: tuple[dict[str, str], ...] = (
    {"label": "shell_0.1_0.5_north", "where": "parallax > 0.1 AND parallax <= 0.5 AND pm > 9.4 AND b > 15.0"},
    {"label": "shell_0.1_0.5_south", "where": "parallax > 0.1 AND parallax <= 0.5 AND pm > 9.4 AND b < -15.0"},
    {"label": "shell_0.5_1.5_north", "where": "parallax > 0.5 AND parallax <= 1.5 AND pm > 47.4 AND b > 15.0"},
    {"label": "shell_0.5_1.5_south", "where": "parallax > 0.5 AND parallax <= 1.5 AND pm > 47.4 AND b < -15.0"},
    {
        "label": "shell_1.5_5.0_north_bright",
        "where": "parallax > 1.5 AND parallax <= 5.0 AND pm > 142.3 AND b > 15.0 AND phot_g_mean_mag < 16.5",
    },
    {
        "label": "shell_1.5_5.0_north_faint",
        "where": "parallax > 1.5 AND parallax <= 5.0 AND pm > 142.3 AND b > 15.0 AND phot_g_mean_mag >= 16.5",
    },
    {
        "label": "shell_1.5_5.0_south_bright",
        "where": "parallax > 1.5 AND parallax <= 5.0 AND pm > 142.3 AND b < -15.0 AND phot_g_mean_mag < 16.5",
    },
    {
        "label": "shell_1.5_5.0_south_faint",
        "where": "parallax > 1.5 AND parallax <= 5.0 AND pm > 142.3 AND b < -15.0 AND phot_g_mean_mag >= 16.5",
    },
    {
        "label": "shell_gt_5.0_north_bright",
        "where": "parallax > 5.0 AND pm > 474.6 AND b > 15.0 AND phot_g_mean_mag < 16.5",
    },
    {
        "label": "shell_gt_5.0_north_faint",
        "where": "parallax > 5.0 AND pm > 474.6 AND b > 15.0 AND phot_g_mean_mag >= 16.5",
    },
    {
        "label": "shell_gt_5.0_south_bright",
        "where": "parallax > 5.0 AND pm > 474.6 AND b < -15.0 AND phot_g_mean_mag < 16.5",
    },
    {
        "label": "shell_gt_5.0_south_faint",
        "where": "parallax > 5.0 AND pm > 474.6 AND b < -15.0 AND phot_g_mean_mag >= 16.5",
    },
)

KNOWN_HVS_VIZIER_CATALOGS: tuple[str, ...] = (
    "J/MNRAS/481/5470",
    "J/ApJS/252/3",
    "J/MNRAS/491/2465",
)

CUT_THRESHOLDS: dict[str, Any] = {
    "parallax_min_mas": 0.1,
    "parallax_over_error_min": 10.0,
    "abs_gal_b_min_deg": 15.0,
    "ruwe_max": 1.4,
    "astrometric_params_solved": [31, 95],
    "visibility_periods_used_min": 12,
    "astrometric_matched_transits_min": 12,
    "astrometric_excess_noise_max": 1.0,
    "astrometric_excess_noise_sig_max": 2.0,
    "ipd_frac_multi_peak_max": 2,
    "ipd_gof_harmonic_amplitude_max": 0.1,
    "duplicated_source": False,
    "phot_g_mean_mag_max": 19.0,
    "riello_bp_rp_excess_guard": True,
    "v_tan_min_km_s": 450.0,
    "v_tan_low1sig_min_km_s": 400.0,
    "v_tan_zp_min_km_s_if_plx_lt_0.5": 400.0,
    "gaia_zp_offset_mas": GAIA_ZP_OFFSET_MAS,
    "v_gal_escape_tier_min_km_s": 500.0,
    "simbad_cone_arcsec": 15.0,
    "simbad_direct_reject_arcsec": 5.0,
    "simbad_high_pm_epoch_match_arcsec": 3.0,
    "vizier_hvs_cone_arcsec": 10.0,
    "gaia_neighbor_reject_arcsec": 4.0,
    "max_per_parallax_shell": 1000,
    "default_top_eval_cap": 150,
    "default_vetted_cutout_cap": 20,
}

TRACK_EXTRA_COLUMNS: tuple[str, ...] = (
    "source_id",
    "parallax_mas",
    "parallax_error_mas",
    "parallax_over_error",
    "pmra_mas_yr",
    "pmra_error_mas_yr",
    "pmdec_mas_yr",
    "pmdec_error_mas_yr",
    "pm_tot_mas_yr",
    "ruwe",
    "astrometric_params_solved",
    "visibility_periods_used",
    "astrometric_matched_transits",
    "astrometric_excess_noise",
    "astrometric_excess_noise_sig",
    "ipd_frac_multi_peak",
    "ipd_gof_harmonic_amplitude",
    "duplicated_source",
    "phot_g_mean_mag",
    "bp_rp",
    "phot_bp_rp_excess_factor",
    "abs_mag_g",
    "is_wd_locus",
    "galactic_l_deg",
    "galactic_b_deg",
    "radial_velocity_km_s",
    "radial_velocity_error_km_s",
    "v_tan_km_s",
    "v_tan_low1sig_km_s",
    "v_tan_zp_km_s",
    "v_gal_min_km_s",
    "v_gal_vrad_at_min_km_s",
    "velocity_tier",
    "dss2_epoch_year",
    "dss2_epoch_source",
    "recent_epoch_survey",
    "recent_epoch_year",
    "epoch_baseline_yr",
    "predicted_dss2_offset_arcsec",
    "dss2_detected_snr",
    "nearest_gaia_neighbor_arcsec",
    "vizier_hvs_match",
)

GAIA_SHELL_ADQL_TEMPLATE = """
SELECT TOP 1000
    source_id,
    ra,
    dec,
    l,
    b,
    parallax,
    parallax_error,
    parallax_over_error,
    pmra,
    pmra_error,
    pmdec,
    pmdec_error,
    pm,
    ruwe,
    astrometric_params_solved,
    visibility_periods_used,
    astrometric_matched_transits,
    astrometric_excess_noise,
    astrometric_excess_noise_sig,
    ipd_frac_multi_peak,
    ipd_gof_harmonic_amplitude,
    duplicated_source,
    phot_g_mean_mag,
    phot_bp_mean_mag,
    phot_rp_mean_mag,
    bp_rp,
    phot_bp_rp_excess_factor,
    radial_velocity,
    radial_velocity_error,
    4.740470463533348 * SQRT(pmra * pmra + pmdec * pmdec) / parallax AS v_tan_approx
FROM gaiadr3.gaia_source
WHERE {where}
  AND parallax_over_error >= 10.0
  AND ABS(b) > 15.0
  AND ruwe < 1.4
  AND astrometric_params_solved IN (31, 95)
  AND visibility_periods_used >= 12
  AND astrometric_matched_transits >= 12
  AND astrometric_excess_noise < 1.0
  AND astrometric_excess_noise_sig < 2.0
  AND ipd_frac_multi_peak <= 2
  AND ipd_gof_harmonic_amplitude < 0.1
  AND duplicated_source = FALSE
  AND phot_g_mean_mag < 19.0
  AND (
      bp_rp IS NULL
      OR (
          phot_bp_rp_excess_factor >= (1.0 + 0.015 * bp_rp * bp_rp)
          AND phot_bp_rp_excess_factor <= (1.3 + 0.06 * bp_rp * bp_rp)
      )
  )
  AND 4.740470463533348 * SQRT(pmra * pmra + pmdec * pmdec) / parallax > 450.0
ORDER BY 4.740470463533348 * SQRT(pmra * pmra + pmdec * pmdec) / parallax DESC
""".strip()


def _safe_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        fval = float(val)
    except (TypeError, ValueError):
        return None
    return fval if math.isfinite(fval) else None


def _safe_int(val: Any) -> int | None:
    fval = _safe_float(val)
    if fval is None:
        return None
    return int(round(fval))


def _safe_bool(val: Any) -> bool | None:
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return None
    if isinstance(val, bool):
        return val
    text = str(val).strip().lower()
    if text in {"true", "t", "1", "yes"}:
        return True
    if text in {"false", "f", "0", "no"}:
        return False
    return None


def _gaia_table_fallbacks() -> tuple[str, ...]:
    """Return configured Gaia DR3 TAP fallback mirrors (ARI Heidelberg + VizieR)."""
    return tuple(GAIA_TAP_FALLBACKS)


def _translate_shell_to_vizier_where(where_clause: str) -> str:
    """Translate gaiadr3.gaia_source WHERE predicates to VizieR I/355/gaiadr3 column names."""
    expr = str(where_clause)
    replacements = (
        (r"\bparallax\b", "Plx"),
        (r"\bpm\b", "PM"),
        (r"\bb\b", "GLAT"),
        (r"\bphot_g_mean_mag\b", "Gmag"),
    )
    for pattern, dst in replacements:
        expr = re.sub(pattern, dst, expr)
    return expr


def _query_gaia_vizier_fallback(
    shell: dict[str, str],
    session: requests.Session | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Query Gaia DR3 via VizieR TAP (I/355/gaiadr3) when ESA/ARI TAP endpoints fail."""
    viz_where = _translate_shell_to_vizier_where(shell["where"])
    adql = f"""
    SELECT TOP 1000
        Source AS source_id,
        RA_ICRS AS ra,
        DE_ICRS AS dec,
        GLON AS l,
        GLAT AS b,
        Plx AS parallax,
        e_Plx AS parallax_error,
        RPlx AS parallax_over_error,
        pmRA AS pmra,
        e_pmRA AS pmra_error,
        pmDE AS pmdec,
        e_pmDE AS pmdec_error,
        PM AS pm,
        RUWE AS ruwe,
        Solved AS astrometric_params_solved,
        Nper AS visibility_periods_used,
        MatchObs AS astrometric_matched_transits,
        epsi AS astrometric_excess_noise,
        sepsi AS astrometric_excess_noise_sig,
        IPDfmp AS ipd_frac_multi_peak,
        IPDgofha AS ipd_gof_harmonic_amplitude,
        Dup AS duplicated_source,
        Gmag AS phot_g_mean_mag,
        BPmag AS phot_bp_mean_mag,
        RPmag AS phot_rp_mean_mag,
        "BP-RP" AS bp_rp,
        "E(BP/RP)" AS phot_bp_rp_excess_factor,
        RV AS radial_velocity,
        e_RV AS radial_velocity_error,
        4.740470463533348 * SQRT(pmRA * pmRA + pmDE * pmDE) / Plx AS v_tan_approx
    FROM "I/355/gaiadr3"
    WHERE {viz_where}
      AND RPlx >= 10.0
      AND ABS(GLAT) > 15.0
      AND RUWE < 1.4
      AND Solved IN (31, 95)
      AND Nper >= 12
      AND MatchObs >= 12
      AND epsi < 1.0
      AND sepsi < 2.0
      AND IPDfmp <= 2
      AND IPDgofha < 0.1
      AND Dup = 0
      AND Gmag < 19.0
      AND (
          "BP-RP" IS NULL
          OR (
              "E(BP/RP)" >= (1.0 + 0.015 * "BP-RP" * "BP-RP")
              AND "E(BP/RP)" <= (1.3 + 0.06 * "BP-RP" * "BP-RP")
          )
      )
      AND 4.740470463533348 * SQRT(pmRA * pmRA + pmDE * pmDE) / Plx > 450.0
    ORDER BY 4.740470463533348 * SQRT(pmRA * pmRA + pmDE * pmDE) / Plx DESC
    """.strip()
    df, meta = run_tap_sync(
        adql,
        VIZIER_TAP_SYNC,
        timeout=60.0,
        max_attempts=2,
        session=session,
        return_meta=True,
    )
    meta["name"] = f"gaia_vizier_fallback_{shell['label']}"
    return df, meta


def compute_kinematics(row: dict[str, Any]) -> dict[str, Any]:
    """Compute tangential velocity bounds, absolute G magnitude, and WD locus flag."""
    plx = _safe_float(row.get("parallax"))
    plx_err = _safe_float(row.get("parallax_error"))
    pmra = _safe_float(row.get("pmra"))
    pmdec = _safe_float(row.get("pmdec"))
    g_mag = _safe_float(row.get("phot_g_mean_mag"))
    bp_rp = _safe_float(row.get("bp_rp"))

    if pmra is None or pmdec is None:
        pm_tot = _safe_float(row.get("pm"))
    else:
        pm_tot = math.hypot(pmra, pmdec)

    v_tan = None
    v_tan_low1sig = None
    v_tan_zp = None
    abs_mag_g = None

    if plx is not None and plx > 0.0 and pm_tot is not None:
        v_tan = K_VTAN_KM_S * pm_tot / plx
        if plx_err is not None and plx_err >= 0.0 and (plx + plx_err) > 0.0:
            v_tan_low1sig = K_VTAN_KM_S * pm_tot / (plx + plx_err)
        if (plx + GAIA_ZP_OFFSET_MAS) > 0.0:
            v_tan_zp = K_VTAN_KM_S * pm_tot / (plx + GAIA_ZP_OFFSET_MAS)
        if g_mag is not None:
            abs_mag_g = g_mag + 5.0 * math.log10(plx / 100.0)

    is_wd_locus = False
    if bp_rp is not None and abs_mag_g is not None:
        if -0.6 <= bp_rp <= 0.8 and abs_mag_g > (10.0 + 2.6 * bp_rp):
            is_wd_locus = True

    return {
        "pm_tot_mas_yr": pm_tot,
        "v_tan_km_s": v_tan,
        "v_tan_low1sig_km_s": v_tan_low1sig,
        "v_tan_zp_km_s": v_tan_zp,
        "abs_mag_g": abs_mag_g,
        "is_wd_locus": is_wd_locus,
    }


def passes_riello_excess_filter(bp_rp: float | None, excess_factor: float | None) -> bool:
    """Apply Riello et al. (2021) BP/RP excess factor cut with explicit bp_rp IS NULL guard."""
    if bp_rp is None:
        return True
    if excess_factor is None:
        return False
    lo = 1.0 + 0.015 * (bp_rp * bp_rp)
    hi = 1.3 + 0.06 * (bp_rp * bp_rp)
    return lo <= excess_factor <= hi


def passes_astrometric_sanity(row: dict[str, Any]) -> tuple[bool, list[str], dict[str, Any]]:
    """Enforce all Gaia DR3 astrometric, photometric, and tangential velocity cuts."""
    reasons: list[str] = []
    kin = compute_kinematics(row)

    ra_deg = _safe_float(row.get("ra"))
    dec_deg = _safe_float(row.get("dec"))
    b_deg = _safe_float(row.get("b"))
    l_deg = _safe_float(row.get("l"))
    if (b_deg is None or l_deg is None) and ra_deg is not None and dec_deg is not None:
        l_calc, b_calc = galactic_lb(ra_deg, dec_deg)
        l_deg = l_calc if l_deg is None else l_deg
        b_deg = b_calc if b_deg is None else b_deg

    plx = _safe_float(row.get("parallax"))
    plx_over_err = _safe_float(row.get("parallax_over_error"))
    if plx_over_err is None and plx is not None:
        plx_err = _safe_float(row.get("parallax_error"))
        if plx_err and plx_err > 0.0:
            plx_over_err = plx / plx_err

    ruwe = _safe_float(row.get("ruwe"))
    solved = _safe_int(row.get("astrometric_params_solved"))
    vis_periods = _safe_int(row.get("visibility_periods_used"))
    matched_transits = _safe_int(row.get("astrometric_matched_transits"))
    excess_noise = _safe_float(row.get("astrometric_excess_noise"))
    excess_noise_sig = _safe_float(row.get("astrometric_excess_noise_sig"))
    ipd_multi = _safe_int(row.get("ipd_frac_multi_peak"))
    ipd_harm = _safe_float(row.get("ipd_gof_harmonic_amplitude"))
    dup = _safe_bool(row.get("duplicated_source"))
    g_mag = _safe_float(row.get("phot_g_mean_mag"))
    bp_rp = _safe_float(row.get("bp_rp"))
    bp_rp_excess = _safe_float(row.get("phot_bp_rp_excess_factor"))

    if plx is None or plx <= 0.1:
        reasons.append("parallax_le_0.1")
    if plx_over_err is None or plx_over_err < 10.0:
        reasons.append("parallax_over_error_lt_10")
    if b_deg is None or abs(b_deg) <= 15.0:
        reasons.append("abs_galactic_b_le_15")
    if ruwe is None or ruwe >= 1.4:
        reasons.append("ruwe_ge_1.4")
    if solved not in {31, 95}:
        reasons.append("astrometric_params_solved_invalid")
    if vis_periods is None or vis_periods < 12:
        reasons.append("visibility_periods_lt_12")
    if matched_transits is None or matched_transits < 12:
        reasons.append("matched_transits_lt_12")
    if excess_noise is None or excess_noise >= 1.0:
        reasons.append("excess_noise_ge_1")
    if excess_noise_sig is None or excess_noise_sig >= 2.0:
        reasons.append("excess_noise_sig_ge_2")
    if ipd_multi is None or ipd_multi > 2:
        reasons.append("ipd_frac_multi_peak_gt_2")
    if ipd_harm is None or ipd_harm >= 0.1:
        reasons.append("ipd_gof_harmonic_amplitude_ge_0.1")
    if dup is not False:
        reasons.append("duplicated_source_not_false")
    if g_mag is None or g_mag >= 19.0:
        reasons.append("phot_g_mean_mag_ge_19")
    if not passes_riello_excess_filter(bp_rp, bp_rp_excess):
        reasons.append("riello_bp_rp_excess_fail")

    v_tan = kin["v_tan_km_s"]
    v_tan_low1sig = kin["v_tan_low1sig_km_s"]
    v_tan_zp = kin["v_tan_zp_km_s"]

    if v_tan is None or v_tan <= 450.0:
        reasons.append("v_tan_le_450")
    if v_tan_low1sig is None or v_tan_low1sig <= 400.0:
        reasons.append("v_tan_low1sig_le_400")
    if plx is not None and plx < 0.5 and (v_tan_zp is None or v_tan_zp <= 400.0):
        reasons.append("v_tan_zp_le_400_for_small_parallax")

    enriched = dict(kin)
    enriched["galactic_l_deg"] = l_deg
    enriched["galactic_b_deg"] = b_deg
    enriched["parallax_over_error"] = plx_over_err
    return len(reasons) == 0, reasons, enriched


def compute_v_gal_min(
    ra_deg: float,
    dec_deg: float,
    pmra_mas_yr: float,
    pmdec_mas_yr: float,
    parallax_mas: float,
    radial_velocity_km_s: float | None = None,
) -> dict[str, Any]:
    """Compute Galactocentric minimum speed and velocity tier via astropy Galactocentric."""
    rv_val = _safe_float(radial_velocity_km_s)
    dist_pc = 1000.0 / float(parallax_mas)

    if rv_val is not None:
        vrad_grid = np.array([rv_val], dtype=float)
    else:
        vrad_grid = np.linspace(-1000.0, 1000.0, 201, dtype=float)

    coord = SkyCoord(
        ra=np.full_like(vrad_grid, float(ra_deg)) * u.deg,
        dec=np.full_like(vrad_grid, float(dec_deg)) * u.deg,
        distance=np.full_like(vrad_grid, dist_pc) * u.pc,
        pm_ra_cosdec=np.full_like(vrad_grid, float(pmra_mas_yr)) * u.mas / u.yr,
        pm_dec=np.full_like(vrad_grid, float(pmdec_mas_yr)) * u.mas / u.yr,
        radial_velocity=vrad_grid * u.km / u.s,
        frame="icrs",
    )
    galcen = coord.transform_to(Galactocentric())
    vx = galcen.v_x.to_value(u.km / u.s)
    vy = galcen.v_y.to_value(u.km / u.s)
    vz = galcen.v_z.to_value(u.km / u.s)
    speeds = np.sqrt(vx * vx + vy * vy + vz * vz)

    idx_min = int(np.argmin(speeds))
    v_gal_min = float(speeds[idx_min])
    v_rad_at_min = float(vrad_grid[idx_min])
    velocity_tier = "GALACTIC_ESCAPE_TIER" if v_gal_min > 500.0 else "HIGH_VTAN_HALO_TIER"

    return {
        "v_gal_min_km_s": round(v_gal_min, 2),
        "v_gal_vrad_at_min_km_s": round(v_rad_at_min, 2),
        "velocity_tier": velocity_tier,
        "used_measured_rv": rv_val is not None,
    }


def determine_portal_routing(is_wd_locus: bool) -> tuple[str, str]:
    """Route WD-locus movers to Backyard Worlds WD + Follow-up Dossier; others to Follow-up Dossier."""
    if is_wd_locus:
        return "BACKYARD_WORLDS_WD", "GAIA_SIMBAD_FOLLOWUP_DOSSIER"
    return "GAIA_SIMBAD_FOLLOWUP_DOSSIER", ""


def _angular_sep_arcsec(ra1_deg: float, dec1_deg: float, ra2_deg: float, dec2_deg: float) -> float:
    c1 = SkyCoord(ra=float(ra1_deg) * u.deg, dec=float(dec1_deg) * u.deg, frame="icrs")
    c2 = SkyCoord(ra=float(ra2_deg) * u.deg, dec=float(dec2_deg) * u.deg, frame="icrs")
    return float(c1.separation(c2).arcsec)


def evaluate_simbad_matches(
    *,
    ra_j2016_deg: float,
    dec_j2016_deg: float,
    ra_j2000_deg: float,
    dec_j2000_deg: float,
    pmra_mas_yr: float,
    pmdec_mas_yr: float,
    parallax_mas: float,
    phot_g_mean_mag: float,
    radial_velocity_km_s: float | None = None,
    matches_j2016: Sequence[dict[str, Any]] = (),
    matches_j2000: Sequence[dict[str, Any]] = (),
) -> dict[str, Any]:
    """Evaluate 15" SIMBAD matches at J2016 and J2000, including 5"-15" high-PM epoch-offset checks."""
    combined: list[dict[str, Any]] = []
    seen_keys: set[str] = set()

    for m in [*matches_j2016, *matches_j2000]:
        main_id = str(m.get("main_id", "")).strip()
        m_ra = _safe_float(m.get("ra"))
        m_dec = _safe_float(m.get("dec"))
        if not main_id or m_ra is None or m_dec is None:
            continue
        key = f"{main_id}|{m_ra:.6f}|{m_dec:.6f}"
        if key in seen_keys:
            continue
        seen_keys.add(key)

        sep_2016 = _angular_sep_arcsec(ra_j2016_deg, dec_j2016_deg, m_ra, m_dec)
        sep_2000 = _angular_sep_arcsec(ra_j2000_deg, dec_j2000_deg, m_ra, m_dec)
        min_sep = min(sep_2016, sep_2000)

        entry = dict(m)
        entry["sep_j2016_arcsec"] = round(sep_2016, 3)
        entry["sep_j2000_arcsec"] = round(sep_2000, 3)
        entry["min_sep_arcsec"] = round(min_sep, 3)
        combined.append(entry)

    if not combined:
        return {
            "simbad_status": "NOT_IN_SIMBAD",
            "simbad_main_id": "",
            "simbad_otype": "",
            "simbad_sep_arcsec": "",
            "novelty_status": "NOVEL_CANDIDATE",
            "is_known_hvs_hint": False,
            "matches_evaluated": [],
        }

    combined.sort(key=lambda x: x["min_sep_arcsec"])
    closest = combined[0]
    closest_id = str(closest.get("main_id", "")).strip()
    closest_otype = str(closest.get("otype", "")).strip()
    closest_sep = float(closest["min_sep_arcsec"])

    is_hvs_hint = any(
        "hvs" in str(m.get("main_id", "")).lower() or str(m.get("otype", "")).strip().upper() in {"HVS", "HV*"}
        for m in combined
        if m["min_sep_arcsec"] <= 5.0
    )

    if closest_sep <= 5.0:
        return {
            "simbad_status": "SIMBAD_KNOWN_EXCLUDED",
            "simbad_main_id": closest_id,
            "simbad_otype": closest_otype,
            "simbad_sep_arcsec": round(closest_sep, 3),
            "novelty_status": "KNOWN_EXCLUDED",
            "is_known_hvs_hint": is_hvs_hint,
            "matches_evaluated": combined,
        }

    # Check 5"-15" cone for high-PM star recorded in SIMBAD at an earlier epoch (e.g. J1950-J2020)
    # or matching optical magnitude along the proper-motion trajectory.
    test_epochs = (1950.0, 1975.0, 1983.5, 1991.25, 1995.0, 2000.0, 2010.0, 2015.5, 2020.0)
    traj_coords = [
        propagate_coordinates(
            ra_j2016_deg,
            dec_j2016_deg,
            pmra_mas_yr=pmra_mas_yr,
            pmdec_mas_yr=pmdec_mas_yr,
            parallax_mas=parallax_mas,
            radial_velocity_km_s=radial_velocity_km_s,
            from_epoch=2016.0,
            to_epoch=ep,
        )
        for ep in test_epochs
    ]

    for m in combined:
        if not (5.0 < m["min_sep_arcsec"] <= 15.0):
            continue
        m_ra = float(m["ra"])
        m_dec = float(m["dec"])
        min_traj_sep = min(_angular_sep_arcsec(tra, tdec, m_ra, m_dec) for tra, tdec in traj_coords)

        mag_match = False
        for mag_col in ("mag_g", "mag_v", "mag_r", "G", "V", "R", "mag"):
            m_mag = _safe_float(m.get(mag_col))
            if m_mag is not None and abs(m_mag - phot_g_mean_mag) <= 1.5:
                mag_match = True
                break

        pm_match = False
        m_pmra = _safe_float(m.get("pmra"))
        m_pmdec = _safe_float(m.get("pmdec"))
        if m_pmra is not None and m_pmdec is not None:
            cand_pm = math.hypot(pmra_mas_yr, pmdec_mas_yr)
            sim_pm = math.hypot(m_pmra, m_pmdec)
            if cand_pm > 0 and abs(sim_pm - cand_pm) / cand_pm <= 0.35:
                pm_match = True

        if min_traj_sep <= 3.0 or (pm_match and min_traj_sep <= 5.0) or (mag_match and min_traj_sep <= 4.0):
            hvs_flag = "hvs" in str(m.get("main_id", "")).lower() or str(m.get("otype", "")).strip().upper() in {
                "HVS",
                "HV*",
            }
            return {
                "simbad_status": "SIMBAD_KNOWN_HIGH_PM_EXCLUDED",
                "simbad_main_id": str(m.get("main_id", "")).strip(),
                "simbad_otype": str(m.get("otype", "")).strip(),
                "simbad_sep_arcsec": round(float(m["min_sep_arcsec"]), 3),
                "novelty_status": "KNOWN_EXCLUDED",
                "is_known_hvs_hint": hvs_flag,
                "high_pm_traj_sep_arcsec": round(min_traj_sep, 3),
                "matches_evaluated": combined,
            }

    return {
        "simbad_status": "NOT_IN_SIMBAD",
        "simbad_main_id": closest_id,
        "simbad_otype": closest_otype,
        "simbad_sep_arcsec": round(closest_sep, 3),
        "novelty_status": "NOVEL_CANDIDATE",
        "is_known_hvs_hint": False,
        "matches_evaluated": combined,
    }


def _query_simbad_cone(
    ra_deg: float,
    dec_deg: float,
    radius_arcsec: float = 15.0,
    session: requests.Session | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    radius_deg = float(radius_arcsec) / 3600.0
    adql = (
        "SELECT oid, main_id, otype, ra, dec, pmra, pmdec "
        "FROM basic "
        "WHERE ra IS NOT NULL AND dec IS NOT NULL "
        f"AND 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {radius_deg:.7f}))"
    )
    df, meta = run_tap_sync(
        adql,
        SIMBAD_TAP_SYNC,
        fallback_endpoints=SIMBAD_TAP_FALLBACKS,
        timeout=20.0,
        max_attempts=2,
        session=session,
        return_meta=True,
    )
    records = df.to_dict(orient="records") if not df.empty else []
    return records, meta


def _fetch_vizier_asu_tsv_catalog(
    catalog_id: str,
    session: requests.Session | None = None,
    errors_out: list[str] | None = None,
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Fetch known-HVS catalog coordinates via VizieR CfA ASU-TSV fallback endpoint."""
    import time as _time

    t0 = _time.monotonic()
    params = {
        "-source": catalog_id,
        "-out": "_RAJ2000,_DEJ2000",
        "-out.max": "5000",
    }
    try:
        resp = request_with_retry(
            "GET",
            VIZIER_ASU_TSV_URL,
            params=params,
            timeout=25.0,
            max_attempts=2,
            session=session,
        )
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        if errors_out is not None:
            errors_out.append(f"VizieR CfA ASU-TSV failed for {catalog_id}: {exc}")
        return None, {
            "name": f"vizier_asu_tsv_{catalog_id}",
            "endpoint": VIZIER_ASU_TSV_URL,
            "mode": "asu-tsv",
            "adql_or_params": str(params),
            "rows_returned": 0,
            "elapsed_s": round(_time.monotonic() - t0, 3),
        }

    lines = [ln for ln in (resp.text or "").splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    ras: list[float] = []
    decs: list[float] = []
    if len(lines) >= 4:
        headers = [h.strip() for h in lines[0].split("\t")]
        ra_idx = next((i for i, h in enumerate(headers) if h in {"_RAJ2000", "RAJ2000", "RA_ICRS", "RAdeg", "ra"}), None)
        dec_idx = next((i for i, h in enumerate(headers) if h in {"_DEJ2000", "DEJ2000", "DE_ICRS", "DEdeg", "dec"}), None)
        if ra_idx is not None and dec_idx is not None:
            for ln in lines[1:]:
                if ln.startswith("---") or "deg" in ln[:20].lower():
                    continue
                parts = ln.split("\t")
                if len(parts) <= max(ra_idx, dec_idx):
                    continue
                r_val = _safe_float(parts[ra_idx].strip())
                d_val = _safe_float(parts[dec_idx].strip())
                if r_val is not None and d_val is not None:
                    ras.append(r_val)
                    decs.append(d_val)

    elapsed = round(_time.monotonic() - t0, 3)
    meta = {
        "name": f"vizier_asu_tsv_{catalog_id}",
        "endpoint": VIZIER_ASU_TSV_URL,
        "mode": "asu-tsv",
        "adql_or_params": str(params),
        "rows_returned": len(ras),
        "elapsed_s": elapsed,
    }
    if not ras:
        if errors_out is not None:
            errors_out.append(f"VizieR CfA ASU-TSV returned 0 coordinate rows for {catalog_id}")
        return None, meta
    return {
        "table_name": catalog_id,
        "coords": SkyCoord(ra=np.array(ras, dtype=float) * u.deg, dec=np.array(decs, dtype=float) * u.deg, frame="icrs"),
    }, meta


def _resolve_vizier_hvs_tables(
    session: requests.Session | None = None,
    errors_out: list[str] | None = None,
) -> list[dict[str, str]]:
    """Discover exact VizieR table names and RA/Dec columns for known-HVS catalogs, with ASU-TSV fallback."""
    like_clauses = " OR ".join(f"table_name LIKE '{cat}%'" for cat in KNOWN_HVS_VIZIER_CATALOGS)
    tab_adql = f"SELECT table_name FROM TAP_SCHEMA.tables WHERE ({like_clauses})"

    def _asu_fallback_entries() -> list[dict[str, str]]:
        return [
            {"table_name": cat, "ra_col": "_RAJ2000", "dec_col": "_DEJ2000", "source": "asu_tsv"}
            for cat in KNOWN_HVS_VIZIER_CATALOGS
        ]

    try:
        tdf = run_tap_sync(tab_adql, VIZIER_TAP_SYNC, timeout=20.0, max_attempts=2, session=session)
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        if errors_out is not None:
            errors_out.append(f"VizieR TAP_SCHEMA.tables query failed: {exc}")
        return _asu_fallback_entries()

    if tdf.empty:
        if errors_out is not None:
            errors_out.append("VizieR TAP_SCHEMA.tables returned 0 known-HVS tables; falling back to CfA ASU-TSV")
        return _asu_fallback_entries()

    tnames = [str(v).strip() for v in tdf["table_name"].dropna().tolist() if str(v).strip()]
    if not tnames:
        if errors_out is not None:
            errors_out.append("VizieR TAP_SCHEMA.tables had empty table_name list; falling back to CfA ASU-TSV")
        return _asu_fallback_entries()

    in_list = ", ".join(f"'{t}'" for t in tnames[:25])
    col_adql = f"SELECT table_name, column_name FROM TAP_SCHEMA.columns WHERE table_name IN ({in_list})"
    try:
        df = run_tap_sync(col_adql, VIZIER_TAP_SYNC, timeout=20.0, max_attempts=2, session=session)
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        if errors_out is not None:
            errors_out.append(f"VizieR TAP_SCHEMA.columns query failed: {exc}")
        return _asu_fallback_entries()

    if df.empty:
        if errors_out is not None:
            errors_out.append("VizieR TAP_SCHEMA.columns returned 0 columns; falling back to CfA ASU-TSV")
        return _asu_fallback_entries()

    tables: dict[str, set[str]] = {}
    for _, row in df.iterrows():
        tname = str(row.get("table_name", "")).strip()
        cname = str(row.get("column_name", "")).strip()
        if tname and cname:
            tables.setdefault(tname, set()).add(cname)

    resolved: list[dict[str, str]] = []
    for tname, cols in sorted(tables.items()):
        ra_col = next((c for c in ("RAJ2000", "RA_ICRS", "_RAJ2000", "RAdeg", "ra") if c in cols), None)
        dec_col = next((c for c in ("DEJ2000", "DE_ICRS", "_DEJ2000", "DEdeg", "dec") if c in cols), None)
        if ra_col and dec_col:
            resolved.append({"table_name": tname, "ra_col": ra_col, "dec_col": dec_col, "source": "tap"})

    if not resolved:
        if errors_out is not None:
            errors_out.append("VizieR TAP schema had no RA/Dec columns for known-HVS tables; falling back to CfA ASU-TSV")
        return _asu_fallback_entries()
    return resolved


def _parallel_query_simbad_candidates(
    eval_rows: Sequence[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]],
    j2000_coords: Sequence[tuple[float, float]],
    radius_arcsec: float = 15.0,
    max_workers: int = 4,
) -> tuple[dict[str, tuple[list[dict[str, Any]], list[dict[str, Any]]]], list[dict[str, Any]], list[str]]:
    """Query indexed single-cone SIMBAD TAP across J2016 and J2000 positions concurrently."""
    thread_local = threading.local()

    def _get_thread_session() -> requests.Session:
        sess = getattr(thread_local, "session", None)
        if sess is None:
            sess = create_session()
            thread_local.session = sess
        return sess

    def _worker(source_id: str, ra16: float, dec16: float, ra00: float, dec00: float) -> dict[str, Any]:
        sess = _get_thread_session()
        m16, meta16 = _query_simbad_cone(ra16, dec16, radius_arcsec=radius_arcsec, session=sess)
        meta16["name"] = f"simbad_j2016_{source_id}"
        m00, meta00 = _query_simbad_cone(ra00, dec00, radius_arcsec=radius_arcsec, session=sess)
        meta00["name"] = f"simbad_j2000_{source_id}"
        return {"source_id": source_id, "m16": m16, "m00": m00, "metas": [meta16, meta00]}

    results_by_sid: dict[str, tuple[list[dict[str, Any]], list[dict[str, Any]]]] = {}
    metas: list[dict[str, Any]] = []
    errors: list[str] = []

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {}
        for (row, _, _), (ra00, dec00) in zip(eval_rows, j2000_coords):
            sid = str(row["source_id"]).strip()
            fut = pool.submit(_worker, sid, float(row["ra"]), float(row["dec"]), ra00, dec00)
            futures[fut] = sid

        done_count = 0
        for fut in as_completed(futures):
            sid = futures[fut]
            done_count += 1
            try:
                res = fut.result()
                results_by_sid[sid] = (res["m16"], res["m00"])
                metas.extend(res["metas"])
            except SandboxNetworkBlockedError:
                raise
            except Exception as exc:
                errors.append(f"HVS_GaiaDR3_{sid}: SIMBAD query error: {exc}")
            if done_count % 25 == 0 or done_count == len(futures):
                print(f"[hypervelocity] SIMBAD cross-matched {done_count}/{len(futures)} candidates...", flush=True)

    return results_by_sid, metas, errors


def _fetch_vizier_hvs_catalog_entries(
    vizier_tables: Sequence[dict[str, str]],
    session: requests.Session | None = None,
    errors_out: list[str] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Download known-HVS catalog coordinates once for fast local SkyCoord cross-matching."""
    entries: list[dict[str, Any]] = []
    metas: list[dict[str, Any]] = []
    asu_tried: set[str] = set()

    for entry in vizier_tables:
        tname = entry["table_name"]
        ra_col = entry["ra_col"]
        dec_col = entry["dec_col"]
        source = entry.get("source", "tap")

        if source == "asu_tsv":
            if tname in asu_tried:
                continue
            asu_tried.add(tname)
            cat_entry, meta = _fetch_vizier_asu_tsv_catalog(tname, session=session, errors_out=errors_out)
            metas.append(meta)
            if cat_entry is not None:
                entries.append(cat_entry)
            continue

        adql = f'SELECT TOP 5000 "{ra_col}" AS ra_cat, "{dec_col}" AS dec_cat FROM "{tname}"'
        try:
            df, meta = run_tap_sync(adql, VIZIER_TAP_SYNC, timeout=25.0, max_attempts=2, session=session, return_meta=True)
            meta["name"] = f"vizier_hvs_catalog_{tname}"
            metas.append(meta)
            if not df.empty:
                ras = pd.to_numeric(df["ra_cat"], errors="coerce")
                decs = pd.to_numeric(df["dec_cat"], errors="coerce")
                mask = ras.notna() & decs.notna()
                if mask.any():
                    entries.append(
                        {
                            "table_name": tname,
                            "coords": SkyCoord(
                                ra=ras[mask].to_numpy(dtype=float) * u.deg,
                                dec=decs[mask].to_numpy(dtype=float) * u.deg,
                                frame="icrs",
                            ),
                        }
                    )
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            if errors_out is not None:
                errors_out.append(f"VizieR TAP catalog fetch failed for {tname}: {exc}")
            base_cat = "/".join(tname.split("/")[:3])
            if base_cat not in asu_tried:
                asu_tried.add(base_cat)
                cat_entry, asu_meta = _fetch_vizier_asu_tsv_catalog(base_cat, session=session, errors_out=errors_out)
                metas.append(asu_meta)
                if cat_entry is not None:
                    entries.append(cat_entry)
    return entries, metas


def _match_vizier_hvs_local(
    ra_deg: float,
    dec_deg: float,
    catalog_entries: Sequence[dict[str, Any]],
    radius_arcsec: float = 10.0,
) -> str:
    if not catalog_entries:
        return ""
    target = SkyCoord(ra=float(ra_deg) * u.deg, dec=float(dec_deg) * u.deg, frame="icrs")
    hits: list[str] = []
    for item in catalog_entries:
        seps = target.separation(item["coords"]).arcsec
        if float(np.min(seps)) <= radius_arcsec:
            hits.append(item["table_name"])
    return ";".join(hits)


def _query_vizier_hvs_cone(
    ra_deg: float,
    dec_deg: float,
    vizier_tables: Sequence[dict[str, str]],
    radius_arcsec: float = 10.0,
    session: requests.Session | None = None,
) -> tuple[str, list[dict[str, Any]]]:
    """Cross-match target coordinates against resolved VizieR known-HVS tables."""
    radius_deg = float(radius_arcsec) / 3600.0
    hits: list[str] = []
    metas: list[dict[str, Any]] = []
    for entry in vizier_tables:
        tname = entry["table_name"]
        ra_col = entry["ra_col"]
        dec_col = entry["dec_col"]
        adql = (
            f'SELECT TOP 5 * FROM "{tname}" '
            f'WHERE 1 = CONTAINS(POINT(\'ICRS\', "{ra_col}", "{dec_col}"), '
            f"CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {radius_deg:.7f}))"
        )
        try:
            df, meta = run_tap_sync(adql, VIZIER_TAP_SYNC, timeout=45.0, session=session, return_meta=True)
            meta["name"] = f"vizier_hvs_{tname}"
            metas.append(meta)
            if not df.empty:
                hits.append(tname)
        except SandboxNetworkBlockedError:
            raise
        except Exception:
            continue
    return ";".join(hits), metas


def _query_gaia_neighbors(
    source_id: str,
    ra_deg: float,
    dec_deg: float,
    session: requests.Session | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Query Gaia DR3 for neighbors within 10\" and bright G<11 stars within 90\"."""
    r90_deg = 90.0 / 3600.0
    r10_deg = 10.0 / 3600.0
    adql = (
        "SELECT source_id, ra, dec, phot_g_mean_mag, pmra, pmdec, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_deg:.8f}, {dec_deg:.8f})) * 3600.0 AS sep_arcsec "
        "FROM gaiadr3.gaia_source "
        f"WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.8f}, {dec_deg:.8f}, {r90_deg:.7f})) "
        f"AND source_id != {source_id} "
        "AND ("
        f"CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.8f}, {dec_deg:.8f}, {r10_deg:.7f})) = 1 "
        "OR phot_g_mean_mag < 11.0"
        ")"
    )
    df, meta = run_tap_sync(
        adql,
        GAIA_TAP_SYNC,
        fallback_endpoints=_gaia_table_fallbacks(),
        timeout=30.0,
        max_attempts=2,
        session=session,
        return_meta=True,
    )
    neighbors: list[dict[str, Any]] = []
    if not df.empty:
        for _, row in df.iterrows():
            n_ra = _safe_float(row.get("ra"))
            n_dec = _safe_float(row.get("dec"))
            sep = _safe_float(row.get("sep_arcsec"))
            if sep is None and n_ra is not None and n_dec is not None:
                sep = _angular_sep_arcsec(ra_deg, dec_deg, n_ra, n_dec)
            if sep is None:
                continue
            neighbors.append(
                {
                    "source_id": str(row.get("source_id", "")),
                    "ra": n_ra,
                    "dec": n_dec,
                    "sep_arcsec": float(sep),
                    "phot_g_mean_mag": _safe_float(row.get("phot_g_mean_mag")),
                    "pmra": _safe_float(row.get("pmra")),
                    "pmdec": _safe_float(row.get("pmdec")),
                }
            )
    neighbors.sort(key=lambda x: x["sep_arcsec"])
    return neighbors, meta


def _orient_fits_north_up_east_right(
    data2d: np.ndarray,
    header: Any,
    ra0_deg: float,
    dec0_deg: float,
    pixscale_arcsec: float,
) -> tuple[np.ndarray, Callable[[float, float], tuple[float, float]]]:
    """Re-orient a 2D FITS cutout so +x is +Delta RA (East right) and +y is +Delta Dec (North up).

    Returns the oriented array and a mapper world_to_plot_arcsec(ra_deg, dec_deg) -> (dx, dy).
    """
    arr = np.asarray(data2d, dtype=float)
    h, w = arr.shape
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0

    try:
        wcs = WCS(header, naxis=2)
        if wcs.has_celestial:
            cos_dec = max(0.05, math.cos(math.radians(dec0_deg)))
            x0, y0 = wcs.world_to_pixel_values(ra0_deg, dec0_deg)
            xe, ye = wcs.world_to_pixel_values(ra0_deg + (1.0 / 3600.0) / cos_dec, dec0_deg)
            xn, yn = wcs.world_to_pixel_values(ra0_deg, dec0_deg + (1.0 / 3600.0))
            flip_x = bool(xe < x0)
            flip_y = bool(yn < y0)
            if flip_x:
                arr = arr[:, ::-1]
            if flip_y:
                arr = arr[::-1, :]

            def _mapper(ra_val: float, dec_val: float) -> tuple[float, float]:
                px, py = wcs.world_to_pixel_values(float(ra_val), float(dec_val))
                if flip_x:
                    px = (w - 1.0) - float(px)
                if flip_y:
                    py = (h - 1.0) - float(py)
                return (float(px) - cx) * pixscale_arcsec, (float(py) - cy) * pixscale_arcsec

            return arr, _mapper
    except Exception:
        pass

    cos_dec = max(0.05, math.cos(math.radians(dec0_deg)))

    def _tangent_mapper(ra_val: float, dec_val: float) -> tuple[float, float]:
        dra = ((float(ra_val) - ra0_deg + 180.0) % 360.0 - 180.0) * cos_dec * 3600.0
        ddec = (float(dec_val) - dec0_deg) * 3600.0
        return dra, ddec

    return arr, _tangent_mapper


def _measure_point_snr_at_offset(
    image2d: np.ndarray,
    pixscale_arcsec: float,
    dx_arcsec: float,
    dy_arcsec: float,
    search_radius_arcsec: float = 3.5,
) -> float:
    """Measure peak detection S/N near predicted (dx_arcsec, dy_arcsec) offset."""
    arr = np.asarray(image2d, dtype=float)
    finite = np.isfinite(arr)
    if not np.any(finite):
        return 0.0
    _, sky_med, sky_std = sigma_clipped_stats(arr[finite], sigma=3.0, maxiters=5)
    if not math.isfinite(sky_std) or sky_std <= 0.0:
        mad = float(np.median(np.abs(arr[finite] - sky_med)))
        sky_std = max(1.4826 * mad, 1e-9)

    h, w = arr.shape
    cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
    yy, xx = np.indices((h, w), dtype=float)
    x_arc = (xx - cx) * float(pixscale_arcsec)
    y_arc = (yy - cy) * float(pixscale_arcsec)
    dist = np.hypot(x_arc - dx_arcsec, y_arc - dy_arcsec)
    aperture = finite & (dist <= search_radius_arcsec)
    if not np.any(aperture):
        return 0.0
    peak = float(np.max(arr[aperture] - sky_med))
    return peak / sky_std


def _check_ls_maskbits(maskbits: int | np.ndarray | None) -> bool:
    """Return True if LS-DR10 maskbits indicate SATUR/ALLMASK in g/r/z (bits 1,2,3,5,6,7)."""
    if maskbits is None:
        return False
    # Legacy Survey DR10 maskbits: SATUR_G(1)=2, SATUR_R(2)=4, SATUR_Z(3)=8, ALLMASK_G(5)=32, ALLMASK_R(6)=64, ALLMASK_Z(7)=128
    bad_mask = (1 << 1) | (1 << 2) | (1 << 3) | (1 << 5) | (1 << 6) | (1 << 7)
    arr = np.asarray(maskbits, dtype=np.int64)
    return bool(np.any((arr & bad_mask) != 0))


def _has_ls_core_saturation(
    ls_data: np.ndarray,
    pixscale_arcsec: float = 0.262,
    maskbits: int | np.ndarray | None = None,
) -> bool:
    """Detect DECam/BASS core saturation masks (zero/NaN holes, flat plateaus, radial craters) across grz bands."""
    from scipy import ndimage

    if _check_ls_maskbits(maskbits):
        return True

    arr = np.asarray(ls_data, dtype=float)
    bands_2d = [arr[i] for i in range(arr.shape[0])] if arr.ndim == 3 and arr.shape[0] <= 4 else [arr]
    for b_img in bands_2d:
        finite = np.isfinite(b_img)
        if not np.any(finite):
            return True
        h, w = b_img.shape
        cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
        yy, xx = np.indices((h, w), dtype=float)
        dx_a = (xx - cx) * pixscale_arcsec
        dy_a = (yy - cy) * pixscale_arcsec
        r_arcsec = np.hypot(dx_a, dy_a)

        outer = finite & (r_arcsec >= 6.0)
        if np.sum(outer) < 25:
            outer = finite
        _, sky_med, sky_std = sigma_clipped_stats(b_img[outer], sigma=3.0, maxiters=5)
        if not math.isfinite(sky_std) or sky_std <= 0.0:
            sky_std = 1e-6

        inner = r_arcsec <= 2.5
        if np.any(inner):
            filled = np.where(finite, b_img - sky_med, -np.inf)
            local_max = ndimage.maximum_filter(filled, size=3)
            sat_hole = inner & ((~finite) | ((b_img <= 0.0) & (local_max > 25.0 * sky_std)))
            if np.any(sat_hole):
                return True

        # Check flat-topped clipped peak >= 4 contiguous pixels or radial saturation crater in r <= 3.5"
        core = finite & (r_arcsec <= 3.5)
        if np.any(core):
            sub_vals = b_img[core] - sky_med
            peak_val = float(np.max(sub_vals))
            if peak_val > 10.0 * sky_std:
                tol = max(1e-5 * abs(peak_val), 1e-6)
                at_peak = core & (np.abs((b_img - sky_med) - peak_val) <= tol)
                labeled, n_comp = ndimage.label(at_peak, structure=np.ones((3, 3)))
                if n_comp > 0:
                    counts = np.bincount(labeled.ravel())[1:]
                    if counts.size and int(np.max(counts)) >= 4:
                        return True

            # Check non-monotonic radial crater along octant sectors inside r <= 3.5"
            ang = np.arctan2(dy_a, dx_a)
            ys_c, xs_c = np.where(finite & (r_arcsec >= 0.3) & (r_arcsec <= 2.5))
            for iy, ix in zip(ys_c, xs_c):
                val_in = float(b_img[iy, ix] - sky_med)
                r_in = float(r_arcsec[iy, ix])
                dang = np.abs((ang - ang[iy, ix] + math.pi) % (2.0 * math.pi) - math.pi)
                out_mask = finite & (r_arcsec > r_in + 0.35) & (r_arcsec <= 3.5) & (dang < 0.45)
                if np.any(out_mask):
                    out_max = float(np.max(b_img[out_mask] - sky_med))
                    if out_max > 25.0 * sky_std and (out_max - val_in) > 15.0 * sky_std:
                        return True
    return False


def _has_jpeg_core_saturation(rgb_data: np.ndarray, pixscale_arcsec: float = 0.262) -> bool:
    """Detect blocky purple/blue interpolation masks, clipped plateaus, or radial craters in RGB JPEG cores (r < 3.5\")."""
    from scipy import ndimage

    arr = np.asarray(rgb_data, dtype=float)
    if arr.ndim != 3 or arr.shape[2] < 3:
        return False
    h, w, _ = arr.shape
    cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
    yy, xx = np.indices((h, w), dtype=float)
    dx_a = (xx - cx) * float(pixscale_arcsec)
    dy_a = (yy - cy) * float(pixscale_arcsec)
    r_arcsec = np.hypot(dx_a, dy_a)

    core = r_arcsec < 3.5
    if not np.any(core):
        return False

    R, G, B = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # 1. Non-monotonic radial saturation crater / bleed trench inside r < 3.5"
    ang = np.arctan2(dy_a, dx_a)
    ys_c, xs_c = np.where((r_arcsec >= 0.3) & (r_arcsec <= 2.8))
    for ch in (R, G, B):
        for iy, ix in zip(ys_c, xs_c):
            r_in = float(r_arcsec[iy, ix])
            val_in = float(ch[iy, ix])
            dang = np.abs((ang - ang[iy, ix] + math.pi) % (2.0 * math.pi) - math.pi)
            out_mask = (r_arcsec > r_in + 0.25) & (r_arcsec <= 3.5) & (dang < 0.45)
            if np.any(out_mask):
                out_max = float(np.max(ch[out_mask]))
                if out_max >= 100.0 and (out_max - val_in) >= 55.0:
                    return True

    # 2. Purple/blue interpolation block (R>180, B>180, G<150 or B-G>35) with sharp block step or flat mask
    purple_mask = core & (
        ((R > 180.0) & (B > 180.0) & (G < 150.0))
        | ((B - G > 35.0) & (B > 160.0))
    )
    if int(np.sum(purple_mask)) >= 4:
        # Compute vertical & horizontal channel step gradients to separate blocky masks from smooth hot stars
        grad_y = np.zeros_like(G)
        grad_x = np.zeros_like(G)
        grad_y[1:, :] = np.maximum(np.abs(np.diff(G, axis=0)), np.abs(np.diff(R, axis=0)))
        grad_x[:, 1:] = np.maximum(np.abs(np.diff(G, axis=1)), np.abs(np.diff(R, axis=1)))
        sharp_purple = purple_mask & ((grad_y >= 30.0) | (grad_x >= 30.0))
        # Also detect flat uniform purple interpolation blocks (R>180 & B>180 & G<150 with zero local texture)
        strict_purple = core & (R > 180.0) & (B > 180.0) & (G < 150.0)
        flat_purple = False
        if int(np.sum(strict_purple)) >= 4:
            labeled_p, n_p = ndimage.label(strict_purple, structure=np.ones((3, 3)))
            if n_p > 0:
                counts_p = np.bincount(labeled_p.ravel())[1:]
                if counts_p.size and int(np.max(counts_p)) >= 4:
                    # Check if block is sharply flat (std < 3.0) or has sharp edge step
                    top_lbl = int(np.argmax(counts_p)) + 1
                    blk = labeled_p == top_lbl
                    if float(np.std(G[blk])) < 3.0 or int(np.sum(sharp_purple)) >= 2:
                        flat_purple = True
        if flat_purple or int(np.sum(sharp_purple)) >= 4:
            return True

    # 3. Large clipped white core plateau (all channels >= 252 across >= 36 contiguous pixels)
    clipped = core & (R >= 252.0) & (G >= 252.0) & (B >= 252.0)
    if int(np.sum(clipped)) >= 36:
        labeled_c, n_c = ndimage.label(clipped, structure=np.ones((3, 3)))
        if n_c > 0:
            counts_c = np.bincount(labeled_c.ravel())[1:]
            if counts_c.size and int(np.max(counts_c)) >= 36:
                return True

    return False


def _extract_r_band_2d(data: np.ndarray, bands: str = "grz") -> np.ndarray:
    arr = np.asarray(data, dtype=float)
    if arr.ndim == 2:
        return arr
    if arr.ndim == 3:
        if arr.shape[0] <= 4 and arr.shape[1] > 4 and arr.shape[2] > 4:
            idx = bands.find("r") if "r" in bands and bands.find("r") < arr.shape[0] else min(1, arr.shape[0] - 1)
            return arr[idx]
        idx = bands.find("r") if "r" in bands and bands.find("r") < arr.shape[2] else min(1, arr.shape[2] - 1)
        return arr[:, :, idx]
    raise ValueError(f"Unexpected FITS cube shape: {arr.shape}")


def _fetch_and_vet_cutouts(
    candidate_id: str,
    row: dict[str, Any],
    kin: dict[str, Any],
    vgal_info: dict[str, Any],
    gaia_neighbors: list[dict[str, Any]],
    cutouts_dir: Path,
    session: requests.Session | None = None,
) -> dict[str, Any]:
    """Download early DSS2 Red FITS + recent LS-DR10/PS1 cutouts, run rubric, and plot 3-panel PNG."""
    ra_j2016 = float(row["ra"])
    dec_j2016 = float(row["dec"])
    pmra = float(row["pmra"])
    pmdec = float(row["pmdec"])
    plx = float(row["parallax"])
    rv = _safe_float(row.get("radial_velocity"))

    # 1. Early-epoch DSS2 Red FITS (SkyView)
    pm_tot_est = math.hypot(pmra, pmdec)
    est_motion_arcsec = (pm_tot_est / 1000.0) * 30.0
    dss2_size_arcmin = min(4.0, max(1.5, (2.0 * est_motion_arcsec + 35.0) / 60.0))
    dss2_pixels = int(round(dss2_size_arcmin * 60.0))
    dss2 = fetch_dss2_fits(
        ra_j2016,
        dec_j2016,
        size_arcmin=dss2_size_arcmin,
        pixels=dss2_pixels,
        survey="DSS2 Red",
        session=session,
    )
    dss2_epoch = float(dss2["epoch_year"])
    dss2_epoch_src = str(dss2["epoch_source"])
    dss2_pixscale = float(dss2["pixscale"])
    dss2_arr, dss2_mapper = _orient_fits_north_up_east_right(
        dss2["data"], dss2["header"], ra_j2016, dec_j2016, dss2_pixscale
    )
    ra_dss2, dec_dss2 = propagate_coordinates(
        ra_j2016,
        dec_j2016,
        pmra_mas_yr=pmra,
        pmdec_mas_yr=pmdec,
        parallax_mas=plx,
        radial_velocity_km_s=rv,
        from_epoch=2016.0,
        to_epoch=dss2_epoch,
    )
    dx_dss2, dy_dss2 = dss2_mapper(ra_dss2, dec_dss2)
    predicted_offset_arcsec = math.hypot(dx_dss2, dy_dss2)
    dss2_snr = _measure_point_snr_at_offset(dss2_arr, dss2_pixscale, dx_dss2, dy_dss2, search_radius_arcsec=4.0)

    # 2. Recent-epoch cutout: LS-DR10 primary, Pan-STARRS PS1 fallback
    recent_survey = "LS-DR10"
    recent_epoch = 2019.0
    recent_pixscale = 0.262
    recent_r_2d: np.ndarray | None = None
    recent_header: Any = None
    color_rgb: np.ndarray | None = None
    color_pixscale = 0.262

    try:
        ls_fits = fetch_legacysurvey_fits(
            ra_j2016,
            dec_j2016,
            layer="ls-dr10",
            size=96,
            pixscale=0.262,
            bands="grz",
            session=session,
        )
        ls_arr = np.asarray(ls_fits["data"], dtype=float)
        r_candidate = _extract_r_band_2d(ls_arr, bands="grz")
        ls_bands_2d = [ls_arr[i] for i in range(ls_arr.shape[0])] if ls_arr.ndim == 3 and ls_arr.shape[0] <= 4 else [ls_arr]
        fits_sat_ok = all(
            evaluate_cutout_rubric(b_plane, pixscale_arcsec=0.262, mode="point_source", nearby_sources=[])[
                "checks"
            ]["saturation_check"]["pass"]
            for b_plane in ls_bands_2d
        )
        maskbits_val = ls_fits.get("header", {}).get("MASKBITS") if hasattr(ls_fits.get("header", {}), "get") else None
        if (
            np.sum(np.isfinite(r_candidate)) > 0.5 * r_candidate.size
            and float(np.nanstd(r_candidate)) > 0.0
            and fits_sat_ok
            and not _has_ls_core_saturation(ls_arr, pixscale_arcsec=0.262, maskbits=maskbits_val)
        ):
            try:
                ls_jpg = fetch_legacysurvey_jpeg(
                    ra_j2016,
                    dec_j2016,
                    layer="ls-dr10",
                    size=96,
                    pixscale=0.262,
                    session=session,
                )
                # Standard JPEG is North-up, East-left; orient to North-up, East-right for origin='lower'
                ls_color = np.asarray(ls_jpg["image"])[::-1, ::-1, :]
            except Exception:
                ls_color = None

            if ls_color is not None and _has_jpeg_core_saturation(ls_color, pixscale_arcsec=0.262):
                recent_r_2d = None
                color_rgb = None
            else:
                recent_r_2d = r_candidate
                recent_header = ls_fits["header"]
                ls_ep, _ = extract_fits_epoch(ls_fits["header"], fallback_epoch=2019.0)
                recent_epoch = float(ls_ep)
                color_rgb = ls_color
                color_pixscale = 0.262
    except SandboxNetworkBlockedError:
        raise
    except Exception:
        recent_r_2d = None

    if recent_r_2d is None:
        if dec_j2016 <= -30.0:
            raise RuntimeError(f"LS-DR10 saturated/unavailable and outside PS1 footprint (dec={dec_j2016:.4f} <= -30)")
        ps1_fits = fetch_ps1_cutout(
            ra_j2016,
            dec_j2016,
            filters="r",
            size_px=96,
            output_format="fits",
            session=session,
        )
        recent_survey = "PS1"
        recent_pixscale = float(ps1_fits["pixscale"])
        recent_r_2d = _extract_r_band_2d(ps1_fits["data"], bands="r")
        recent_header = ps1_fits["header"]
        recent_epoch = float(ps1_fits.get("epoch_year", 2012.0))
        try:
            ps1_jpg = fetch_ps1_cutout(
                ra_j2016,
                dec_j2016,
                filters="gri",
                size_px=96,
                output_format="jpeg",
                session=session,
            )
            color_rgb = np.asarray(ps1_jpg["image"])[::-1, ::-1, :]
            color_pixscale = float(ps1_jpg["pixscale"])
        except Exception:
            color_rgb = None

    recent_arr, recent_mapper = _orient_fits_north_up_east_right(
        recent_r_2d, recent_header, ra_j2016, dec_j2016, recent_pixscale
    )
    dx_j2016, dy_j2016 = recent_mapper(ra_j2016, dec_j2016)
    ra_recent, dec_recent = propagate_coordinates(
        ra_j2016,
        dec_j2016,
        pmra_mas_yr=pmra,
        pmdec_mas_yr=pmdec,
        parallax_mas=plx,
        radial_velocity_km_s=rv,
        from_epoch=2016.0,
        to_epoch=recent_epoch,
    )
    dx_recent, dy_recent = recent_mapper(ra_recent, dec_recent)

    # 3. Objective pixel-level artifact rubric on recent-epoch point source + DSS2 sanity
    recent_rubric = evaluate_cutout_rubric(
        recent_arr,
        pixscale_arcsec=recent_pixscale,
        mode="point_source",
        nearby_sources=gaia_neighbors,
        psf_fwhm_arcsec=1.3,
    )
    dss2_rubric = evaluate_cutout_rubric(
        dss2_arr,
        pixscale_arcsec=dss2_pixscale,
        mode="point_source",
        nearby_sources=[],
        psf_fwhm_arcsec=2.5,
    )

    dss2_clean = (
        bool(dss2_rubric["checks"]["saturation_check"]["pass"])
        and bool(dss2_rubric["checks"]["diffraction_spike_check"]["pass"])
    )
    # Require clean recent-epoch point-source rubric, artifact-free DSS2, and visible source at DSS2 epoch
    rubric_pass = bool(recent_rubric["pass"]) and dss2_clean and (dss2_snr >= 2.0)

    notes_parts = [f"recent({recent_survey}): {recent_rubric['notes']}"]
    if not dss2_clean:
        notes_parts.append(f"dss2_artifact({dss2_rubric['notes']})")
    if dss2_snr < 2.0:
        notes_parts.append(f"dss2_low_snr({dss2_snr:.2f})")
    rubric_notes = "; ".join(notes_parts)

    # 4. Crop DSS2 to cover both J2016 center and early-epoch star position
    half_fov_arcsec = max(15.0, predicted_offset_arcsec + 10.0)
    crop_half_px = max(12, int(round(half_fov_arcsec / dss2_pixscale)))
    dh, dw = dss2_arr.shape
    cy_d, cx_d = dh // 2, dw // 2
    y0_d, y1_d = max(0, cy_d - crop_half_px), min(dh, cy_d + crop_half_px + 1)
    x0_d, x1_d = max(0, cx_d - crop_half_px), min(dw, cx_d + crop_half_px + 1)
    dss2_crop = dss2_arr[y0_d:y1_d, x0_d:x1_d]

    arrow_vx = dx_recent - dx_dss2
    arrow_vy = dy_recent - dy_dss2

    rh, rw = recent_arr.shape
    recent_half_fov = 0.48 * min(rh, rw) * recent_pixscale
    dss2_in_recent_fov = (abs(dx_dss2) <= recent_half_fov) and (abs(dy_dss2) <= recent_half_fov)
    recent_crosshairs = [
        {"dx_arcsec": dx_j2016, "dy_arcsec": dy_j2016, "color": "lime", "marker": "+", "label": "Gaia J2016"},
    ]
    recent_arrows: list[dict[str, Any]] = []
    if dss2_in_recent_fov:
        recent_crosshairs.append(
            {"dx_arcsec": dx_dss2, "dy_arcsec": dy_dss2, "color": "cyan", "marker": "x", "size": 8, "label": f"DSS2 {dss2_epoch:.1f}"}
        )
        recent_arrows.append(
            {"dx_arcsec": dx_dss2, "dy_arcsec": dy_dss2, "vx_arcsec": arrow_vx, "vy_arcsec": arrow_vy, "color": "red"}
        )

    metrics_text = (
        f"v_tan = {kin['v_tan_km_s']:.1f} km/s\n"
        f"v_tan_low1s = {kin['v_tan_low1sig_km_s']:.1f} km/s\n"
        f"v_tan_zp = {kin['v_tan_zp_km_s']:.1f} km/s\n"
        f"v_gal_min = {vgal_info['v_gal_min_km_s']:.1f} km/s\n"
        f"Tier: {vgal_info['velocity_tier']}\n"
        f"RUWE = {float(row['ruwe']):.3f} | plx/err = {float(row['parallax_over_error']):.1f}"
    )

    panel3_data = color_rgb if color_rgb is not None else recent_arr
    panel3_title = f"Zoomed {recent_survey} Color" if color_rgb is not None else f"Zoomed {recent_survey} r (log)"
    panel3_pix = color_pixscale if color_rgb is not None else recent_pixscale

    panels = [
        {
            "title": f"Early: DSS2 Red ({dss2_epoch:.1f})",
            "data": dss2_crop,
            "pixscale_arcsec": dss2_pixscale,
            "stretch": "asinh",
            "cmap": "gray_r",
            "crosshairs": [
                {"dx_arcsec": dx_dss2, "dy_arcsec": dy_dss2, "color": "lime", "marker": "+", "label": f"Pred {dss2_epoch:.1f}"},
                {"dx_arcsec": 0.0, "dy_arcsec": 0.0, "color": "cyan", "marker": "x", "size": 8, "label": "J2016"},
            ],
            "arrows": [{"dx_arcsec": dx_dss2, "dy_arcsec": dy_dss2, "vx_arcsec": arrow_vx, "vy_arcsec": arrow_vy, "color": "red"}],
        },
        {
            "title": f"Recent: {recent_survey} r ({recent_epoch:.1f})",
            "data": recent_arr,
            "pixscale_arcsec": recent_pixscale,
            "stretch": "asinh",
            "cmap": "gray_r",
            "crosshairs": recent_crosshairs,
            "circles": [{"dx_arcsec": 0.0, "dy_arcsec": 0.0, "radius_arcsec": 4.0, "color": "orange", "label": "4\" neighbor veto"}],
            "arrows": recent_arrows,
        },
        {
            "title": panel3_title,
            "data": panel3_data,
            "pixscale_arcsec": panel3_pix,
            "stretch": "log",
            "cmap": "magma",
            "crosshairs": [
                {"dx_arcsec": dx_j2016, "dy_arcsec": dy_j2016, "color": "lime", "marker": "+"},
            ],
            "metrics_box": metrics_text,
        },
    ]

    out_png = cutouts_dir / f"{candidate_id}.png"
    plot_multipanel_cutout(
        panels,
        out_png,
        title=f"{candidate_id} | G={float(row['phot_g_mean_mag']):.2f} | pm={kin['pm_tot_mas_yr']:.1f} mas/yr",
    )

    return {
        "cutout_png_path": str(out_png),
        "artifact_rubric_pass": bool(rubric_pass),
        "artifact_rubric_notes": rubric_notes,
        "recent_rubric": recent_rubric,
        "dss2_rubric": dss2_rubric,
        "dss2_epoch_year": round(dss2_epoch, 3),
        "dss2_epoch_source": dss2_epoch_src,
        "recent_epoch_survey": recent_survey,
        "recent_epoch_year": round(recent_epoch, 3),
        "epoch_baseline_yr": round(recent_epoch - dss2_epoch, 3),
        "predicted_dss2_offset_arcsec": round(predicted_offset_arcsec, 3),
        "dss2_detected_snr": round(dss2_snr, 2),
    }


def _build_candidate_record(
    *,
    row: dict[str, Any],
    kin: dict[str, Any],
    vgal_info: dict[str, Any],
    simbad_info: dict[str, Any],
    vizier_match: str,
    nearest_nb_arcsec: float | str,
    cutout_info: dict[str, Any],
    vetting_status: str,
    novelty_status: str,
) -> CandidateRecord:
    source_id = str(row["source_id"]).strip()
    candidate_id = f"HVS_GaiaDR3_{source_id}"
    ra_deg = float(row["ra"])
    dec_deg = float(row["dec"])
    pmra = float(row["pmra"])
    pmdec = float(row["pmdec"])
    plx = float(row["parallax"])
    rv = _safe_float(row.get("radial_velocity"))

    target_portal, secondary_portals = determine_portal_routing(bool(kin["is_wd_locus"]))

    extra_fields = {
        "source_id": source_id,
        "parallax_mas": round(plx, 5),
        "parallax_error_mas": round(float(row["parallax_error"]), 5),
        "parallax_over_error": round(float(kin["parallax_over_error"]), 2),
        "pmra_mas_yr": round(pmra, 4),
        "pmra_error_mas_yr": _safe_float(row.get("pmra_error")) or "",
        "pmdec_mas_yr": round(pmdec, 4),
        "pmdec_error_mas_yr": _safe_float(row.get("pmdec_error")) or "",
        "pm_tot_mas_yr": round(float(kin["pm_tot_mas_yr"]), 4),
        "ruwe": round(float(row["ruwe"]), 4),
        "astrometric_params_solved": _safe_int(row.get("astrometric_params_solved")) or "",
        "visibility_periods_used": _safe_int(row.get("visibility_periods_used")) or "",
        "astrometric_matched_transits": _safe_int(row.get("astrometric_matched_transits")) or "",
        "astrometric_excess_noise": round(float(row["astrometric_excess_noise"]), 4),
        "astrometric_excess_noise_sig": round(float(row["astrometric_excess_noise_sig"]), 4),
        "ipd_frac_multi_peak": _safe_int(row.get("ipd_frac_multi_peak")) if _safe_int(row.get("ipd_frac_multi_peak")) is not None else "",
        "ipd_gof_harmonic_amplitude": round(float(row["ipd_gof_harmonic_amplitude"]), 4),
        "duplicated_source": bool(_safe_bool(row.get("duplicated_source"))),
        "phot_g_mean_mag": round(float(row["phot_g_mean_mag"]), 4),
        "bp_rp": round(float(row["bp_rp"]), 4) if _safe_float(row.get("bp_rp")) is not None else "",
        "phot_bp_rp_excess_factor": (
            round(float(row["phot_bp_rp_excess_factor"]), 4)
            if _safe_float(row.get("phot_bp_rp_excess_factor")) is not None
            else ""
        ),
        "abs_mag_g": round(float(kin["abs_mag_g"]), 4) if kin["abs_mag_g"] is not None else "",
        "is_wd_locus": bool(kin["is_wd_locus"]),
        "galactic_l_deg": round(float(kin["galactic_l_deg"]), 5),
        "galactic_b_deg": round(float(kin["galactic_b_deg"]), 5),
        "radial_velocity_km_s": round(rv, 2) if rv is not None else "",
        "radial_velocity_error_km_s": (
            round(float(row["radial_velocity_error"]), 2)
            if _safe_float(row.get("radial_velocity_error")) is not None
            else ""
        ),
        "v_tan_km_s": round(float(kin["v_tan_km_s"]), 2),
        "v_tan_low1sig_km_s": round(float(kin["v_tan_low1sig_km_s"]), 2),
        "v_tan_zp_km_s": round(float(kin["v_tan_zp_km_s"]), 2),
        "v_gal_min_km_s": vgal_info["v_gal_min_km_s"],
        "v_gal_vrad_at_min_km_s": vgal_info["v_gal_vrad_at_min_km_s"],
        "velocity_tier": vgal_info["velocity_tier"],
        "dss2_epoch_year": cutout_info.get("dss2_epoch_year", ""),
        "dss2_epoch_source": cutout_info.get("dss2_epoch_source", ""),
        "recent_epoch_survey": cutout_info.get("recent_epoch_survey", ""),
        "recent_epoch_year": cutout_info.get("recent_epoch_year", ""),
        "epoch_baseline_yr": cutout_info.get("epoch_baseline_yr", ""),
        "predicted_dss2_offset_arcsec": cutout_info.get("predicted_dss2_offset_arcsec", ""),
        "dss2_detected_snr": cutout_info.get("dss2_detected_snr", ""),
        "nearest_gaia_neighbor_arcsec": nearest_nb_arcsec,
        "vizier_hvs_match": vizier_match,
    }

    return CandidateRecord.from_coordinates(
        candidate_id=candidate_id,
        track="hypervelocity",
        coord_epoch="J2016.0",
        ra_deg=ra_deg,
        dec_deg=dec_deg,
        primary_catalog_id=f"Gaia DR3 {source_id}",
        pmra_mas_yr=pmra,
        pmdec_mas_yr=pmdec,
        parallax_mas=plx,
        radial_velocity_km_s=rv,
        secondary_catalog_ids=vizier_match,
        simbad_status=str(simbad_info["simbad_status"]),
        simbad_main_id=str(simbad_info["simbad_main_id"]),
        simbad_otype=str(simbad_info["simbad_otype"]),
        simbad_sep_arcsec=simbad_info["simbad_sep_arcsec"],
        novelty_status=novelty_status,
        target_portal=target_portal,
        secondary_portals=secondary_portals,
        cutout_png_path=str(cutout_info.get("cutout_png_path", "")),
        lightcurve_png_path="",
        artifact_rubric_pass=bool(cutout_info.get("artifact_rubric_pass", False)),
        artifact_rubric_notes=str(cutout_info.get("artifact_rubric_notes", "")),
        vetting_status=vetting_status,
        extra_fields=extra_fields,
    )


def run_track(
    output_dir: Path | str | None = None,
    max_candidates: int | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Execute Track 3 (Hypervelocity 'Runaway' Stars) search and rigorous vetting."""
    out_dir = Path(output_dir) if output_dir is not None else TRACK_OUTPUT_DIRS["hypervelocity"]
    cutouts_dir = out_dir / "cutouts"
    out_dir.mkdir(parents=True, exist_ok=True)
    cutouts_dir.mkdir(parents=True, exist_ok=True)

    funnel_path = out_dir / "query_funnel.json"
    raw_csv_path = out_dir / "raw_candidates.csv"
    vetted_csv_path = out_dir / "vetted_candidates.csv"
    audit_json_path = out_dir / "vetting_audit.json"

    queries_log: list[QueryRecord | dict[str, Any]] = []
    funnel_steps: list[FunnelStep | dict[str, Any]] = []
    errors: list[str] = []
    raw_records: list[CandidateRecord] = []
    vetted_records: list[CandidateRecord] = []
    audit_records: list[VettingAuditRecord] = []

    if dry_run:
        funnel_steps.append(
            FunnelStep(
                step="dry_run",
                criterion="dry_run=True; no external TAP or cutout queries executed",
                count_in=0,
                count_out=0,
                rejected=0,
            )
        )
        write_candidates_csv([], raw_csv_path, extra_columns=TRACK_EXTRA_COLUMNS, require_vetted=False)
        write_candidates_csv([], vetted_csv_path, extra_columns=TRACK_EXTRA_COLUMNS, require_vetted=True)
        write_vetting_audit(VettingAudit(track="hypervelocity", records=[]), audit_json_path)
        write_query_funnel(
            QueryFunnel(
                track="hypervelocity",
                queries=[],
                funnel_steps=funnel_steps,
                cut_thresholds=CUT_THRESHOLDS,
                final_vetted_count=0,
                known_recovered_count=0,
                errors=[],
            ),
            funnel_path,
        )
        return TrackResult(
            track="hypervelocity",
            output_dir=str(out_dir),
            funnel_path=str(funnel_path),
            raw_csv_path=str(raw_csv_path),
            vetted_csv_path=str(vetted_csv_path),
            audit_json_path=str(audit_json_path),
            vetted_count=0,
            known_recovered_count=0,
            errors=[],
        ).to_dict()

    session = get_shared_session()

    # Step 1: Chunked parallax-shell ESA Gaia DR3 TAP query (with ARI/VizieR I/355/gaiadr3 fallbacks)
    print(f"[hypervelocity] Querying ESA Gaia DR3 TAP across {len(PARALLAX_SHELLS)} parallax shells...", flush=True)
    shell_frames: list[pd.DataFrame] = []
    try:
        for shell in PARALLAX_SHELLS:
            shell_res = query_chunked(
                GAIA_SHELL_ADQL_TEMPLATE,
                [shell],
                GAIA_TAP_ASYNC,
                fallback_endpoints=_gaia_table_fallbacks(),
                use_async=True,
                timeout=60.0,
                max_attempts=2,
                session=session,
                continue_on_chunk_error=True,
                query_name_prefix="gaia_shell",
            )
            queries_log.extend(shell_res.queries)

            # ESA TAP ADQL 2.0 parser can reject bare boolean FALSE ("Unknown column FALSE");
            # retry cleanly with 'false' on ESA async if that specific error occurs.
            if shell_res.df.empty and shell_res.errors and any('Unknown column "FALSE"' in e for e in shell_res.errors):
                esa_adql = GAIA_SHELL_ADQL_TEMPLATE.replace("duplicated_source = FALSE", "duplicated_source = 'false'")
                retry_res = query_chunked(
                    esa_adql,
                    [shell],
                    GAIA_TAP_ASYNC,
                    fallback_endpoints=(),
                    use_async=True,
                    timeout=60.0,
                    max_attempts=2,
                    session=session,
                    continue_on_chunk_error=True,
                    query_name_prefix="gaia_shell_esa_retry",
                )
                queries_log.extend(retry_res.queries)
                if not retry_res.df.empty or not retry_res.errors:
                    shell_res = retry_res

            # If ESA/ARI still failed or timed out, fall back to VizieR I/355/gaiadr3
            if shell_res.df.empty and shell_res.errors:
                errors.extend(shell_res.errors)
                try:
                    v_df, v_meta = _query_gaia_vizier_fallback(shell, session=session)
                    queries_log.append(v_meta)
                    if not v_df.empty:
                        shell_frames.append(v_df)
                    print(
                        f"[hypervelocity]   {shell['label']} (VizieR I/355 fallback): {len(v_df)} rows",
                        flush=True,
                    )
                    continue
                except SandboxNetworkBlockedError:
                    raise
                except Exception as v_exc:
                    errors.append(f"{shell['label']} VizieR I/355 fallback failed: {v_exc}")

            errors.extend(shell_res.errors)
            if not shell_res.df.empty:
                shell_frames.append(shell_res.df)
            print(
                f"[hypervelocity]   {shell['label']}: {len(shell_res.df)} rows "
                f"(errors={len(shell_res.errors)})",
                flush=True,
            )
        raw_df = pd.concat(shell_frames, ignore_index=True) if shell_frames else pd.DataFrame()
    except SandboxNetworkBlockedError as exc:
        errors.append(str(exc))
        raw_df = pd.DataFrame()
    except Exception as exc:
        errors.append(f"Gaia chunked query failed: {exc}")
        raw_df = pd.DataFrame()

    if not raw_df.empty and "source_id" in raw_df.columns:
        raw_df["source_id"] = raw_df["source_id"].astype(str)
        raw_df = raw_df.drop_duplicates(subset=["source_id"]).reset_index(drop=True)

    n_gaia_raw = int(len(raw_df))
    print(f"[hypervelocity] Gaia DR3 shells returned {n_gaia_raw} unique rows.", flush=True)
    funnel_steps.append(
        FunnelStep(
            step="gaia_dr3_parallax_shells",
            criterion="4 parallax shells ([0.1,0.5], (0.5,1.5], (1.5,5.0], >5.0), plx/err>=10, |b|>15, RUWE<1.4, Riello BP/RP, v_tan>450",
            count_in=n_gaia_raw,
            count_out=n_gaia_raw,
            rejected=0,
        )
    )

    # Step 2: Strict local Python astrometric & velocity sanity re-check (incl. v_tan_low1sig > 400 & v_tan_zp > 400)
    sane_rows: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]] = []
    for _, ser in raw_df.iterrows():
        row = ser.to_dict()
        ok, reasons, kin = passes_astrometric_sanity(row)
        if not ok:
            source_id = str(row.get("source_id", "unknown"))
            vgal_stub = {
                "v_gal_min_km_s": "",
                "v_gal_vrad_at_min_km_s": "",
                "velocity_tier": "HIGH_VTAN_HALO_TIER",
                "used_measured_rv": False,
            }
            audit_records.append(
                VettingAuditRecord(
                    candidate_id=f"HVS_GaiaDR3_{source_id}",
                    track="hypervelocity",
                    vetting_status=f"REJECTED_{reasons[0].upper()}",
                    novelty_status="REJECTED_ASTROMETRIC_CUT",
                    simbad_status="NOT_QUERIED",
                    target_portal=determine_portal_routing(bool(kin.get("is_wd_locus", False)))[0],
                    checks={"astrometric_sanity": {"pass": False, "reasons": reasons}},
                    rejection_reasons=reasons,
                    measurements=kin,
                    coordinates={"ra_j2016_deg": _safe_float(row.get("ra")), "dec_j2016_deg": _safe_float(row.get("dec"))},
                )
            )
            continue

        vgal_info = compute_v_gal_min(
            float(row["ra"]),
            float(row["dec"]),
            float(row["pmra"]),
            float(row["pmdec"]),
            float(row["parallax"]),
            radial_velocity_km_s=_safe_float(row.get("radial_velocity")),
        )
        sane_rows.append((row, kin, vgal_info))

    # Rank highest v_tan / GALACTIC_ESCAPE_TIER first so max_candidates explores top movers
    sane_rows.sort(
        key=lambda item: (
            1 if item[2]["velocity_tier"] == "GALACTIC_ESCAPE_TIER" else 0,
            float(item[1]["v_tan_km_s"]),
        ),
        reverse=True,
    )

    n_sane = len(sane_rows)
    funnel_steps.append(
        FunnelStep(
            step="astrometric_and_zp_sanity",
            criterion="v_tan>450, v_tan_low1sig>400, v_tan_zp>400 (if plx<0.5), RUWE<1.4, all Gaia quality cuts",
            count_in=n_gaia_raw,
            count_out=n_sane,
            rejected=n_gaia_raw - n_sane,
        )
    )

    if max_candidates is not None and max_candidates > 0:
        eval_rows = sane_rows[: int(max_candidates)]
        vetted_cap = int(max_candidates)
    else:
        eval_rows = sane_rows[: int(CUT_THRESHOLDS["default_top_eval_cap"])]
        vetted_cap = int(CUT_THRESHOLDS["default_vetted_cutout_cap"])

    print(f"[hypervelocity] Astrometric/ZP sanity passed: {n_sane}/{n_gaia_raw} (evaluating {len(eval_rows)}).", flush=True)

    # Resolve & preload VizieR known-HVS tables once before candidate loop
    vizier_hvs_tables: list[dict[str, str]] = []
    vizier_catalog_entries: list[dict[str, Any]] = []
    if eval_rows:
        try:
            vizier_hvs_tables = _resolve_vizier_hvs_tables(session=session, errors_out=errors)
            if vizier_hvs_tables:
                vizier_catalog_entries, v_cat_metas = _fetch_vizier_hvs_catalog_entries(
                    vizier_hvs_tables, session=session, errors_out=errors
                )
                queries_log.extend(v_cat_metas)
                print(
                    f"[hypervelocity] Preloaded {len(vizier_catalog_entries)} VizieR known-HVS tables.",
                    flush=True,
                )
        except SandboxNetworkBlockedError as exc:
            errors.append(str(exc))
        except Exception as exc:
            errors.append(f"VizieR table discovery failed: {exc}")

    # Pre-propagate J2000 coordinates and concurrently query SIMBAD when evaluating > 3 candidates
    j2000_coords: list[tuple[float, float]] = []
    for row, _, _ in eval_rows:
        j2000_coords.append(
            propagate_coordinates(
                float(row["ra"]),
                float(row["dec"]),
                pmra_mas_yr=float(row["pmra"]),
                pmdec_mas_yr=float(row["pmdec"]),
                parallax_mas=float(row["parallax"]),
                radial_velocity_km_s=_safe_float(row.get("radial_velocity")),
                from_epoch=2016.0,
                to_epoch=2000.0,
            )
        )

    simbad_parallel_map: dict[str, tuple[list[dict[str, Any]], list[dict[str, Any]]]] | None = None
    if len(eval_rows) > 3:
        print(f"[hypervelocity] Querying SIMBAD TAP for {len(eval_rows)} candidates...", flush=True)
        try:
            simbad_parallel_map, sim_metas, sim_errs = _parallel_query_simbad_candidates(
                eval_rows, j2000_coords, radius_arcsec=15.0, max_workers=4
            )
            queries_log.extend(sim_metas)
            errors.extend(sim_errs)
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            errors.append(f"SIMBAD parallel query fallback to sequential: {exc}")
            simbad_parallel_map = None

    # Step 3-5: Cross-matching (SIMBAD J2016 & J2000, VizieR HVS, Gaia 4" neighbor) + Cutout vetting
    simbad_survivors = 0
    neighbor_checked = 0
    neighbor_survivors = 0
    cutout_survivors = 0
    known_recovered_count = 0

    for idx_cand, ((row, kin, vgal_info), (ra_j2000, dec_j2000)) in enumerate(zip(eval_rows, j2000_coords)):
        source_id = str(row["source_id"]).strip()
        candidate_id = f"HVS_GaiaDR3_{source_id}"
        ra_j2016 = float(row["ra"])
        dec_j2016 = float(row["dec"])
        pmra = float(row["pmra"])
        pmdec = float(row["pmdec"])
        plx = float(row["parallax"])
        rv = _safe_float(row.get("radial_velocity"))
        g_mag = float(row["phot_g_mean_mag"])

        # Build raw CandidateRecord before vetting cuts
        raw_rec = _build_candidate_record(
            row=row,
            kin=kin,
            vgal_info=vgal_info,
            simbad_info={
                "simbad_status": "PENDING",
                "simbad_main_id": "",
                "simbad_otype": "",
                "simbad_sep_arcsec": "",
            },
            vizier_match="",
            nearest_nb_arcsec="",
            cutout_info={},
            vetting_status="RAW_SELECTED",
            novelty_status="PENDING",
        )
        raw_records.append(raw_rec)

        # 3A. SIMBAD 15" cone at BOTH J2016.0 and J2000.0
        try:
            if simbad_parallel_map is not None:
                if source_id not in simbad_parallel_map:
                    raise RuntimeError("parallel SIMBAD query failed for candidate")
                sim_2016, sim_2000 = simbad_parallel_map[source_id]
            else:
                sim_2016, meta_2016 = _query_simbad_cone(ra_j2016, dec_j2016, radius_arcsec=15.0, session=session)
                meta_2016["name"] = f"simbad_j2016_{source_id}"
                queries_log.append(meta_2016)

                sim_2000, meta_2000 = _query_simbad_cone(ra_j2000, dec_j2000, radius_arcsec=15.0, session=session)
                meta_2000["name"] = f"simbad_j2000_{source_id}"
                queries_log.append(meta_2000)

            simbad_info = evaluate_simbad_matches(
                ra_j2016_deg=ra_j2016,
                dec_j2016_deg=dec_j2016,
                ra_j2000_deg=ra_j2000,
                dec_j2000_deg=dec_j2000,
                pmra_mas_yr=pmra,
                pmdec_mas_yr=pmdec,
                parallax_mas=plx,
                phot_g_mean_mag=g_mag,
                radial_velocity_km_s=rv,
                matches_j2016=sim_2016,
                matches_j2000=sim_2000,
            )
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            err = f"{candidate_id}: SIMBAD query error: {exc}"
            errors.append(err)
            audit_records.append(
                VettingAuditRecord(
                    candidate_id=candidate_id,
                    track="hypervelocity",
                    vetting_status="REJECTED_SIMBAD_QUERY_ERROR",
                    novelty_status="UNKNOWN",
                    simbad_status="QUERY_ERROR",
                    target_portal=raw_rec.target_portal,
                    checks={"simbad_query": {"pass": False, "error": str(exc)}},
                    rejection_reasons=["simbad_query_error"],
                    measurements=raw_rec.extra_fields,
                    coordinates={"ra_j2016_deg": ra_j2016, "dec_j2016_deg": dec_j2016},
                )
            )
            continue

        # 3B. VizieR known-HVS cross-match (10" cone)
        vizier_match = ""
        if vizier_catalog_entries:
            vizier_match = _match_vizier_hvs_local(ra_j2016, dec_j2016, vizier_catalog_entries, radius_arcsec=10.0)
        elif vizier_hvs_tables:
            try:
                vizier_match, v_metas = _query_vizier_hvs_cone(
                    ra_j2016, dec_j2016, vizier_hvs_tables, radius_arcsec=10.0, session=session
                )
                queries_log.extend(v_metas)
            except SandboxNetworkBlockedError:
                raise
            except Exception as exc:
                errors.append(f"{candidate_id}: VizieR HVS cross-match error: {exc}")

        if vizier_match or simbad_info["is_known_hvs_hint"]:
            known_recovered_count += 1
            audit_records.append(
                VettingAuditRecord(
                    candidate_id=candidate_id,
                    track="hypervelocity",
                    vetting_status="KNOWN_HVS_RECOVERED",
                    novelty_status="KNOWN_HVS_RECOVERED",
                    simbad_status=str(simbad_info["simbad_status"]),
                    target_portal=raw_rec.target_portal,
                    checks={
                        "simbad": simbad_info,
                        "vizier_hvs_match": vizier_match,
                    },
                    rejection_reasons=["known_hvs_catalog_or_simbad_control"],
                    measurements=raw_rec.extra_fields,
                    coordinates={
                        "ra_j2016_deg": ra_j2016,
                        "dec_j2016_deg": dec_j2016,
                        "ra_j2000_deg": ra_j2000,
                        "dec_j2000_deg": dec_j2000,
                    },
                )
            )
            continue

        if simbad_info["simbad_status"] != "NOT_IN_SIMBAD":
            audit_records.append(
                VettingAuditRecord(
                    candidate_id=candidate_id,
                    track="hypervelocity",
                    vetting_status=f"REJECTED_{simbad_info['simbad_status']}",
                    novelty_status="KNOWN_EXCLUDED",
                    simbad_status=str(simbad_info["simbad_status"]),
                    target_portal=raw_rec.target_portal,
                    checks={"simbad": simbad_info},
                    rejection_reasons=[str(simbad_info["simbad_status"]).lower()],
                    measurements=raw_rec.extra_fields,
                    coordinates={
                        "ra_j2016_deg": ra_j2016,
                        "dec_j2016_deg": dec_j2016,
                        "ra_j2000_deg": ra_j2000,
                        "dec_j2000_deg": dec_j2000,
                    },
                )
            )
            continue

        simbad_survivors += 1

        if len(vetted_records) >= vetted_cap:
            continue

        neighbor_checked += 1

        # 4. Gaia DR3 neighbor check (4" veto, 10" crowding, 90" bright-star halo)
        try:
            gaia_neighbors, nb_meta = _query_gaia_neighbors(source_id, ra_j2016, dec_j2016, session=session)
            nb_meta["name"] = f"gaia_neighbors_{source_id}"
            queries_log.append(nb_meta)
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            errors.append(f"{candidate_id}: Gaia neighbor query error: {exc}")
            audit_records.append(
                VettingAuditRecord(
                    candidate_id=candidate_id,
                    track="hypervelocity",
                    vetting_status="REJECTED_NEIGHBOR_QUERY_ERROR",
                    novelty_status="NOVEL_CANDIDATE",
                    simbad_status="NOT_IN_SIMBAD",
                    target_portal=raw_rec.target_portal,
                    checks={"gaia_neighbors": {"pass": False, "error": str(exc)}},
                    rejection_reasons=["gaia_neighbor_query_error"],
                    measurements=raw_rec.extra_fields,
                    coordinates={"ra_j2016_deg": ra_j2016, "dec_j2016_deg": dec_j2016},
                )
            )
            continue

        nearest_nb_arcsec: float | str = round(gaia_neighbors[0]["sep_arcsec"], 3) if gaia_neighbors else ""
        close_4 = [n for n in gaia_neighbors if n["sep_arcsec"] <= 4.0]
        if close_4:
            audit_records.append(
                VettingAuditRecord(
                    candidate_id=candidate_id,
                    track="hypervelocity",
                    vetting_status="REJECTED_GAIA_NEIGHBOR_WITHIN_4ARCSEC",
                    novelty_status="NOVEL_CANDIDATE",
                    simbad_status="NOT_IN_SIMBAD",
                    target_portal=raw_rec.target_portal,
                    checks={"gaia_neighbors": {"pass": False, "close_neighbors_4arcsec": close_4}},
                    rejection_reasons=["gaia_neighbor_within_4arcsec"],
                    measurements=raw_rec.extra_fields,
                    coordinates={"ra_j2016_deg": ra_j2016, "dec_j2016_deg": dec_j2016},
                )
            )
            continue

        neighbor_survivors += 1

        # 5. Multi-epoch cutout fetch, rubric, and 3-panel PNG
        try:
            cutout_info = _fetch_and_vet_cutouts(
                candidate_id=candidate_id,
                row=row,
                kin=kin,
                vgal_info=vgal_info,
                gaia_neighbors=gaia_neighbors,
                cutouts_dir=cutouts_dir,
                session=session,
            )
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            errors.append(f"{candidate_id}: cutout fetch/vet error: {exc}")
            audit_records.append(
                VettingAuditRecord(
                    candidate_id=candidate_id,
                    track="hypervelocity",
                    vetting_status="REJECTED_CUTOUT_FETCH_ERROR",
                    novelty_status="NOVEL_CANDIDATE",
                    simbad_status="NOT_IN_SIMBAD",
                    target_portal=raw_rec.target_portal,
                    checks={"cutout_rubric": {"pass": False, "error": str(exc)}},
                    rejection_reasons=["cutout_fetch_error"],
                    measurements=raw_rec.extra_fields,
                    coordinates={"ra_j2016_deg": ra_j2016, "dec_j2016_deg": dec_j2016},
                )
            )
            continue

        if not cutout_info["artifact_rubric_pass"]:
            audit_records.append(
                VettingAuditRecord(
                    candidate_id=candidate_id,
                    track="hypervelocity",
                    vetting_status="REJECTED_ARTIFACT_RUBRIC",
                    novelty_status="NOVEL_CANDIDATE",
                    simbad_status="NOT_IN_SIMBAD",
                    target_portal=raw_rec.target_portal,
                    checks={
                        "simbad": simbad_info,
                        "recent_rubric": cutout_info["recent_rubric"],
                        "dss2_rubric": cutout_info["dss2_rubric"],
                    },
                    rejection_reasons=[cutout_info["artifact_rubric_notes"]],
                    measurements=raw_rec.extra_fields,
                    coordinates={"ra_j2016_deg": ra_j2016, "dec_j2016_deg": dec_j2016},
                )
            )
            continue

        cutout_survivors += 1
        print(
            f"[hypervelocity] VETTED #{cutout_survivors}: {candidate_id} "
            f"(v_tan={kin['v_tan_km_s']:.1f}, tier={vgal_info['velocity_tier']}, G={g_mag:.2f})",
            flush=True,
        )
        vetted_rec = _build_candidate_record(
            row=row,
            kin=kin,
            vgal_info=vgal_info,
            simbad_info=simbad_info,
            vizier_match=vizier_match,
            nearest_nb_arcsec=nearest_nb_arcsec,
            cutout_info=cutout_info,
            vetting_status="VETTED_SUBMISSION_READY",
            novelty_status="NOVEL_CANDIDATE",
        )
        vetted_records.append(vetted_rec)
        audit_records.append(
            VettingAuditRecord(
                candidate_id=candidate_id,
                track="hypervelocity",
                vetting_status="VETTED_SUBMISSION_READY",
                novelty_status="NOVEL_CANDIDATE",
                simbad_status="NOT_IN_SIMBAD",
                target_portal=vetted_rec.target_portal,
                checks={
                    "astrometric_sanity": {"pass": True},
                    "simbad": {"pass": True, **simbad_info},
                    "vizier_hvs_match": vizier_match,
                    "gaia_neighbors": {"pass": True, "nearest_arcsec": nearest_nb_arcsec},
                    "recent_rubric": cutout_info["recent_rubric"],
                    "dss2_rubric": cutout_info["dss2_rubric"],
                },
                rejection_reasons=[],
                measurements=vetted_rec.extra_fields,
                coordinates={
                    "ra_j2016_deg": ra_j2016,
                    "dec_j2016_deg": dec_j2016,
                    "ra_j2000_deg": ra_j2000,
                    "dec_j2000_deg": dec_j2000,
                },
            )
        )

    n_eval = len(eval_rows)
    funnel_steps.extend(
        [
            FunnelStep(
                step="simbad_and_known_hvs_exclusion",
                criterion="NOT_IN_SIMBAD across 15\" J2016+J2000 cones (incl. 5\"-15\" high-PM match) and not in VizieR HVS catalogs",
                count_in=n_eval,
                count_out=simbad_survivors,
                rejected=n_eval - simbad_survivors,
            ),
            FunnelStep(
                step="gaia_4arcsec_neighbor_check",
                criterion="No Gaia DR3 neighbor within 4.0\" of J2016 position (among cutout-queued SIMBAD survivors)",
                count_in=neighbor_checked,
                count_out=neighbor_survivors,
                rejected=neighbor_checked - neighbor_survivors,
            ),
            FunnelStep(
                step="multiepoch_cutout_rubric",
                criterion="DSS2 Red (FITS DATE-OBS/EPOCH) + LS-DR10/PS1 point_source artifact rubric pass & DSS2 SNR>=2.0",
                count_in=neighbor_survivors,
                count_out=cutout_survivors,
                rejected=neighbor_survivors - cutout_survivors,
            ),
        ]
    )

    write_candidates_csv(raw_records, raw_csv_path, extra_columns=TRACK_EXTRA_COLUMNS, require_vetted=False)
    write_candidates_csv(vetted_records, vetted_csv_path, extra_columns=TRACK_EXTRA_COLUMNS, require_vetted=True)
    write_vetting_audit(VettingAudit(track="hypervelocity", records=audit_records), audit_json_path)
    write_query_funnel(
        QueryFunnel(
            track="hypervelocity",
            queries=queries_log,
            funnel_steps=funnel_steps,
            cut_thresholds=CUT_THRESHOLDS,
            final_vetted_count=len(vetted_records),
            known_recovered_count=known_recovered_count,
            errors=errors,
        ),
        funnel_path,
    )

    return TrackResult(
        track="hypervelocity",
        output_dir=str(out_dir),
        funnel_path=str(funnel_path),
        raw_csv_path=str(raw_csv_path),
        vetted_csv_path=str(vetted_csv_path),
        audit_json_path=str(audit_json_path),
        vetted_count=len(vetted_records),
        known_recovered_count=known_recovered_count,
        errors=errors,
    ).to_dict()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Track 3: Hypervelocity 'Runaway' Stars Discovery & Vetting")
    parser.add_argument("--output-dir", type=str, default=None, help="Override output directory")
    parser.add_argument("--max-candidates", type=int, default=None, help="Limit evaluated candidates after Gaia sanity cut")
    parser.add_argument("--dry-run", action="store_true", help="Write empty schema-valid outputs without network calls")
    args = parser.parse_args(argv)

    result = run_track(
        output_dir=args.output_dir,
        max_candidates=args.max_candidates,
        dry_run=args.dry_run,
    )
    print(
        f"[hypervelocity] vetted={result['vetted_count']} "
        f"known_recovered={result['known_recovered_count']} "
        f"errors={len(result['errors'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
