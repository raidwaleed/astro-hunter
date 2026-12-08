"""Track 1: White Dwarf Planetary Debris / IR-Excess White Dwarfs & TESS Debris Dips."""

from __future__ import annotations

import argparse
import contextvars
from dataclasses import dataclass
import logging
import math
from pathlib import Path
import sys
import time
from typing import Any, Callable, Iterable

from astropy.coordinates import SkyCoord
from astropy.stats import sigma_clipped_stats
from astropy.timeseries import BoxLeastSquares
import astropy.units as u
from astropy.wcs import WCS
import numpy as np
import pandas as pd
from scipy import stats as scipy_stats

from discovery_pipeline.common.config import (
    DATALAB_TAP_SYNC,
    GAIA_TAP_FALLBACKS,
    GAIA_TAP_SYNC,
    IRSA_TAP_SYNC,
    LIGHTKURVE_CACHE_DIR,
    SIMBAD_TAP_FALLBACKS,
    SIMBAD_TAP_SYNC,
    TRACK_OUTPUT_DIRS,
    VIZIER_TAP_SYNC,
    configure_matplotlib_agg,
    galactic_lb,
    propagate_coordinates,
)
from discovery_pipeline.common.cutouts import (
    evaluate_cutout_rubric,
    fetch_dss2_fits,
    fetch_legacysurvey_fits,
    fetch_legacysurvey_jpeg,
    fetch_ps1_cutout,
    fetch_unwise_cutout,
    plot_multipanel_cutout,
    plot_tess_lightcurve_3panel,
)
from discovery_pipeline.common.schemas import (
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
from discovery_pipeline.common.tap_client import (
    SandboxNetworkBlockedError,
    get_shared_session,
    run_tap_async,
    run_tap_sync,
)

TRACK_NAME = "wd_debris"
_LOGGER = logging.getLogger(__name__)
_ACTIVE_ERRORS: contextvars.ContextVar[list[str] | None] = contextvars.ContextVar(
    "wd_debris_active_errors", default=None
)


def _record_error(message: str, errors: list[str] | None = None) -> None:
    """Record a non-silent diagnostic error into the explicit/active funnel errors list."""
    _LOGGER.warning("%s", message)
    target = errors if errors is not None else _ACTIVE_ERRORS.get()
    if target is not None:
        target.append(message)

# Quantitative cut thresholds (SPEC Section 4.1)
CUT_THRESHOLDS: dict[str, Any] = {
    "parallax_min_mas": 5.0,
    "parallax_over_error_min": 10.0,
    "abs_b_min_deg": 15.0,
    "phot_g_mean_mag_max": 18.5,
    "ruwe_max": 1.4,
    "astrometric_excess_noise_sig_max": 2.0,
    "ipd_frac_multi_peak_max": 2,
    "bp_rp_min": -0.6,
    "bp_rp_max": 0.8,
    "abs_g_max": 16.5,
    "allwise_ang_dist_max_arcsec": 2.0,
    "catwise_ang_dist_max_arcsec": 1.8,
    "sigma_w1_w2_min": 4.0,
    "sigma_g_w2_min": 5.0,
    "delta_g_w2_min": 1.2,
    "w1_minus_w2_min": 0.25,
    "gaia_neighbor_reject_radius_arcsec": 6.0,
    "gaia_neighbor_reject_g_max": 19.5,
    "gaia_neighbor_reject_dg_max": 3.0,
    "gaia_neighbor_warn_radius_arcsec": 8.0,
    "gaia_neighbor_warn_dg_max": 1.0,
    "optical_self_exclude_arcsec": 1.2,
    "optical_red_blend_radius_arcsec": 6.0,
    "optical_red_ri_min": 0.8,
    "optical_red_rz_min": 1.0,
    "max_tess_targets": 40,
    "tess_bright_g_max": 16.5,
    "tess_bls_sde_min": 6.0,
    "tess_dip_snr_min": 6.0,
    "tess_dip_depth_ppm_min": 3000.0,
    "tess_sap_pdc_ratio_min": 0.5,
    "tess_sap_pdc_ratio_max": 1.5,
    "tess_bkg_spike_sigma_max": 3.0,
    "tess_mom_dr_sigma_max": 3.0,
    "tess_crowdsap_min": 0.70,
}

WD_EXTRA_COLUMNS: tuple[str, ...] = (
    "gaia_source_id",
    "wise_designation",
    "catwise_source_name",
    "tic_id",
    "parallax_mas",
    "parallax_error_mas",
    "distance_pc",
    "pmra_mas_yr",
    "pmdec_mas_yr",
    "phot_g_mean_mag",
    "bp_rp",
    "abs_g_mag",
    "ruwe",
    "w1mpro",
    "w2mpro",
    "w1_err",
    "w2_err",
    "w1_minus_w2",
    "g_minus_w2",
    "delta_w1_w2",
    "sigma_w1_w2",
    "delta_g_w1",
    "sigma_g_w1",
    "delta_g_w2",
    "sigma_g_w2",
    "allwise_sep_arcsec",
    "catwise_sep_arcsec",
    "channel_a_ir_excess",
    "channel_b_tess_dip",
    "tess_author",
    "tess_limited_metadata",
    "bls_period_d",
    "bls_sde",
    "dip_time_btjd",
    "dip_duration_hr",
    "dip_depth_ppm",
    "dip_snr",
    "sap_pdc_ratio",
    "bkg_spike_sigma",
    "mom_dr_sigma",
    "crowdsap",
    "gf21_pwd",
)

SIMBAD_EXCLUDED_OTYPES: frozenset[str] = frozenset(
    {
        "CV*",
        "DN*",
        "NL*",
        "AM*",
        "No*",
        "EB*",
        "EA*",
        "EW*",
        "SB*",
        "QSO",
        "AGN",
        "Sy*",
        "Sy1",
        "Sy2",
        "PN",
        "Y*O",
        "BLLac",
        "Blazar",
        "EmG",
        "Galaxy",
        "G",
        "GiC",
        "GiP",
        "AGN_Candidate",
        "QSO_Candidate",
    }
)

SIMBAD_WD_FRIENDLY_OTYPES: frozenset[str] = frozenset(
    {
        "WD*",
        "WD?",
        "PM*",
        "*",
        "Blue*",
        "UV",
        "LM*",
        "V*",
        "PulsV*WD",
        "ZZ*",
    }
)

KNOWN_DEBRIS_VIZIER_CATALOGS: tuple[str, ...] = (
    "J/ApJ/834/106",
    "J/MNRAS/482/4570",
    "J/ApJ/902/127",
    "J/MNRAS/507/4646",
    "J/AJ/163/246",
)
KNOWN_DEBRIS_BIBCODES: frozenset[str] = frozenset(
    {
        "2017ApJ...834..106D",
        "2019MNRAS.482.4570R",
        "2020ApJ...902..127X",
        "2021MNRAS.507.4646L",
        "2022AJ....163..246L",
        "2014MNRAS.445.2106R",
        "2012ApJ...760...26B",
        "2011ApJS..197...38D",
        "2009ApJ...694..805F",
        "2015ApJ...814L..31V",
    }
)
GF21_VIZIER_CATALOG = "J/MNRAS/508/3877"


def _fval(val: Any) -> float | None:
    if val is None:
        return None
    try:
        out = float(val)
        return out if math.isfinite(out) else None
    except (TypeError, ValueError):
        return None


def _sval(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, float) and math.isnan(val):
        return ""
    return str(val).strip()


def _format_source_id(val: Any) -> str:
    """Format Gaia source_id cleanly as integer string without '.0' float suffix."""
    if isinstance(val, (int, np.integer)):
        return str(int(val))
    if isinstance(val, (float, np.floating)):
        if math.isfinite(float(val)):
            return str(int(round(float(val))))
        return ""
    s = _sval(val)
    if s.endswith(".0") and s[:-2].lstrip("-").isdigit():
        return s[:-2]
    return s


# ---------------------------------------------------------------------------
# Pure / Mockable Core Functions (Channel A: WD CMD, WISE, Blending, Novelty)
# ---------------------------------------------------------------------------


def compute_abs_g_mag(phot_g_mean_mag: float, parallax_mas: float) -> float:
    """Compute absolute Gaia G magnitude M_G = G + 5 * log10(parallax_mas / 100.0)."""
    plx = float(parallax_mas)
    if plx <= 0.0:
        raise ValueError(f"parallax_mas must be positive, got {parallax_mas}")
    return float(phot_g_mean_mag) + 5.0 * math.log10(plx / 100.0)


def riello_bp_rp_excess_ok(bp_rp: float, excess_factor: float) -> bool:
    """Check Riello et al. (2021) phot_bp_rp_excess_factor clean locus."""
    c = _fval(bp_rp)
    e = _fval(excess_factor)
    if c is None or e is None:
        return False
    lo = 1.0 + 0.015 * (c * c)
    hi = 1.3 + 0.06 * (c * c)
    return lo <= e <= hi


def is_in_wd_cmd_locus(bp_rp: float, abs_g_mag: float) -> bool:
    """Check whether (BP-RP, M_G) lies on the Gaia DR3 white dwarf cooling locus."""
    c = _fval(bp_rp)
    mg = _fval(abs_g_mag)
    if c is None or mg is None:
        return False
    return (-0.6 <= c <= 0.8) and (mg > 10.0 + 2.6 * c) and (mg < 16.5)


def filter_gaia_wd_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Apply Gaia DR3 white dwarf astrometric, photometric, and CMD cuts."""
    if df.empty:
        return df.copy()

    out = df.copy()
    plx = pd.to_numeric(out["parallax"], errors="coerce")
    plx_snr = pd.to_numeric(out["parallax_over_error"], errors="coerce")
    g_mag = pd.to_numeric(out["phot_g_mean_mag"], errors="coerce")
    bp_rp = pd.to_numeric(out["bp_rp"], errors="coerce")
    ruwe = pd.to_numeric(out["ruwe"], errors="coerce")
    aen_sig = pd.to_numeric(out.get("astrometric_excess_noise_sig", 0.0), errors="coerce").fillna(0.0)
    ipd_mp = pd.to_numeric(out.get("ipd_frac_multi_peak", 0.0), errors="coerce").fillna(0.0)
    excess = pd.to_numeric(out["phot_bp_rp_excess_factor"], errors="coerce")

    if "b" in out.columns:
        abs_b = pd.to_numeric(out["b"], errors="coerce").abs()
    else:
        _, b_arr = galactic_lb(
            pd.to_numeric(out["ra"], errors="coerce").to_numpy(),
            pd.to_numeric(out["dec"], errors="coerce").to_numpy(),
        )
        abs_b = pd.Series(np.abs(b_arr), index=out.index)

    with np.errstate(divide="ignore", invalid="ignore"):
        abs_g = g_mag + 5.0 * np.log10(plx / 100.0)

    mask = (
        (plx > CUT_THRESHOLDS["parallax_min_mas"])
        & (plx_snr > CUT_THRESHOLDS["parallax_over_error_min"])
        & (abs_b > CUT_THRESHOLDS["abs_b_min_deg"])
        & (g_mag < CUT_THRESHOLDS["phot_g_mean_mag_max"])
        & (ruwe < CUT_THRESHOLDS["ruwe_max"])
        & (aen_sig < CUT_THRESHOLDS["astrometric_excess_noise_sig_max"])
        & (ipd_mp <= CUT_THRESHOLDS["ipd_frac_multi_peak_max"])
        & bp_rp.between(CUT_THRESHOLDS["bp_rp_min"], CUT_THRESHOLDS["bp_rp_max"])
        & (excess >= (1.0 + 0.015 * bp_rp * bp_rp))
        & (excess <= (1.3 + 0.06 * bp_rp * bp_rp))
        & (abs_g > (10.0 + 2.6 * bp_rp))
        & (abs_g < CUT_THRESHOLDS["abs_g_max"])
    )
    filtered = out.loc[mask].copy()
    filtered["abs_g_mag"] = abs_g.loc[mask]
    return filtered


def _normalize_flag_str(val: Any, width: int) -> str:
    """Normalize string/numeric flag fields that pandas CSV parsing may coerce to int/float."""
    s = _sval(val)
    if not s:
        return ""
    # Handle e.g. 0, 0.0, 1, 1.0 -> '0000', '0001'
    try:
        if s.replace(".", "", 1).isdigit():
            ival = int(float(s))
            if float(s) == float(ival) and ival >= 0:
                return str(ival).zfill(width)
    except ValueError:
        pass
    return s


def normalize_wise_columns(data: dict[str, Any] | pd.DataFrame, source: str = "auto") -> dict[str, Any] | pd.DataFrame:
    """Normalize ESA Gaia DR3 AllWISE vs IRSA AllWISE/CatWISE2020 column names.

    ESA (`gaiadr1.allwise_original_valid`): `ext_flag`, `w1mpro_error`, `w2mpro_error`.
    IRSA (`allwise_p3as_psd` / `catwise_2020`): `ext_flg`, `w1sigmpro`, `w2sigmpro`.
    Normalizes to `w1_err`, `w2_err`, `ext_flag` (and zero-padded `cc_flags`/`ab_flags`).
    """
    src = source.lower().strip()
    if isinstance(data, pd.DataFrame):
        df = data.copy()
        if src == "esa" or ("w1mpro_error" in df.columns and src == "auto"):
            df["w1_err"] = pd.to_numeric(df.get("w1mpro_error", df.get("w1_err")), errors="coerce")
            df["w2_err"] = pd.to_numeric(df.get("w2mpro_error", df.get("w2_err")), errors="coerce")
            df["ext_flag"] = pd.to_numeric(df.get("ext_flag", 0), errors="coerce").fillna(0).astype(int)
        else:
            df["w1_err"] = pd.to_numeric(
                df.get("w1sigmpro", df.get("w1mpro_error", df.get("w1_err"))), errors="coerce"
            )
            df["w2_err"] = pd.to_numeric(
                df.get("w2sigmpro", df.get("w2mpro_error", df.get("w2_err"))), errors="coerce"
            )
            ext_col = df.get("ext_flg", df.get("ext_flag", 0))
            df["ext_flag"] = pd.to_numeric(ext_col, errors="coerce").fillna(0).astype(int)
        if "cc_flags" in df.columns:
            df["cc_flags"] = df["cc_flags"].map(lambda v: _normalize_flag_str(v, 4))
        if "ab_flags" in df.columns:
            df["ab_flags"] = df["ab_flags"].map(lambda v: _normalize_flag_str(v, 2))
        return df

    row = dict(data)
    if src == "esa" or ("w1mpro_error" in row and src == "auto"):
        w1_err = _fval(row.get("w1mpro_error", row.get("w1_err")))
        w2_err = _fval(row.get("w2mpro_error", row.get("w2_err")))
        ext_raw = row.get("ext_flag", 0)
    else:
        w1_err = _fval(row.get("w1sigmpro", row.get("w1mpro_error", row.get("w1_err"))))
        w2_err = _fval(row.get("w2sigmpro", row.get("w2mpro_error", row.get("w2_err"))))
        ext_raw = row.get("ext_flg", row.get("ext_flag", 0))
    ext_val = int(float(ext_raw)) if _fval(ext_raw) is not None else 0
    row["w1_err"] = w1_err
    row["w2_err"] = w2_err
    row["ext_flag"] = ext_val
    if "cc_flags" in row:
        row["cc_flags"] = _normalize_flag_str(row["cc_flags"], 4)
    if "ab_flags" in row:
        row["ab_flags"] = _normalize_flag_str(row["ab_flags"], 2)
    return row


def allwise_quality_ok(row: dict[str, Any]) -> tuple[bool, str]:
    """Validate AllWISE photometric, confusion, and extended-source quality flags."""
    norm = normalize_wise_columns(row, source="auto")
    ph_qual = _sval(norm.get("ph_qual"))
    cc_flags = _normalize_flag_str(norm.get("cc_flags"), 4)
    ext_flag = int(norm.get("ext_flag", 0) or 0)
    w1 = _fval(norm.get("w1mpro"))
    w2 = _fval(norm.get("w2mpro"))
    w1_err = _fval(norm.get("w1_err"))
    w2_err = _fval(norm.get("w2_err"))

    if w1 is None or w2 is None or w1_err is None or w2_err is None:
        return False, "missing_wise_photometry"
    if not (ph_qual.startswith("AA") or ph_qual.startswith("AB")):
        return False, f"ph_qual_fail({ph_qual!r})"
    if not cc_flags.startswith("00"):
        return False, f"cc_flags_fail({cc_flags!r})"
    if ext_flag != 0:
        return False, f"ext_flag_nonzero({ext_flag})"
    return True, "ok"


def catwise_quality_ok(
    catwise_row: dict[str, Any],
    *,
    gaia_ra: float | None = None,
    gaia_dec: float | None = None,
    gaia_pmra: float | None = None,
    gaia_pmdec: float | None = None,
    max_sep_arcsec: float = CUT_THRESHOLDS["catwise_ang_dist_max_arcsec"],
) -> tuple[bool, dict[str, Any]]:
    """Validate CatWISE2020 J2015.5 positional match, artifact flags, and PM consistency."""
    ab_flags = _normalize_flag_str(catwise_row.get("ab_flags"), 2)
    cc_flags = _normalize_flag_str(catwise_row.get("cc_flags"), 4)
    cw_ra = _fval(catwise_row.get("ra"))
    cw_dec = _fval(catwise_row.get("dec"))

    sep_arcsec: float | None = _fval(catwise_row.get("sep_arcsec"))
    if sep_arcsec is None and gaia_ra is not None and gaia_dec is not None and cw_ra is not None and cw_dec is not None:
        c_gaia = SkyCoord(ra=float(gaia_ra) * u.deg, dec=float(gaia_dec) * u.deg, frame="icrs")
        c_cw = SkyCoord(ra=float(cw_ra) * u.deg, dec=float(cw_dec) * u.deg, frame="icrs")
        sep_arcsec = float(c_gaia.separation(c_cw).arcsec)

    pm_consistent: bool | None = None
    pm_cos: float | None = None
    cw_pmra = _fval(catwise_row.get("pmra"))
    cw_pmdec = _fval(catwise_row.get("pmdec"))
    g_pmra = _fval(gaia_pmra)
    g_pmdec = _fval(gaia_pmdec)
    if (
        cw_pmra is not None
        and cw_pmdec is not None
        and g_pmra is not None
        and g_pmdec is not None
        and math.hypot(g_pmra, g_pmdec) > 30.0
        and math.hypot(cw_pmra, cw_pmdec) > 0.01
    ):
        dot = g_pmra * cw_pmra + g_pmdec * cw_pmdec
        pm_cos = dot / (math.hypot(g_pmra, g_pmdec) * math.hypot(cw_pmra, cw_pmdec))
        pm_consistent = pm_cos > 0.0

    reasons: list[str] = []
    if sep_arcsec is None or sep_arcsec >= float(max_sep_arcsec):
        reasons.append(f"catwise_sep_too_large({sep_arcsec})")
    if ab_flags and ab_flags != "00":
        reasons.append(f"catwise_ab_flags({ab_flags!r})")
    if cc_flags and cc_flags != "0000":
        reasons.append(f"catwise_cc_flags({cc_flags!r})")
    if pm_consistent is False and pm_cos is not None and pm_cos < -0.5:
        reasons.append(f"catwise_pm_opposed(cos={pm_cos:.2f})")

    info = {
        "pass": len(reasons) == 0,
        "sep_arcsec": round(sep_arcsec, 4) if sep_arcsec is not None else None,
        "ab_flags": ab_flags,
        "cc_flags": cc_flags,
        "pm_cos": round(pm_cos, 3) if pm_cos is not None else None,
        "reasons": reasons,
    }
    return len(reasons) == 0, info


def fit_photospheric_g_w1_locus(clean_wd_df: pd.DataFrame | None) -> tuple[float, float, str]:
    """Fit empirical (G - W1)_phot = slope * (BP - RP) + intercept via robust Theil-Sen regression.

    Falls back to the analytical WD photospheric locus (0.95 * (BP - RP) + 0.15) if < 20 clean WDs.
    """
    if clean_wd_df is None or len(clean_wd_df) < 20:
        return 0.95, 0.15, "analytical_fallback"

    bp_rp = pd.to_numeric(clean_wd_df.get("bp_rp"), errors="coerce")
    g_mag = pd.to_numeric(clean_wd_df.get("phot_g_mean_mag"), errors="coerce")
    w1 = pd.to_numeric(clean_wd_df.get("w1mpro"), errors="coerce")
    w2 = pd.to_numeric(clean_wd_df.get("w2mpro"), errors="coerce")
    g_w1 = g_mag - w1
    w1_w2 = w1 - w2

    valid = (
        np.isfinite(bp_rp)
        & np.isfinite(g_w1)
        & np.isfinite(w1_w2)
        & bp_rp.between(-0.6, 0.8)
        & w1_w2.between(-0.25, 0.20)
        & g_w1.between(-1.0, 2.5)
    )
    if int(np.sum(valid)) < 20:
        return 0.95, 0.15, "analytical_fallback"

    x = bp_rp.loc[valid].to_numpy(dtype=float)
    y = g_w1.loc[valid].to_numpy(dtype=float)
    res = scipy_stats.theilslopes(y, x)
    slope = float(res.slope)
    intercept = float(res.intercept)
    if not (math.isfinite(slope) and math.isfinite(intercept) and 0.2 <= slope <= 2.2):
        return 0.95, 0.15, "analytical_fallback"
    return round(slope, 4), round(intercept, 4), f"theil_sen_n{len(x)}"


def compute_ir_excess_metrics(
    *,
    phot_g_mean_mag: float | None,
    bp_rp: float | None,
    w1mpro: float | None,
    w2mpro: float | None,
    w1_err: float | None,
    w2_err: float | None,
    g_w1_slope: float = 0.95,
    g_w1_intercept: float = 0.15,
    w1_w2_phot: float = 0.0,
) -> dict[str, Any]:
    """Compute quantified WISE W1-W2 and Gaia-WISE IR-excess metrics (SPEC Section 4.1)."""
    g = _fval(phot_g_mean_mag)
    color = _fval(bp_rp)
    w1 = _fval(w1mpro)
    w2 = _fval(w2mpro)
    ew1_raw = _fval(w1_err)
    ew2_raw = _fval(w2_err)

    if any(v is None for v in (g, color, w1, w2, ew1_raw, ew2_raw)):
        nan = float("nan")
        return {
            "g_w1_phot": nan,
            "g_w2_phot": nan,
            "w1_minus_w2": nan,
            "g_minus_w1": nan,
            "g_minus_w2": nan,
            "delta_w1_w2": nan,
            "sigma_w1_w2": nan,
            "delta_g_w1": nan,
            "sigma_g_w1": nan,
            "delta_g_w2": nan,
            "sigma_g_w2": nan,
            "ir_excess_pass": False,
        }

    assert g is not None and color is not None and w1 is not None and w2 is not None
    assert ew1_raw is not None and ew2_raw is not None
    ew1 = max(ew1_raw, 0.0)
    ew2 = max(ew2_raw, 0.0)

    g_w1_phot = float(g_w1_slope) * color + float(g_w1_intercept)
    g_w2_phot = g_w1_phot + float(w1_w2_phot)

    w1_minus_w2 = w1 - w2
    g_minus_w1 = g - w1
    g_minus_w2 = g - w2

    delta_w1_w2 = w1_minus_w2 - float(w1_w2_phot)
    sigma_w1_w2 = delta_w1_w2 / math.sqrt(ew1 * ew1 + ew2 * ew2 + 0.03 * 0.03)

    delta_g_w1 = g_minus_w1 - g_w1_phot
    sigma_g_w1 = delta_g_w1 / math.sqrt(ew1 * ew1 + 0.05 * 0.05)

    delta_g_w2 = g_minus_w2 - g_w2_phot
    sigma_g_w2 = delta_g_w2 / math.sqrt(ew2 * ew2 + 0.05 * 0.05)

    ir_excess_pass = (
        (
            sigma_w1_w2 >= CUT_THRESHOLDS["sigma_w1_w2_min"]
            or sigma_g_w2 >= CUT_THRESHOLDS["sigma_g_w2_min"]
        )
        and (delta_g_w2 > CUT_THRESHOLDS["delta_g_w2_min"])
        and (w1_minus_w2 > CUT_THRESHOLDS["w1_minus_w2_min"])
    )

    return {
        "g_w1_phot": round(g_w1_phot, 4),
        "g_w2_phot": round(g_w2_phot, 4),
        "w1_minus_w2": round(w1_minus_w2, 4),
        "g_minus_w1": round(g_minus_w1, 4),
        "g_minus_w2": round(g_minus_w2, 4),
        "delta_w1_w2": round(delta_w1_w2, 4),
        "sigma_w1_w2": round(sigma_w1_w2, 4),
        "delta_g_w1": round(delta_g_w1, 4),
        "sigma_g_w1": round(sigma_g_w1, 4),
        "delta_g_w2": round(delta_g_w2, 4),
        "sigma_g_w2": round(sigma_g_w2, 4),
        "ir_excess_pass": bool(ir_excess_pass),
    }


def filter_gaia_neighbors(
    *,
    target_source_id: int | str,
    target_g_mag: float,
    target_ra_2016: float,
    target_dec_2016: float,
    neighbors: Iterable[dict[str, Any]] | pd.DataFrame,
    wise_ra: float | None = None,
    wise_dec: float | None = None,
) -> dict[str, Any]:
    """Check Gaia DR3 neighbor cones around both J2016.0 and WISE J2010.5 positions.

    Excludes target_source_id itself. Rejects if any neighbor within 6.0" has
    G_nb < 19.5 or G_nb < G_target + 3.0, or within 6.0"-8.0" has G_nb < G_target + 1.0.
    """
    rows = neighbors.to_dict("records") if isinstance(neighbors, pd.DataFrame) else list(neighbors)
    target_id_str = _format_source_id(target_source_id)
    c_gaia = SkyCoord(ra=float(target_ra_2016) * u.deg, dec=float(target_dec_2016) * u.deg, frame="icrs")
    c_wise = (
        SkyCoord(ra=float(wise_ra) * u.deg, dec=float(wise_dec) * u.deg, frame="icrs")
        if wise_ra is not None and wise_dec is not None
        else c_gaia
    )

    reasons: list[str] = []
    warnings: list[str] = []
    cleaned_neighbors: list[dict[str, Any]] = []

    for nb in rows:
        nb_id = _format_source_id(nb.get("source_id"))
        if nb_id and nb_id == target_id_str:
            continue

        nb_ra = _fval(nb.get("ra"))
        nb_dec = _fval(nb.get("dec"))
        sep_gaia = _fval(nb.get("sep_arcsec"))
        if nb_ra is not None and nb_dec is not None:
            c_nb = SkyCoord(ra=nb_ra * u.deg, dec=nb_dec * u.deg, frame="icrs")
            sep_g = float(c_gaia.separation(c_nb).arcsec)
            sep_w = float(c_wise.separation(c_nb).arcsec)
            sep = min(sep_g, sep_w)
        elif sep_gaia is not None:
            sep = sep_gaia
        else:
            continue

        g_nb = _fval(nb.get("phot_g_mean_mag", nb.get("mag")))
        cleaned_neighbors.append(
            {
                "source_id": nb_id,
                "sep_arcsec": round(sep, 3),
                "mag": g_nb,
                "ra": nb_ra,
                "dec": nb_dec,
            }
        )

        if sep <= CUT_THRESHOLDS["gaia_neighbor_reject_radius_arcsec"]:
            if g_nb is None or g_nb < CUT_THRESHOLDS["gaia_neighbor_reject_g_max"] or g_nb < float(target_g_mag) + CUT_THRESHOLDS["gaia_neighbor_reject_dg_max"]:
                reasons.append(f"gaia_blend_6arcsec(id={nb_id},sep={sep:.2f},G={g_nb})")
        elif sep <= CUT_THRESHOLDS["gaia_neighbor_warn_radius_arcsec"]:
            if g_nb is not None and g_nb < float(target_g_mag) + CUT_THRESHOLDS["gaia_neighbor_warn_dg_max"]:
                reasons.append(f"gaia_bright_neighbor_8arcsec(id={nb_id},sep={sep:.2f},G={g_nb})")
            else:
                warnings.append(f"gaia_neighbor_8arcsec(id={nb_id},sep={sep:.2f},G={g_nb})")

    return {
        "pass": len(reasons) == 0,
        "reasons": reasons,
        "warnings": warnings,
        "nearby_sources": cleaned_neighbors,
    }


def filter_optical_survey_neighbors(
    *,
    target_ra_2016: float,
    target_dec_2016: float,
    pmra_mas_yr: float | None,
    pmdec_mas_yr: float | None,
    parallax_mas: float | None,
    wise_ra: float,
    wise_dec: float,
    survey_sources: Iterable[dict[str, Any]] | pd.DataFrame,
    survey_epoch: float = 2012.0,
) -> dict[str, Any]:
    """Propagate target J2016.0 position to survey_epoch, exclude self (< 1.2"), and reject red blends.

    Rejects if any remaining source within 6.0" of the WISE centroid has (r - i > 0.8) or (r - z > 1.0).
    """
    rows = survey_sources.to_dict("records") if isinstance(survey_sources, pd.DataFrame) else list(survey_sources)
    ra_ep, dec_ep = propagate_coordinates(
        target_ra_2016,
        target_dec_2016,
        pmra_mas_yr=pmra_mas_yr,
        pmdec_mas_yr=pmdec_mas_yr,
        parallax_mas=parallax_mas,
        from_epoch=2016.0,
        to_epoch=survey_epoch,
    )
    c_target_ep = SkyCoord(ra=ra_ep * u.deg, dec=dec_ep * u.deg, frame="icrs")
    c_wise = SkyCoord(ra=float(wise_ra) * u.deg, dec=float(wise_dec) * u.deg, frame="icrs")

    self_excluded = 0
    red_blends: list[str] = []
    remaining_neighbors: list[dict[str, Any]] = []

    for src in rows:
        s_ra = _fval(src.get("ra", src.get("RAJ2000")))
        s_dec = _fval(src.get("dec", src.get("DEJ2000")))
        if s_ra is None or s_dec is None:
            continue

        c_src = SkyCoord(ra=s_ra * u.deg, dec=s_dec * u.deg, frame="icrs")
        sep_target_ep = float(c_target_ep.separation(c_src).arcsec)
        if sep_target_ep < CUT_THRESHOLDS["optical_self_exclude_arcsec"]:
            self_excluded += 1
            continue

        sep_wise = float(c_wise.separation(c_src).arcsec)
        r_mag = _fval(src.get("rmag", src.get("r_mag", src.get("dered_mag_r"))))
        i_mag = _fval(src.get("imag", src.get("i_mag", src.get("dered_mag_i"))))
        z_mag = _fval(src.get("zmag", src.get("z_mag", src.get("dered_mag_z"))))

        r_minus_i = (r_mag - i_mag) if (r_mag is not None and i_mag is not None) else _fval(src.get("r_minus_i"))
        r_minus_z = (r_mag - z_mag) if (r_mag is not None and z_mag is not None) else _fval(src.get("r_minus_z"))

        remaining_neighbors.append(
            {
                "ra": s_ra,
                "dec": s_dec,
                "sep_arcsec": round(sep_wise, 3),
                "mag": r_mag,
                "r_minus_i": round(r_minus_i, 3) if r_minus_i is not None else None,
                "r_minus_z": round(r_minus_z, 3) if r_minus_z is not None else None,
            }
        )

        if sep_wise <= CUT_THRESHOLDS["optical_red_blend_radius_arcsec"]:
            if (r_minus_i is not None and r_minus_i > CUT_THRESHOLDS["optical_red_ri_min"]) or (
                r_minus_z is not None and r_minus_z > CUT_THRESHOLDS["optical_red_rz_min"]
            ):
                red_blends.append(
                    f"red_optical_blend(sep={sep_wise:.2f},r-i={r_minus_i},r-z={r_minus_z})"
                )

    return {
        "pass": len(red_blends) == 0,
        "survey_epoch": float(survey_epoch),
        "target_propagated_ra": round(ra_ep, 8),
        "target_propagated_dec": round(dec_ep, 8),
        "self_excluded_count": self_excluded,
        "reasons": red_blends,
        "remaining_neighbors": remaining_neighbors,
    }


def classify_simbad_wd_match(simbad_rows: Iterable[dict[str, Any]] | pd.DataFrame) -> dict[str, Any]:
    """Classify SIMBAD cone-search results for a WD candidate."""
    rows = simbad_rows.to_dict("records") if isinstance(simbad_rows, pd.DataFrame) else list(simbad_rows)
    if not rows:
        return {
            "simbad_status": "NOT_IN_SIMBAD",
            "simbad_main_id": "",
            "simbad_otype": "",
            "simbad_sep_arcsec": "",
            "excluded": False,
        }

    def _sep_key(r: dict[str, Any]) -> float:
        s = _fval(r.get("sep_arcsec"))
        return s if s is not None else 999.0

    rows_sorted = sorted(rows, key=_sep_key)
    for row in rows_sorted:
        otype = _sval(row.get("otype"))
        main_id = _sval(row.get("main_id"))
        sep = _fval(row.get("sep_arcsec"))
        if otype in SIMBAD_EXCLUDED_OTYPES or any(
            otype.startswith(prefix) for prefix in ("CV", "DN", "NL", "AM", "EB", "EA", "EW", "SB", "Sy", "QSO", "AGN")
        ):
            return {
                "simbad_status": "KNOWN_OBJECT_EXCLUDED",
                "simbad_main_id": main_id,
                "simbad_otype": otype,
                "simbad_sep_arcsec": round(sep, 3) if sep is not None else "",
                "excluded": True,
            }

    closest = rows_sorted[0]
    c_otype = _sval(closest.get("otype"))
    c_id = _sval(closest.get("main_id"))
    c_sep = _fval(closest.get("sep_arcsec"))
    if c_otype in SIMBAD_WD_FRIENDLY_OTYPES or "WD" in c_otype:
        return {
            "simbad_status": "KNOWN_PLAIN_WD",
            "simbad_main_id": c_id,
            "simbad_otype": c_otype,
            "simbad_sep_arcsec": round(c_sep, 3) if c_sep is not None else "",
            "excluded": False,
        }

    return {
        "simbad_status": "KNOWN_PLAIN_WD" if c_otype == "" else "KNOWN_OBJECT_EXCLUDED",
        "simbad_main_id": c_id,
        "simbad_otype": c_otype,
        "simbad_sep_arcsec": round(c_sep, 3) if c_sep is not None else "",
        "excluded": c_otype != "",
    }


def classify_vizier_novelty(
    *,
    simbad_status: str,
    simbad_excluded: bool = False,
    gf21_pwd: float | None = None,
    debris_catalog_hits: Iterable[str] = (),
    simbad_debris_bib_hit: bool = False,
) -> tuple[str, bool]:
    """Classify novelty_status and whether the target is a KNOWN_DEBRIS_RECOVERED control."""
    hits = [h for h in debris_catalog_hits if _sval(h)]
    if simbad_excluded or simbad_status == "KNOWN_OBJECT_EXCLUDED":
        return "KNOWN_EXCLUDED", False
    if hits or simbad_debris_bib_hit:
        return "KNOWN_DEBRIS_RECOVERED", True
    if simbad_status == "NOT_IN_SIMBAD":
        return "NOVEL_CANDIDATE", False
    if gf21_pwd is not None and gf21_pwd > 0.75:
        return "KNOWN_WD_NEW_EXCESS", False
    return "KNOWN_WD_NEW_EXCESS", False


def route_wd_portal(
    *,
    has_ir_excess: bool,
    has_tess_dip: bool,
    bls_sde: float = 0.0,
    dip_snr: float = 0.0,
) -> tuple[str, str]:
    """Deterministic portal routing for Track 1 (SPEC Section 4.1)."""
    if has_tess_dip and float(bls_sde) >= CUT_THRESHOLDS["tess_bls_sde_min"]:
        sec = ["AAVSO_VSX"]
        if has_ir_excess:
            sec.append("BACKYARD_WORLDS_WD")
        return "EXOFOP_TESS_CTOI", ";".join(sec)

    if has_tess_dip and float(dip_snr) >= CUT_THRESHOLDS["tess_dip_snr_min"]:
        sec = ["EXOFOP_TESS_CTOI"]
        if has_ir_excess:
            sec.append("BACKYARD_WORLDS_WD")
        return "AAVSO_VSX", ";".join(sec)

    return "BACKYARD_WORLDS_WD", "NASA_DISK_DETECTIVE"


# ---------------------------------------------------------------------------
# Pure / Mockable Core Functions (Channel B: TESS Debris Dip Finder & Vetting)
# ---------------------------------------------------------------------------


def clean_tess_lightcurve(
    time_d: np.ndarray,
    pdcsap_flux: np.ndarray,
    *,
    sap_flux: np.ndarray | None = None,
    quality: np.ndarray | None = None,
    sap_bkg: np.ndarray | None = None,
    mom_centr1: np.ndarray | None = None,
    mom_centr2: np.ndarray | None = None,
) -> dict[str, np.ndarray | None]:
    """Clean TESS flux arrays: quality==0, finite, median-normalized, positive-only +5 sigma clipping."""
    t = np.asarray(time_d, dtype=float)
    pdc = np.asarray(pdcsap_flux, dtype=float)
    mask = np.isfinite(t) & np.isfinite(pdc) & (pdc > 0.0)

    if quality is not None:
        q = np.asarray(quality, dtype=float)
        mask &= np.isfinite(q) & (q == 0)

    t = t[mask]
    pdc = pdc[mask]
    if t.size == 0:
        return {
            "time": t,
            "pdcsap_flux": pdc,
            "sap_flux": None,
            "sap_bkg": None,
            "mom_centr1": None,
            "mom_centr2": None,
        }

    order = np.argsort(t)
    t = t[order]
    pdc = pdc[order]

    pdc_med = float(np.nanmedian(pdc))
    if pdc_med <= 0.0:
        pdc_med = 1.0
    pdc_norm = pdc / pdc_med

    mad = float(np.nanmedian(np.abs(pdc_norm - 1.0)))
    robust_std = max(1.4826 * mad, 1e-6)
    # Clip ONLY positive spikes > +5 sigma so negative transit dips are preserved
    keep_pos = pdc_norm <= (1.0 + 5.0 * robust_std)

    def _subset(arr: np.ndarray | None, normalize: bool = False) -> np.ndarray | None:
        if arr is None:
            return None
        sub = np.asarray(arr, dtype=float)[mask][order][keep_pos]
        if normalize:
            med = float(np.nanmedian(sub))
            if math.isfinite(med) and med > 0.0:
                sub = sub / med
        return sub

    return {
        "time": t[keep_pos],
        "pdcsap_flux": pdc_norm[keep_pos],
        "sap_flux": _subset(sap_flux, normalize=True),
        "sap_bkg": _subset(sap_bkg, normalize=False),
        "mom_centr1": _subset(mom_centr1, normalize=False),
        "mom_centr2": _subset(mom_centr2, normalize=False),
    }


def _sliding_boxcar_dip_search(
    time_d: np.ndarray,
    flux: np.ndarray,
    durations_hr: Iterable[float] = (0.10, 0.25, 0.5, 1.5, 4.0),
) -> dict[str, Any]:
    """Find single/aperiodic short-duration negative dips via sliding boxcar (6 min - 4 hr)."""
    t = np.asarray(time_d, dtype=float)
    f = np.asarray(flux, dtype=float)
    if t.size < 10:
        return {
            "dip_snr": 0.0,
            "dip_depth_ppm": 0.0,
            "dip_time_btjd": None,
            "dip_duration_hr": 0.0,
        }

    global_med = float(np.nanmedian(f))
    global_mad = float(np.nanmedian(np.abs(f - global_med)))
    global_sigma = max(1.4826 * global_mad, 1e-5)

    best: dict[str, Any] = {
        "dip_snr": 0.0,
        "dip_depth_ppm": 0.0,
        "dip_time_btjd": float(t[0]),
        "dip_duration_hr": 0.0,
    }

    for dur_hr in durations_hr:
        dur_d = float(dur_hr) / 24.0
        half_d = 0.5 * dur_d
        oot_half_d = max(4.0 * dur_d, 0.5)

        # Evaluate candidate centers at observed points below median
        cand_indices = np.where(f < global_med - 1.5 * global_sigma)[0]
        if cand_indices.size == 0:
            continue

        # De-densify consecutive points if many cadences exist
        step = max(1, len(cand_indices) // 400)
        for idx in cand_indices[::step]:
            t0 = t[idx]
            dt = np.abs(t - t0)
            in_mask = dt <= half_d
            n_in = int(np.sum(in_mask))
            if n_in < 2:
                continue

            oot_mask = (dt > half_d) & (dt <= oot_half_d)
            if int(np.sum(oot_mask)) >= 5:
                oot_vals = f[oot_mask]
                cont_med = float(np.nanmedian(oot_vals))
                oot_mad = float(np.nanmedian(np.abs(oot_vals - cont_med)))
                sigma_loc = max(1.4826 * oot_mad, 0.5 * global_sigma, 1e-5)
            else:
                cont_med = global_med
                sigma_loc = global_sigma

            in_mean = float(np.nanmean(f[in_mask]))
            depth = cont_med - in_mean
            if depth <= 0.0:
                continue

            depth_ppm = depth * 1.0e6
            snr = depth / (sigma_loc / math.sqrt(n_in))

            if snr > best["dip_snr"]:
                best = {
                    "dip_snr": float(snr),
                    "dip_depth_ppm": float(depth_ppm),
                    "dip_time_btjd": float(t0),
                    "dip_duration_hr": float(dur_hr),
                }

    return best


def analyze_tess_lightcurve(
    time_d: np.ndarray,
    pdcsap_flux: np.ndarray,
    *,
    sap_flux: np.ndarray | None = None,
    quality: np.ndarray | None = None,
    sap_bkg: np.ndarray | None = None,
    mom_centr1: np.ndarray | None = None,
    mom_centr2: np.ndarray | None = None,
    crowdsap: float | None = None,
    author: str = "SPOC",
    limited_metadata_flag: bool = False,
) -> dict[str, Any]:
    """Run BLS + short-duration boxcar dip search and independent TESS vetting metrics."""
    cleaned = clean_tess_lightcurve(
        time_d,
        pdcsap_flux,
        sap_flux=sap_flux,
        quality=quality,
        sap_bkg=sap_bkg,
        mom_centr1=mom_centr1,
        mom_centr2=mom_centr2,
    )
    t = cleaned["time"]
    pdc = cleaned["pdcsap_flux"]
    sap = cleaned["sap_flux"]
    bkg = cleaned["sap_bkg"]
    cx = cleaned["mom_centr1"]
    cy = cleaned["mom_centr2"]

    if t is None or t.size < 20:
        return {
            "detected": False,
            "pass": False,
            "reason": "insufficient_cadences",
            "author": author,
            "limited_metadata_flag": bool(limited_metadata_flag),
            "bls_period_d": 0.0,
            "bls_sde": 0.0,
            "dip_time_btjd": None,
            "dip_duration_hr": 0.0,
            "dip_depth_ppm": 0.0,
            "dip_snr": 0.0,
            "sap_pdc_ratio": None,
            "bkg_spike_sigma": "NA_NO_BKG_COL",
            "mom_dr_sigma": "NA_NO_CENTROID_COL",
            "crowdsap": crowdsap,
        }

    baseline_d = float(np.max(t) - np.min(t))
    max_period = min(15.0, max(0.2, 0.8 * baseline_d))
    min_period = 0.05
    bls_sde = 0.0
    bls_period = 0.0
    bls_t0 = float(t[0])
    bls_dur_d = 0.02
    bls_depth = 0.0

    if max_period > min_period + 0.05:
        bls = BoxLeastSquares(t, pdc)
        bands: list[tuple[np.ndarray, np.ndarray]] = []
        short_hi = min(0.40, max_period)
        if short_hi > min_period + 0.01:
            bands.append(
                (np.linspace(min_period, short_hi, 1200), np.array([0.004, 0.008, 0.015, 0.022], dtype=float))
            )
        if max_period > 0.42:
            bands.append(
                (
                    np.linspace(0.40, max_period, 1600),
                    np.array([0.004, 0.012, 0.03, 0.06, 0.12, 0.16], dtype=float),
                )
            )
        all_powers: list[np.ndarray] = []
        best_band_cand: tuple[float, float, float, float, float] | None = None  # (power_max, per, t0, dur, depth)
        for p_grid, durs in bands:
            valid_durs = durs[durs < 0.9 * float(np.min(p_grid))]
            if valid_durs.size == 0:
                continue
            res = bls.power(p_grid, valid_durs)
            pw = np.asarray(res.power, dtype=float)
            fin = np.isfinite(pw)
            if np.any(fin):
                all_powers.append(pw[fin])
                b_idx = int(np.nanargmax(pw))
                p_max = float(pw[b_idx])
                if best_band_cand is None or p_max > best_band_cand[0]:
                    best_band_cand = (
                        p_max,
                        float(res.period[b_idx]),
                        float(res.transit_time[b_idx]),
                        float(res.duration[b_idx]),
                        float(res.depth[b_idx]),
                    )
        if all_powers and best_band_cand is not None:
            p_vals = np.concatenate(all_powers)
            p_med = float(np.median(p_vals))
            p_std = max(float(np.std(p_vals)), 1e-9)
            bls_sde = float((best_band_cand[0] - p_med) / p_std)
            bls_period = best_band_cand[1]
            bls_t0 = best_band_cand[2]
            bls_dur_d = best_band_cand[3]
            bls_depth = best_band_cand[4]

    boxcar = _sliding_boxcar_dip_search(t, pdc, durations_hr=(0.10, 0.25, 0.5, 1.5, 4.0))

    # Choose primary event for local vetting (periodic BLS if strong, else boxcar single dip)
    bls_depth_ppm = max(0.0, bls_depth * 1.0e6)
    periodic_hit = (
        bls_sde >= CUT_THRESHOLDS["tess_bls_sde_min"]
        and bls_depth_ppm >= CUT_THRESHOLDS["tess_dip_depth_ppm_min"]
    )
    boxcar_hit = (
        boxcar["dip_snr"] >= CUT_THRESHOLDS["tess_dip_snr_min"]
        and boxcar["dip_depth_ppm"] >= CUT_THRESHOLDS["tess_dip_depth_ppm_min"]
    )

    if periodic_hit and bls_sde >= boxcar["dip_snr"]:
        # Folded phase window around transit
        phase = ((t - bls_t0 + 0.5 * bls_period) % bls_period) - 0.5 * bls_period
        in_mask = np.abs(phase) <= 0.5 * bls_dur_d
        oot_mask = (np.abs(phase) > 0.5 * bls_dur_d) & (np.abs(phase) <= max(4.0 * bls_dur_d, 0.25 * bls_period))
        dip_time = bls_t0
        dip_dur_hr = bls_dur_d * 24.0
        dip_depth_ppm = bls_depth_ppm
        dip_snr = max(bls_sde, boxcar["dip_snr"])
    else:
        dip_time = boxcar["dip_time_btjd"] if boxcar["dip_time_btjd"] is not None else float(t[0])
        dip_dur_hr = max(float(boxcar["dip_duration_hr"]), 0.25)
        dur_d = dip_dur_hr / 24.0
        dt = np.abs(t - dip_time)
        in_mask = dt <= 0.5 * dur_d
        oot_mask = (dt > 0.5 * dur_d) & (dt <= max(4.0 * dur_d, 0.5))
        dip_depth_ppm = float(boxcar["dip_depth_ppm"])
        dip_snr = float(boxcar["dip_snr"])

    if not np.any(oot_mask):
        oot_mask = ~in_mask

    detected = bool(periodic_hit or boxcar_hit)

    # 1. Normalized sap_pdc_ratio = depth_sap / depth_pdcsap
    sap_pdc_ratio: float | None = None
    if sap is not None and np.any(in_mask) and np.any(oot_mask):
        sap_in = sap[in_mask]
        sap_oot = sap[oot_mask]
        if np.any(np.isfinite(sap_in)) and np.any(np.isfinite(sap_oot)):
            depth_pdc = float(np.nanmedian(pdc[oot_mask]) - np.nanmean(pdc[in_mask]))
            depth_sap = float(np.nanmedian(sap_oot) - np.nanmean(sap_in))
            if depth_pdc > 1e-6:
                sap_pdc_ratio = round(depth_sap / depth_pdc, 4)

    # 2. bkg_spike_sigma
    bkg_spike_sigma: float | str = "NA_NO_BKG_COL"
    if bkg is not None and np.any(in_mask) and np.any(oot_mask):
        b_oot = bkg[oot_mask]
        b_in = bkg[in_mask]
        b_oot = b_oot[np.isfinite(b_oot)]
        b_in = b_in[np.isfinite(b_in)]
        if b_oot.size >= 3 and b_in.size >= 1:
            b_med = float(np.median(b_oot))
            b_mad = float(np.median(np.abs(b_oot - b_med)))
            b_sig = max(1.4826 * b_mad, float(np.std(b_oot)) * 0.5, 1e-6)
            bkg_spike_sigma = round((float(np.mean(b_in)) - b_med) / (b_sig / math.sqrt(b_in.size)), 4)

    # 3. Local mom_dr_sigma (in-transit centroid minus local +/- 0.5 d out-of-transit window)
    mom_dr_sigma: float | str = "NA_NO_CENTROID_COL"
    centroid_offset_px: np.ndarray | None = None
    if cx is not None and cy is not None and np.any(in_mask):
        local_oot = (np.abs(t - dip_time) <= 0.5) & (~in_mask) & np.isfinite(cx) & np.isfinite(cy)
        if np.sum(local_oot) < 5:
            local_oot = oot_mask & np.isfinite(cx) & np.isfinite(cy)
        if np.sum(local_oot) >= 3:
            cx0 = float(np.median(cx[local_oot]))
            cy0 = float(np.median(cy[local_oot]))
            centroid_offset_px = np.hypot(cx - cx0, cy - cy0)
            dr_oot = centroid_offset_px[local_oot]
            dr_in = centroid_offset_px[in_mask & np.isfinite(centroid_offset_px)]
            if dr_oot.size >= 3 and dr_in.size >= 1:
                dr_med = float(np.median(dr_oot))
                dr_mad = float(np.median(np.abs(dr_oot - dr_med)))
                dr_sig = max(1.4826 * dr_mad, 1e-4)
                mom_dr_sigma = round(
                    max(0.0, float(np.mean(dr_in)) - dr_med) / (dr_sig / math.sqrt(dr_in.size)),
                    4,
                )

    # Independent vetting pass/fail
    vet_reasons: list[str] = []
    if not detected:
        vet_reasons.append("no_significant_dip")
    if sap_pdc_ratio is not None and not (
        CUT_THRESHOLDS["tess_sap_pdc_ratio_min"] <= sap_pdc_ratio <= CUT_THRESHOLDS["tess_sap_pdc_ratio_max"]
    ):
        vet_reasons.append(f"sap_pdc_ratio_fail({sap_pdc_ratio})")
    if isinstance(bkg_spike_sigma, float) and abs(bkg_spike_sigma) >= CUT_THRESHOLDS["tess_bkg_spike_sigma_max"]:
        vet_reasons.append(f"bkg_spike_fail({bkg_spike_sigma})")
    if isinstance(mom_dr_sigma, float) and mom_dr_sigma >= CUT_THRESHOLDS["tess_mom_dr_sigma_max"]:
        vet_reasons.append(f"centroid_shift_fail({mom_dr_sigma})")
    if crowdsap is not None and float(crowdsap) < CUT_THRESHOLDS["tess_crowdsap_min"]:
        vet_reasons.append(f"crowdsap_low({crowdsap})")

    return {
        "detected": detected,
        "pass": detected and (len(vet_reasons) == 0),
        "reasons": vet_reasons,
        "author": author,
        "limited_metadata_flag": bool(limited_metadata_flag or (bkg_spike_sigma == "NA_NO_BKG_COL") or (mom_dr_sigma == "NA_NO_CENTROID_COL")),
        "bls_period_d": round(bls_period, 6),
        "bls_sde": round(bls_sde, 3),
        "dip_time_btjd": round(float(dip_time), 6) if dip_time is not None else None,
        "dip_duration_hr": round(float(dip_dur_hr), 3),
        "dip_depth_ppm": round(float(dip_depth_ppm), 1),
        "dip_snr": round(float(dip_snr), 3),
        "sap_pdc_ratio": sap_pdc_ratio,
        "bkg_spike_sigma": bkg_spike_sigma,
        "mom_dr_sigma": mom_dr_sigma,
        "crowdsap": round(float(crowdsap), 4) if crowdsap is not None else None,
        "cleaned": cleaned,
        "centroid_offset_px": centroid_offset_px,
    }


# ---------------------------------------------------------------------------
# Live Network Query Helpers (Gaia, IRSA, SIMBAD, VizieR, DataLab, MAST/TESS)
# ---------------------------------------------------------------------------


def _query_esa_gaia_clean_calibration(
    session: Any,
    queries_log: list[QueryRecord],
    errors: list[str],
) -> pd.DataFrame:
    adql = """
SELECT TOP 1500
  g.source_id, g.ra, g.dec, g.b, g.parallax, g.parallax_error, g.parallax_over_error,
  g.pmra, g.pmdec, g.phot_g_mean_mag, g.bp_rp, g.phot_bp_rp_excess_factor,
  g.ruwe, g.astrometric_excess_noise_sig, g.ipd_frac_multi_peak,
  a.designation AS wise_id, a.w1mpro, a.w2mpro, a.w1mpro_error, a.w2mpro_error,
  a.ph_qual, a.cc_flags, a.ext_flag
FROM gaiadr3.gaia_source AS g
JOIN gaiadr3.allwise_best_neighbour AS x ON g.source_id = x.source_id
JOIN gaiadr1.allwise_original_valid AS a ON x.original_ext_source_id = a.designation
WHERE g.parallax > 8.0
  AND g.parallax_over_error > 10.0
  AND ABS(g.b) > 15.0
  AND g.phot_g_mean_mag < 17.5
  AND g.ruwe < 1.4
  AND g.astrometric_excess_noise_sig < 2.0
  AND g.ipd_frac_multi_peak <= 2
  AND g.bp_rp IS NOT NULL
  AND g.bp_rp BETWEEN -0.6 AND 0.8
  AND g.phot_bp_rp_excess_factor BETWEEN (1.0 + 0.015 * g.bp_rp * g.bp_rp) AND (1.3 + 0.06 * g.bp_rp * g.bp_rp)
  AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) > (10.0 + 2.6 * g.bp_rp)
  AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) < 16.5
  AND x.angular_distance < 2.0
  AND a.ph_qual LIKE 'AA%'
  AND a.cc_flags LIKE '00%'
  AND a.ext_flag = 0
""".strip()
    try:
        df, meta = run_tap_sync(
            adql,
            GAIA_TAP_SYNC,
            fallback_endpoints=GAIA_TAP_FALLBACKS,
            session=session,
            return_meta=True,
        )
        queries_log.append(
            QueryRecord(
                name="gaia_dr3_wd_photospheric_calibration",
                endpoint=meta["endpoint"],
                adql_or_params=adql,
                rows_returned=meta["rows_returned"],
                elapsed_s=meta["elapsed_s"],
            )
        )
        return df
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        errors.append(f"gaia_dr3_wd_photospheric_calibration failed: {exc}")
        return pd.DataFrame()


def _query_esa_gaia_ir_excess_candidates(
    session: Any,
    queries_log: list[QueryRecord],
    errors: list[str],
) -> pd.DataFrame:
    # Use parallax shells to avoid sync TOP 2000 truncation and stay fast.
    shells = [
        ("plx_5_8", "g.parallax > 5.0 AND g.parallax <= 8.0"),
        ("plx_8_14", "g.parallax > 8.0 AND g.parallax <= 14.0"),
        ("plx_gt14", "g.parallax > 14.0"),
    ]
    frames: list[pd.DataFrame] = []
    for label, plx_clause in shells:
        adql = f"""
SELECT TOP 2000
  g.source_id, g.ra, g.dec, g.b, g.parallax, g.parallax_error, g.parallax_over_error,
  g.pmra, g.pmdec, g.phot_g_mean_mag, g.bp_rp, g.phot_bp_rp_excess_factor,
  g.ruwe, g.astrometric_excess_noise_sig, g.ipd_frac_multi_peak,
  a.designation AS wise_id, a.ra AS wise_ra, a.dec AS wise_dec,
  a.w1mpro, a.w2mpro, a.w1mpro_error, a.w2mpro_error,
  a.ph_qual, a.cc_flags, a.ext_flag, x.angular_distance
FROM gaiadr3.gaia_source AS g
JOIN gaiadr3.allwise_best_neighbour AS x ON g.source_id = x.source_id
JOIN gaiadr1.allwise_original_valid AS a ON x.original_ext_source_id = a.designation
WHERE {plx_clause}
  AND g.parallax_over_error > 10.0
  AND ABS(g.b) > 15.0
  AND g.phot_g_mean_mag < 18.5
  AND g.ruwe < 1.4
  AND g.astrometric_excess_noise_sig < 2.0
  AND g.ipd_frac_multi_peak <= 2
  AND g.bp_rp IS NOT NULL
  AND g.bp_rp BETWEEN -0.6 AND 0.8
  AND g.phot_bp_rp_excess_factor BETWEEN (1.0 + 0.015 * g.bp_rp * g.bp_rp) AND (1.3 + 0.06 * g.bp_rp * g.bp_rp)
  AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) > (10.0 + 2.6 * g.bp_rp)
  AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) < 16.5
  AND x.angular_distance < 2.5
  AND (a.ph_qual LIKE 'AA%' OR a.ph_qual LIKE 'AB%')
  AND a.cc_flags LIKE '00%'
  AND a.ext_flag = 0
  AND (a.w1mpro - a.w2mpro) > 0.25
  AND (g.phot_g_mean_mag - a.w2mpro) > (1.0 + 0.95 * g.bp_rp)
""".strip()
        try:
            df, meta = run_tap_sync(
                adql,
                GAIA_TAP_SYNC,
                fallback_endpoints=GAIA_TAP_FALLBACKS,
                session=session,
                return_meta=True,
            )
            queries_log.append(
                QueryRecord(
                    name=f"gaia_dr3_allwise_ir_excess_{label}",
                    endpoint=meta["endpoint"],
                    adql_or_params=adql,
                    rows_returned=meta["rows_returned"],
                    elapsed_s=meta["elapsed_s"],
                )
            )
            if not df.empty:
                frames.append(df)
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            errors.append(f"gaia_dr3_allwise_ir_excess_{label} failed: {exc}")

    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True).drop_duplicates(subset=["source_id"]).reset_index(drop=True)


def _query_bright_wds_for_tess(
    session: Any,
    queries_log: list[QueryRecord],
    errors: list[str],
    limit: int = 80,
) -> pd.DataFrame:
    adql = f"""
SELECT TOP {int(limit)}
  g.source_id, g.ra, g.dec, g.b, g.parallax, g.parallax_error, g.parallax_over_error,
  g.pmra, g.pmdec, g.phot_g_mean_mag, g.bp_rp, g.phot_bp_rp_excess_factor,
  g.ruwe, g.astrometric_excess_noise_sig, g.ipd_frac_multi_peak
FROM gaiadr3.gaia_source AS g
WHERE g.parallax > 5.0
  AND g.parallax_over_error > 10.0
  AND ABS(g.b) > 15.0
  AND g.phot_g_mean_mag < 16.5
  AND g.ruwe < 1.4
  AND g.astrometric_excess_noise_sig < 2.0
  AND g.ipd_frac_multi_peak <= 2
  AND g.bp_rp IS NOT NULL
  AND g.bp_rp BETWEEN -0.6 AND 0.8
  AND g.phot_bp_rp_excess_factor BETWEEN (1.0 + 0.015 * g.bp_rp * g.bp_rp) AND (1.3 + 0.06 * g.bp_rp * g.bp_rp)
  AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) > (10.0 + 2.6 * g.bp_rp)
  AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) < 16.5
ORDER BY g.phot_g_mean_mag ASC
""".strip()
    try:
        df, meta = run_tap_sync(
            adql,
            GAIA_TAP_SYNC,
            fallback_endpoints=GAIA_TAP_FALLBACKS,
            session=session,
            return_meta=True,
        )
        queries_log.append(
            QueryRecord(
                name="gaia_dr3_bright_wds_for_tess",
                endpoint=meta["endpoint"],
                adql_or_params=adql,
                rows_returned=meta["rows_returned"],
                elapsed_s=meta["elapsed_s"],
            )
        )
        return df
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        errors.append(f"gaia_dr3_bright_wds_for_tess failed: {exc}")
        return pd.DataFrame()


def _query_irsa_allwise_and_catwise(
    ra_deg: float,
    dec_deg: float,
    session: Any,
    errors: list[str] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rad_deg = 4.0 / 3600.0
    adql_aw = (
        "SELECT designation, ra, dec, w1mpro, w2mpro, w1sigmpro, w2sigmpro, "
        "ph_qual, cc_flags, ext_flg "
        "FROM allwise_p3as_psd "
        f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {rad_deg:.8f})) = 1"
    )
    adql_cw = (
        "SELECT source_name, ra, dec, w1mpro, w2mpro, w1sigmpro, w2sigmpro, "
        "ab_flags, cc_flags, pmra, pmdec "
        "FROM catwise_2020 "
        f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {rad_deg:.8f})) = 1"
    )
    aw_rows: list[dict[str, Any]] = []
    cw_rows: list[dict[str, Any]] = []
    try:
        df_aw = run_tap_sync(adql_aw, IRSA_TAP_SYNC, session=session, timeout=45.0)
        aw_rows = df_aw.to_dict("records")
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        _record_error(f"IRSA allwise_p3as_psd query failed at ({ra_deg:.5f}, {dec_deg:.5f}): {exc}", errors)
        aw_rows = []
    try:
        df_cw = run_tap_sync(adql_cw, IRSA_TAP_SYNC, session=session, timeout=45.0)
        cw_rows = df_cw.to_dict("records")
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        _record_error(f"IRSA catwise_2020 query failed at ({ra_deg:.5f}, {dec_deg:.5f}): {exc}", errors)
        cw_rows = []
    return aw_rows, cw_rows


def _query_gaia_neighbor_cone(ra_deg: float, dec_deg: float, radius_arcsec: float, session: Any) -> pd.DataFrame:
    rad_deg = float(radius_arcsec) / 3600.0
    adql = (
        "SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, pmra, pmdec "
        "FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {rad_deg:.8f}))"
    )
    return run_tap_sync(adql, GAIA_TAP_SYNC, fallback_endpoints=GAIA_TAP_FALLBACKS, session=session, timeout=45.0)


def _query_optical_survey_cone(
    ra_deg: float,
    dec_deg: float,
    radius_arcsec: float,
    session: Any,
    errors: list[str] | None = None,
) -> tuple[pd.DataFrame, float, str]:
    rad_deg = float(radius_arcsec) / 3600.0
    if dec_deg > -30.0:
        adql_ps1 = (
            "SELECT objID, RAJ2000 AS ra, DEJ2000 AS dec, gmag, rmag, imag, zmag "
            'FROM "II/349/ps1" '
            f"WHERE 1=CONTAINS(POINT('ICRS', RAJ2000, DEJ2000), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {rad_deg:.8f}))"
        )
        try:
            df = run_tap_sync(adql_ps1, VIZIER_TAP_SYNC, session=session, timeout=45.0)
            if not df.empty:
                return df, 2012.0, "PS1"
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            _record_error(f"VizieR PS1 optical cone query failed at ({ra_deg:.5f}, {dec_deg:.5f}): {exc}", errors)

    adql_ls = (
        "SELECT ls_id, ra, dec, dered_mag_g AS gmag, dered_mag_r AS rmag, dered_mag_z AS zmag "
        "FROM ls_dr10.tractor "
        f"WHERE q3c_radial_query(ra, dec, {ra_deg:.7f}, {dec_deg:.7f}, {rad_deg:.8f})"
    )
    try:
        df_ls = run_tap_sync(adql_ls, DATALAB_TAP_SYNC, session=session, timeout=45.0)
        return df_ls, 2019.0, "LS_DR10"
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        _record_error(f"DataLab LS-DR10 optical cone query failed at ({ra_deg:.5f}, {dec_deg:.5f}): {exc}", errors)
        return pd.DataFrame(), 2012.0, "NONE"


def _query_simbad_cone(
    ra_2016: float,
    dec_2016: float,
    ra_2000: float,
    dec_2000: float,
    radius_arcsec: float,
    session: Any,
    errors: list[str] | None = None,
) -> pd.DataFrame:
    rad_deg = float(radius_arcsec) / 3600.0
    frames: list[pd.DataFrame] = []
    epoch_failures: list[str] = []
    for label, ra_q, dec_q in (("J2016", ra_2016, dec_2016), ("J2000", ra_2000, dec_2000)):
        adql = (
            "SELECT oid, main_id, otype, ra, dec, "
            f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_q:.7f}, {dec_q:.7f})) * 3600.0 AS sep_arcsec "
            "FROM basic "
            f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_q:.7f}, {dec_q:.7f}, {rad_deg:.8f})) = 1"
        )
        try:
            df = run_tap_sync(
                adql,
                SIMBAD_TAP_SYNC,
                fallback_endpoints=SIMBAD_TAP_FALLBACKS,
                session=session,
                timeout=45.0,
            )
            if not df.empty:
                df["query_epoch"] = label
                frames.append(df)
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            msg = f"SIMBAD cone query ({label}) failed at ({ra_q:.5f}, {dec_q:.5f}): {exc}"
            epoch_failures.append(msg)
            _record_error(msg, errors)

    if not frames:
        empty_df = pd.DataFrame()
        if len(epoch_failures) >= 2:
            empty_df.attrs["simbad_query_failed"] = True
        return empty_df
    combined = pd.concat(frames, ignore_index=True)
    if "main_id" in combined.columns:
        combined = combined.sort_values("sep_arcsec", ascending=True).drop_duplicates(subset=["main_id"])
    return combined.reset_index(drop=True)


def check_simbad_debris_bib(
    simbad_rows: Iterable[dict[str, Any]] | pd.DataFrame,
    bib_rows: Iterable[dict[str, Any]] | pd.DataFrame | None = None,
) -> tuple[bool, dict[str, Any]]:
    """Evaluate SIMBAD bibliography & secondary otypes for prior debris/IR-excess WD identification."""
    s_rows = simbad_rows.to_dict("records") if isinstance(simbad_rows, pd.DataFrame) else list(simbad_rows)
    b_rows = (
        bib_rows.to_dict("records")
        if isinstance(bib_rows, pd.DataFrame)
        else (list(bib_rows) if bib_rows is not None else [])
    )

    matched_bibcodes: list[str] = []
    matched_keywords: list[str] = []

    for row in [*s_rows, *b_rows]:
        bib = _sval(row.get("bibcode"))
        if bib and bib in KNOWN_DEBRIS_BIBCODES and bib not in matched_bibcodes:
            matched_bibcodes.append(bib)
        title = _sval(row.get("title")).lower()
        if title and any(k in title for k in ("debris", "infrared excess", "dust disk", "dusty white dwarf", "circumstellar disk")):
            if bib and bib not in matched_bibcodes:
                matched_bibcodes.append(bib)
            matched_keywords.append(title[:80])

    hit = bool(matched_bibcodes or matched_keywords)
    return hit, {
        "debris_bib_hit": hit,
        "matched_bibcodes": matched_bibcodes,
        "matched_titles": matched_keywords[:5],
        "checked": bool(s_rows or b_rows),
    }


def _query_simbad_debris_bib(
    simbad_df: pd.DataFrame,
    session: Any,
    errors: list[str] | None = None,
) -> tuple[bool, dict[str, Any]]:
    """Query SIMBAD has_ref + ref for known debris-disk / IR-excess white dwarf publications."""
    if simbad_df.empty or "oid" not in simbad_df.columns:
        return check_simbad_debris_bib(simbad_df)

    oids = [str(int(float(v))) for v in simbad_df["oid"].dropna().tolist() if _fval(v) is not None]
    if not oids:
        return check_simbad_debris_bib(simbad_df)

    in_clause = ", ".join(oids[:10])
    adql = (
        "SELECT DISTINCT r.bibcode, r.title "
        "FROM has_ref AS hr "
        "JOIN ref AS r ON hr.oidbibref = r.oidbib "
        f"WHERE hr.oidref IN ({in_clause})"
    )
    try:
        bib_df = run_tap_sync(
            adql,
            SIMBAD_TAP_SYNC,
            fallback_endpoints=SIMBAD_TAP_FALLBACKS,
            session=session,
            timeout=30.0,
        )
        return check_simbad_debris_bib(simbad_df, bib_rows=bib_df)
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        _record_error(f"SIMBAD bibliography query failed for oids [{in_clause}]: {exc}", errors)
        return False, {
            "debris_bib_hit": False,
            "matched_bibcodes": [],
            "matched_titles": [],
            "checked": False,
            "error": str(exc),
        }


def _discover_vizier_tables(
    session: Any,
    errors: list[str] | None = None,
) -> dict[str, dict[str, str]]:
    """Resolve exact VizieR table names and coordinate columns for GF21 + debris WD catalogs."""
    targets = [GF21_VIZIER_CATALOG, *KNOWN_DEBRIS_VIZIER_CATALOGS]
    like_clauses = " OR ".join(f"table_name LIKE '{cat}%'" for cat in targets)
    adql = f"SELECT table_name FROM TAP_SCHEMA.tables WHERE {like_clauses}"
    resolved: dict[str, dict[str, str]] = {}
    try:
        df_tables = run_tap_sync(adql, VIZIER_TAP_SYNC, session=session, timeout=45.0)
        table_names = [str(x) for x in df_tables.get("table_name", [])]
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        _record_error(f"VizieR TAP_SCHEMA.tables discovery failed: {exc}", errors)
        return resolved

    for cat in targets:
        matches = [t for t in table_names if t.startswith(cat)]
        if not matches:
            continue
        # Prefer maincat / table1 / shortest match
        matches.sort(key=lambda t: (0 if ("main" in t or "table1" in t) else 1, len(t)))
        tname = matches[0]
        try:
            col_adql = f"SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name = '{tname}'"
            df_cols = run_tap_sync(col_adql, VIZIER_TAP_SYNC, session=session, timeout=30.0)
            cols = [str(c) for c in df_cols.get("column_name", [])]
            ra_col = next((c for c in ("RA_ICRS", "RAJ2000", "ra", "RA") if c in cols), "")
            dec_col = next((c for c in ("DE_ICRS", "DEJ2000", "dec", "DEC") if c in cols), "")
            pwd_col = next((c for c in ("Pwd", "pwd") if c in cols), "")
            if ra_col and dec_col:
                resolved[cat] = {
                    "table_name": tname,
                    "ra_col": ra_col,
                    "dec_col": dec_col,
                    "pwd_col": pwd_col,
                }
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            _record_error(f"VizieR column discovery failed for {tname}: {exc}", errors)
            continue
    return resolved


def _query_vizier_wd_and_debris(
    ra_2016: float,
    dec_2016: float,
    ra_2000: float,
    dec_2000: float,
    vizier_meta: dict[str, dict[str, str]],
    session: Any,
    errors: list[str] | None = None,
) -> tuple[float | None, list[str]]:
    rad_deg = 5.0 / 3600.0
    pwd_gf21: float | None = None
    debris_hits: list[str] = []

    for cat, info in vizier_meta.items():
        tname = info["table_name"]
        ra_c = info["ra_col"]
        dec_c = info["dec_col"]
        pwd_c = info.get("pwd_col", "")
        ra_q, dec_q = (ra_2016, dec_2016) if "ICRS" in ra_c else (ra_2000, dec_2000)
        sel = f'"{ra_c}" AS ra, "{dec_c}" AS dec' + (f', "{pwd_c}" AS pwd' if pwd_c else "")
        adql = (
            f'SELECT TOP 5 {sel} FROM "{tname}" '
            f"WHERE 1=CONTAINS(POINT('ICRS', \"{ra_c}\", \"{dec_c}\"), CIRCLE('ICRS', {ra_q:.7f}, {dec_q:.7f}, {rad_deg:.8f}))"
        )
        try:
            df = run_tap_sync(adql, VIZIER_TAP_SYNC, session=session, timeout=30.0)
            if df.empty:
                continue
            if cat == GF21_VIZIER_CATALOG:
                if "pwd" in df.columns:
                    pwd_gf21 = _fval(df.iloc[0]["pwd"])
            else:
                debris_hits.append(cat)
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            _record_error(f"VizieR cone query failed for {tname} at ({ra_q:.5f}, {dec_q:.5f}): {exc}", errors)
            continue
    return pwd_gf21, debris_hits


def _orient_fits_north_up_east_left(
    data2d: np.ndarray,
    header: Any,
    ra0_deg: float,
    dec0_deg: float,
    pixscale_arcsec: float,
) -> tuple[np.ndarray, Callable[[float, float], tuple[float, float]]]:
    """Re-orient a 2D FITS cutout to North-up (+y = +Dec), East-left (-x = +RA) for origin='lower'.

    Matches standard astronomical RGB JPEG cutouts after vertical flip (`[::-1, :, :]`), and returns
    a coordinate mapper `(ra_deg, dec_deg) -> (dx_arcsec, dy_arcsec)` aligned to the oriented array.
    """
    arr = np.asarray(data2d, dtype=float)
    h, w = arr.shape
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    cos_dec = max(0.05, math.cos(math.radians(dec0_deg)))

    if header is not None:
        try:
            wcs = WCS(header, naxis=2)
            if wcs.has_celestial:
                x0, y0 = wcs.world_to_pixel_values(ra0_deg, dec0_deg)
                xe, _ = wcs.world_to_pixel_values(ra0_deg + (1.0 / 3600.0) / cos_dec, dec0_deg)
                _, yn = wcs.world_to_pixel_values(ra0_deg, dec0_deg + (1.0 / 3600.0))
                flip_x = bool(xe > x0)
                flip_y = bool(yn < y0)
                if flip_x:
                    arr = arr[:, ::-1]
                if flip_y:
                    arr = arr[::-1, :]

                def _wcs_mapper(ra_val: float, dec_val: float) -> tuple[float, float]:
                    px, py = wcs.world_to_pixel_values(float(ra_val), float(dec_val))
                    if flip_x:
                        px = (w - 1.0) - float(px)
                    if flip_y:
                        py = (h - 1.0) - float(py)
                    return (float(px) - cx) * pixscale_arcsec, (float(py) - cy) * pixscale_arcsec

                return arr, _wcs_mapper
        except Exception:
            pass

        cd1 = _fval(header.get("CD1_1", header.get("CDELT1")))
        cd2 = _fval(header.get("CD2_2", header.get("CDELT2")))
        if cd1 is not None and cd1 > 0.0:
            arr = arr[:, ::-1]
        if cd2 is not None and cd2 < 0.0:
            arr = arr[::-1, :]

    def _east_left_tangent_mapper(ra_val: float, dec_val: float) -> tuple[float, float]:
        dra = ((float(ra_val) - ra0_deg + 180.0) % 360.0 - 180.0) * cos_dec * 3600.0
        ddec = (float(dec_val) - dec0_deg) * 3600.0
        return -dra, ddec

    return arr, _east_left_tangent_mapper


def _fetch_and_evaluate_cutouts(
    *,
    cand_id: str,
    ra_2016: float,
    dec_2016: float,
    pmra: float | None,
    pmdec: float | None,
    parallax: float | None,
    wise_ra: float | None,
    wise_dec: float | None,
    metrics_box: str,
    nearby_sources: list[dict[str, Any]],
    cutouts_dir: Path,
    session: Any,
) -> tuple[dict[str, Any], str]:
    """Download multi-band cutouts, evaluate pixel artifact rubric, and render 4-panel PNG."""
    panels: list[dict[str, Any]] = []
    rubric_result: dict[str, Any] = {
        "pass": False,
        "mode": "point_source",
        "checks": {},
        "notes": "No optical cutout available",
    }

    cos_dec = max(0.05, math.cos(math.radians(dec_2016)))

    def _east_left_offset(ra_val: float, dec_val: float) -> tuple[float, float]:
        dra = ((float(ra_val) - ra_2016 + 180.0) % 360.0 - 180.0) * cos_dec * 3600.0
        ddec = (float(dec_val) - dec_2016) * 3600.0
        return -dra, ddec

    gaia_ch = {"dx_arcsec": 0.0, "dy_arcsec": 0.0, "marker": "+", "color": "lime", "size": 12, "label": "Gaia J2016"}
    wise_dx, wise_dy = _east_left_offset(wise_ra, wise_dec) if (wise_ra is not None and wise_dec is not None) else (0.0, 0.0)
    wise_ch = {"dx_arcsec": wise_dx, "dy_arcsec": wise_dy, "marker": "x", "color": "cyan", "size": 10, "label": "WISE"}
    wise_beam = {"dx_arcsec": wise_dx, "dy_arcsec": wise_dy, "radius_arcsec": 6.0, "color": "yellow", "linestyle": "--", "label": "6\" WISE PSF"}

    # Panel 1: Optical LS-DR10 or PS1
    optical_fits_arr: np.ndarray | None = None
    optical_pixscale = 0.262
    try:
        ls_fits = fetch_legacysurvey_fits(ra_2016, dec_2016, layer="ls-dr10", size=96, pixscale=0.262, bands="grz", session=session)
        ls_data = np.asarray(ls_fits["data"], dtype=float)
        if ls_data.ndim == 3 and ls_data.shape[0] >= 2:
            raw_opt = ls_data[1]  # r-band
        else:
            raw_opt = ls_data
        optical_pixscale = float(ls_fits["pixscale"])
        optical_fits_arr, _ = _orient_fits_north_up_east_left(
            raw_opt, ls_fits.get("header"), ra_2016, dec_2016, optical_pixscale
        )
        ls_jpg = fetch_legacysurvey_jpeg(ra_2016, dec_2016, layer="ls-dr10", size=96, pixscale=0.262, session=session)
        # Standard top-down RGB JPEG (row 0 = North, East-left) -> flip vertically for origin='lower'
        rgb_oriented = np.asarray(ls_jpg["image"])[::-1, :, :]
        panels.append(
            {
                "title": "LS-DR10 Optical (grz)",
                "data": rgb_oriented,
                "pixscale_arcsec": 0.262,
                "crosshairs": [gaia_ch],
                "circles": [wise_beam],
            }
        )
    except SandboxNetworkBlockedError:
        raise
    except Exception as ls_exc:
        try:
            ps1_f = fetch_ps1_cutout(ra_2016, dec_2016, filters="r", size_px=96, output_format="fits", session=session)
            optical_pixscale = float(ps1_f["pixscale"])
            optical_fits_arr, _ = _orient_fits_north_up_east_left(
                np.asarray(ps1_f["data"], dtype=float), ps1_f.get("header"), ra_2016, dec_2016, optical_pixscale
            )
            ps1_rgb = fetch_ps1_cutout(ra_2016, dec_2016, filters="gri", size_px=96, output_format="jpeg", session=session)
            ps1_oriented = np.asarray(ps1_rgb["image"])[::-1, :, :]
            panels.append(
                {
                    "title": "PS1 Optical (gri)",
                    "data": ps1_oriented,
                    "pixscale_arcsec": 0.25,
                    "crosshairs": [gaia_ch],
                    "circles": [wise_beam],
                }
            )
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            _record_error(f"{cand_id} optical cutout fetch failed (LS={ls_exc}; PS1={exc})")
            panels.append(
                {
                    "title": "Optical (unavailable)",
                    "data": np.zeros((64, 64), dtype=float),
                    "pixscale_arcsec": 0.262,
                    "crosshairs": [gaia_ch],
                    "metrics_box": f"Opt err: {str(exc)[:40]}",
                }
            )

    if optical_fits_arr is not None and np.any(np.isfinite(optical_fits_arr)):
        rubric_result = evaluate_cutout_rubric(
            optical_fits_arr,
            optical_pixscale,
            mode="point_source",
            nearby_sources=nearby_sources,
            psf_fwhm_arcsec=1.3,
        )

    # Panel 2: DSS2 Red (WCS oriented North-up, East-left for origin='lower')
    try:
        dss = fetch_dss2_fits(ra_2016, dec_2016, size_arcmin=1.0, pixels=60, survey="DSS2 Red", session=session)
        ep = float(dss["epoch_year"])
        dss_pix = float(dss["pixscale"])
        dss_arr, dss_mapper = _orient_fits_north_up_east_left(
            np.asarray(dss["data"], dtype=float), dss.get("header"), ra_2016, dec_2016, dss_pix
        )
        ra_ep, dec_ep = propagate_coordinates(
            ra_2016,
            dec_2016,
            pmra_mas_yr=pmra,
            pmdec_mas_yr=pmdec,
            parallax_mas=parallax,
            from_epoch=2016.0,
            to_epoch=ep,
        )
        g_dx_d, g_dy_d = dss_mapper(ra_2016, dec_2016)
        ep_dx, ep_dy = dss_mapper(ra_ep, dec_ep)
        panels.append(
            {
                "title": f"DSS2 Red (ep={ep:.1f})",
                "data": dss_arr,
                "pixscale_arcsec": dss_pix,
                "cmap": "gray",
                "crosshairs": [
                    {"dx_arcsec": g_dx_d, "dy_arcsec": g_dy_d, "marker": "+", "color": "lime", "size": 12, "label": "Gaia J2016"},
                    {"dx_arcsec": ep_dx, "dy_arcsec": ep_dy, "marker": "o", "color": "orange", "size": 7, "label": f"Pred {ep:.1f}"},
                ],
            }
        )
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        _record_error(f"{cand_id} DSS2 cutout fetch failed: {exc}")
        panels.append(
            {
                "title": "DSS2 Red (unavailable)",
                "data": np.zeros((60, 60), dtype=float),
                "pixscale_arcsec": 1.0,
                "crosshairs": [gaia_ch],
            }
        )

    # Panels 3 & 4: unWISE W1 and W2 (WCS oriented North-up, East-left for origin='lower')
    try:
        uw = fetch_unwise_cutout(ra_2016, dec_2016, bands="12", size=32, version="neo7", session=session)
        uw_pix = float(uw["pixscale"])
        uw_headers = uw.get("headers") or {}
        w1_raw = uw["bands"].get("W1")
        w2_raw = uw["bands"].get("W2")

        if w1_raw is not None:
            w1_arr, w1_mapper = _orient_fits_north_up_east_left(
                np.asarray(w1_raw, dtype=float), uw_headers.get("W1"), ra_2016, dec_2016, uw_pix
            )
        else:
            w1_arr = np.zeros((32, 32), dtype=float)
            w1_mapper = _east_left_offset

        if w2_raw is not None:
            w2_arr, w2_mapper = _orient_fits_north_up_east_left(
                np.asarray(w2_raw, dtype=float), uw_headers.get("W2"), ra_2016, dec_2016, uw_pix
            )
        else:
            w2_arr = np.zeros((32, 32), dtype=float)
            w2_mapper = _east_left_offset

        g_dx1, g_dy1 = w1_mapper(ra_2016, dec_2016)
        w_dx1, w_dy1 = w1_mapper(wise_ra, wise_dec) if (wise_ra is not None and wise_dec is not None) else (g_dx1, g_dy1)
        g_dx2, g_dy2 = w2_mapper(ra_2016, dec_2016)
        w_dx2, w_dy2 = w2_mapper(wise_ra, wise_dec) if (wise_ra is not None and wise_dec is not None) else (g_dx2, g_dy2)

        panels.append(
            {
                "title": "unWISE W1 (3.4 um)",
                "data": w1_arr,
                "pixscale_arcsec": uw_pix,
                "cmap": "magma",
                "crosshairs": [
                    {"dx_arcsec": g_dx1, "dy_arcsec": g_dy1, "marker": "+", "color": "lime", "size": 12, "label": "Gaia J2016"},
                    {"dx_arcsec": w_dx1, "dy_arcsec": w_dy1, "marker": "x", "color": "cyan", "size": 10, "label": "WISE"},
                ],
                "circles": [
                    {"dx_arcsec": w_dx1, "dy_arcsec": w_dy1, "radius_arcsec": 6.0, "color": "yellow", "linestyle": "--", "label": "6\" WISE PSF"}
                ],
            }
        )
        panels.append(
            {
                "title": "unWISE W2 (4.6 um)",
                "data": w2_arr,
                "pixscale_arcsec": uw_pix,
                "cmap": "magma",
                "crosshairs": [
                    {"dx_arcsec": g_dx2, "dy_arcsec": g_dy2, "marker": "+", "color": "lime", "size": 12, "label": "Gaia J2016"},
                    {"dx_arcsec": w_dx2, "dy_arcsec": w_dy2, "marker": "x", "color": "cyan", "size": 10, "label": "WISE"},
                ],
                "circles": [
                    {"dx_arcsec": w_dx2, "dy_arcsec": w_dy2, "radius_arcsec": 6.0, "color": "yellow", "linestyle": "--", "label": "6\" WISE PSF"}
                ],
                "metrics_box": metrics_box,
            }
        )
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        _record_error(f"{cand_id} unWISE cutout fetch failed: {exc}")
        for bname, box in (("unWISE W1", None), ("unWISE W2", metrics_box)):
            panels.append(
                {
                    "title": f"{bname} (unavailable)",
                    "data": np.zeros((32, 32), dtype=float),
                    "pixscale_arcsec": 2.75,
                    "crosshairs": [gaia_ch, wise_ch],
                    "circles": [wise_beam],
                    "metrics_box": box,
                }
            )

    out_png = cutouts_dir / f"{cand_id}_cutout.png"
    plot_multipanel_cutout(
        panels,
        out_png,
        title=f"{cand_id} | Rubric: {rubric_result.get('notes', 'NA')}",
    )
    return rubric_result, str(out_png)


def _fetch_tess_lightcurve_for_target(
    ra_deg: float,
    dec_deg: float,
) -> dict[str, Any] | None:
    """Search and download TESS light curve via lightkurve preferring SPOC -> TESS-SPOC -> QLP/ELEANOR."""
    import lightkurve as lk  # noqa: WPS433

    coord = SkyCoord(ra=float(ra_deg) * u.deg, dec=float(dec_deg) * u.deg, frame="icrs")
    for author, limited in (("SPOC", False), ("TESS-SPOC", False), ("QLP", True), ("ELEANOR", True)):
        try:
            sr = lk.search_lightcurve(coord, radius=10.0 * u.arcsec, mission="TESS", author=author)
            if sr is None or len(sr) == 0:
                continue
            lc_collection = sr[:3].download_all(download_dir=str(LIGHTKURVE_CACHE_DIR))
            if lc_collection is None or len(lc_collection) == 0:
                continue
            lc = lc_collection[0] if len(lc_collection) == 1 else lc_collection.stitch()

            time_vals = np.asarray(lc.time.value, dtype=float)
            cols = {c.lower(): c for c in lc.colnames}

            pdc_col = cols.get("pdcsap_flux") or cols.get("flux")
            if pdc_col is None:
                continue
            pdc_vals = np.asarray(lc[pdc_col].value, dtype=float)
            sap_vals = np.asarray(lc[cols["sap_flux"]].value, dtype=float) if "sap_flux" in cols else None
            qual_vals = np.asarray(lc[cols["quality"]].value, dtype=float) if "quality" in cols else None
            bkg_vals = np.asarray(lc[cols["sap_bkg"]].value, dtype=float) if "sap_bkg" in cols else None
            cx_vals = np.asarray(lc[cols["mom_centr1"]].value, dtype=float) if "mom_centr1" in cols else None
            cy_vals = np.asarray(lc[cols["mom_centr2"]].value, dtype=float) if "mom_centr2" in cols else None

            crowdsap = _fval(lc.meta.get("CROWDSAP")) if hasattr(lc, "meta") and isinstance(lc.meta, dict) else None
            tic_id = str(lc.meta.get("TICID", "")) if hasattr(lc, "meta") and isinstance(lc.meta, dict) else ""
            if not tic_id and hasattr(sr, "target_name"):
                tic_id = str(sr.target_name[0])

            return {
                "tic_id": tic_id,
                "author": author,
                "limited_metadata_flag": limited,
                "time": time_vals,
                "pdcsap_flux": pdc_vals,
                "sap_flux": sap_vals,
                "quality": qual_vals,
                "sap_bkg": bkg_vals,
                "mom_centr1": cx_vals,
                "mom_centr2": cy_vals,
                "crowdsap": crowdsap,
            }
        except Exception as exc:
            msg = str(exc).lower()
            if "not allowed by policy" in msg or "403" in msg and "policy" in msg:
                raise SandboxNetworkBlockedError(f"Sandbox blocked MAST/TESS download: {exc}") from exc
            continue
    return None


# ---------------------------------------------------------------------------
# End-to-End Track Orchestrator (run_track & main)
# ---------------------------------------------------------------------------


def _build_candidate_record(
    *,
    cand_id: str,
    gaia_row: dict[str, Any],
    wise_norm: dict[str, Any],
    ir_metrics: dict[str, Any] | None,
    catwise_info: dict[str, Any] | None,
    catwise_name: str,
    simbad_info: dict[str, Any],
    novelty_status: str,
    target_portal: str,
    secondary_portals: str,
    cutout_png_path: str,
    lightcurve_png_path: str,
    rubric_result: dict[str, Any],
    vetting_status: str,
    tess_res: dict[str, Any] | None,
    tic_id: str,
    gf21_pwd: float | None,
) -> CandidateRecord:
    ra_deg = float(gaia_row["ra"])
    dec_deg = float(gaia_row["dec"])
    plx = float(gaia_row["parallax"])
    plx_err = _fval(gaia_row.get("parallax_error"))
    pmra = _fval(gaia_row.get("pmra"))
    pmdec = _fval(gaia_row.get("pmdec"))
    g_mag = float(gaia_row["phot_g_mean_mag"])
    bp_rp = float(gaia_row["bp_rp"])
    abs_g = compute_abs_g_mag(g_mag, plx)

    sec_ids: list[str] = []
    wise_id = _sval(wise_norm.get("designation", wise_norm.get("wise_id")))
    if wise_id:
        sec_ids.append(f"AllWISE:{wise_id}")
    if catwise_name:
        sec_ids.append(f"CatWISE2020:{catwise_name}")
    if tic_id:
        sec_ids.append(f"TIC:{tic_id}")

    has_ir = bool(ir_metrics and ir_metrics.get("ir_excess_pass"))
    has_dip = bool(tess_res and tess_res.get("detected"))

    extra = {
        "gaia_source_id": _format_source_id(gaia_row["source_id"]),
        "wise_designation": wise_id,
        "catwise_source_name": catwise_name,
        "tic_id": tic_id,
        "parallax_mas": round(plx, 4),
        "parallax_error_mas": round(plx_err, 4) if plx_err is not None else "",
        "distance_pc": round(1000.0 / plx, 2),
        "pmra_mas_yr": round(pmra, 3) if pmra is not None else "",
        "pmdec_mas_yr": round(pmdec, 3) if pmdec is not None else "",
        "phot_g_mean_mag": round(g_mag, 4),
        "bp_rp": round(bp_rp, 4),
        "abs_g_mag": round(abs_g, 4),
        "ruwe": round(float(gaia_row["ruwe"]), 4),
        "w1mpro": _fval(wise_norm.get("w1mpro")) or "",
        "w2mpro": _fval(wise_norm.get("w2mpro")) or "",
        "w1_err": _fval(wise_norm.get("w1_err")) or "",
        "w2_err": _fval(wise_norm.get("w2_err")) or "",
        "w1_minus_w2": ir_metrics["w1_minus_w2"] if ir_metrics else "",
        "g_minus_w2": ir_metrics["g_minus_w2"] if ir_metrics else "",
        "delta_w1_w2": ir_metrics["delta_w1_w2"] if ir_metrics else "",
        "sigma_w1_w2": ir_metrics["sigma_w1_w2"] if ir_metrics else "",
        "delta_g_w1": ir_metrics["delta_g_w1"] if ir_metrics else "",
        "sigma_g_w1": ir_metrics["sigma_g_w1"] if ir_metrics else "",
        "delta_g_w2": ir_metrics["delta_g_w2"] if ir_metrics else "",
        "sigma_g_w2": ir_metrics["sigma_g_w2"] if ir_metrics else "",
        "allwise_sep_arcsec": round(_fval(gaia_row.get("angular_distance")) or 0.0, 4) if _fval(gaia_row.get("angular_distance")) is not None else "",
        "catwise_sep_arcsec": catwise_info["sep_arcsec"] if (catwise_info and catwise_info.get("sep_arcsec") is not None) else "",
        "channel_a_ir_excess": has_ir,
        "channel_b_tess_dip": has_dip,
        "tess_author": tess_res.get("author", "") if tess_res else "",
        "tess_limited_metadata": tess_res.get("limited_metadata_flag", False) if tess_res else False,
        "bls_period_d": tess_res.get("bls_period_d", "") if tess_res else "",
        "bls_sde": tess_res.get("bls_sde", "") if tess_res else "",
        "dip_time_btjd": tess_res.get("dip_time_btjd", "") if (tess_res and tess_res.get("dip_time_btjd") is not None) else "",
        "dip_duration_hr": tess_res.get("dip_duration_hr", "") if tess_res else "",
        "dip_depth_ppm": tess_res.get("dip_depth_ppm", "") if tess_res else "",
        "dip_snr": tess_res.get("dip_snr", "") if tess_res else "",
        "sap_pdc_ratio": tess_res.get("sap_pdc_ratio", "") if (tess_res and tess_res.get("sap_pdc_ratio") is not None) else "",
        "bkg_spike_sigma": tess_res.get("bkg_spike_sigma", "") if tess_res else "",
        "mom_dr_sigma": tess_res.get("mom_dr_sigma", "") if tess_res else "",
        "crowdsap": tess_res.get("crowdsap", "") if (tess_res and tess_res.get("crowdsap") is not None) else "",
        "gf21_pwd": round(gf21_pwd, 4) if gf21_pwd is not None else "",
    }

    return CandidateRecord.from_coordinates(
        candidate_id=cand_id,
        track=TRACK_NAME,
        coord_epoch="J2016.0",
        ra_deg=ra_deg,
        dec_deg=dec_deg,
        primary_catalog_id=f"Gaia DR3 {_format_source_id(gaia_row['source_id'])}",
        pmra_mas_yr=pmra,
        pmdec_mas_yr=pmdec,
        parallax_mas=plx,
        secondary_catalog_ids="; ".join(sec_ids),
        simbad_status=simbad_info["simbad_status"],
        simbad_main_id=simbad_info["simbad_main_id"],
        simbad_otype=simbad_info["simbad_otype"],
        simbad_sep_arcsec=simbad_info["simbad_sep_arcsec"],
        novelty_status=novelty_status,
        target_portal=target_portal,
        secondary_portals=secondary_portals,
        cutout_png_path=cutout_png_path,
        lightcurve_png_path=lightcurve_png_path,
        artifact_rubric_pass=bool(rubric_result.get("pass", False)),
        artifact_rubric_notes=str(rubric_result.get("notes", "")),
        vetting_status=vetting_status,
        extra_fields=extra,
    )


def run_track(
    output_dir: Path | str | None = None,
    max_candidates: int | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Run Track 1 (Channel A: Gaia x WISE IR-excess WDs; Channel B: TESS WD dips)."""
    configure_matplotlib_agg()
    out_dir = Path(output_dir) if output_dir is not None else TRACK_OUTPUT_DIRS[TRACK_NAME]
    cutouts_dir = out_dir / "cutouts"
    lightcurves_dir = out_dir / "lightcurves"
    out_dir.mkdir(parents=True, exist_ok=True)
    cutouts_dir.mkdir(parents=True, exist_ok=True)
    lightcurves_dir.mkdir(parents=True, exist_ok=True)

    funnel_path = out_dir / "query_funnel.json"
    raw_csv_path = out_dir / "raw_candidates.csv"
    vetted_csv_path = out_dir / "vetted_candidates.csv"
    audit_json_path = out_dir / "vetting_audit.json"

    queries_log: list[QueryRecord] = []
    funnel_steps: list[FunnelStep] = []
    errors: list[str] = []
    raw_records: list[CandidateRecord] = []
    vetted_records: list[CandidateRecord] = []
    audit_records: list[VettingAuditRecord] = []

    if dry_run:
        funnel_steps.append(
            FunnelStep(step="dry_run", criterion="Dry-run mode enabled (no network queries)", count_in=0, count_out=0, rejected=0)
        )
        funnel = QueryFunnel(
            track=TRACK_NAME,
            queries=[],
            funnel_steps=funnel_steps,
            cut_thresholds=dict(CUT_THRESHOLDS),
            final_vetted_count=0,
            known_recovered_count=0,
            errors=[],
        )
        audit = VettingAudit(track=TRACK_NAME, records=[])
        write_query_funnel(funnel, funnel_path)
        write_candidates_csv([], raw_csv_path, extra_columns=WD_EXTRA_COLUMNS, require_vetted=False)
        write_candidates_csv([], vetted_csv_path, extra_columns=WD_EXTRA_COLUMNS, require_vetted=True)
        write_vetting_audit(audit, audit_json_path)
        return TrackResult(
            track=TRACK_NAME,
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
    err_token = _ACTIVE_ERRORS.set(errors)

    # ------------------------------------------------------------------
    # Channel A: Gaia DR3 x AllWISE / CatWISE2020 IR-Excess White Dwarfs
    # ------------------------------------------------------------------
    try:
        cal_df = _query_esa_gaia_clean_calibration(session, queries_log, errors)
        g_w1_slope, g_w1_intercept, locus_method = fit_photospheric_g_w1_locus(cal_df)

        cand_df = _query_esa_gaia_ir_excess_candidates(session, queries_log, errors)
        count_gaia_raw = int(len(cand_df))
        if not cand_df.empty:
            cand_df = filter_gaia_wd_dataframe(cand_df)
            cand_df = normalize_wise_columns(cand_df, source="esa")
        count_gaia_clean = int(len(cand_df))
        funnel_steps.append(
            FunnelStep(
                step="channel_a_gaia_wd_allwise_quality",
                criterion="Gaia WD CMD + quality + AllWISE AA/AB cc=00 ext=0",
                count_in=count_gaia_raw,
                count_out=count_gaia_clean,
                rejected=max(0, count_gaia_raw - count_gaia_clean),
            )
        )

        ir_survivor_rows: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]] = []
        if not cand_df.empty:
            for _, row_s in cand_df.iterrows():
                row_d = row_s.to_dict()
                aw_ok, _ = allwise_quality_ok(row_d)
                if not aw_ok:
                    continue
                ir_m = compute_ir_excess_metrics(
                    phot_g_mean_mag=float(row_d["phot_g_mean_mag"]),
                    bp_rp=float(row_d["bp_rp"]),
                    w1mpro=float(row_d["w1mpro"]),
                    w2mpro=float(row_d["w2mpro"]),
                    w1_err=float(row_d["w1_err"]),
                    w2_err=float(row_d["w2_err"]),
                    g_w1_slope=g_w1_slope,
                    g_w1_intercept=g_w1_intercept,
                )
                if ir_m["ir_excess_pass"]:
                    ir_survivor_rows.append((row_d, normalize_wise_columns(row_d, source="esa"), ir_m))

        # Sort by sigma_g_w2 + sigma_w1_w2 descending
        ir_survivor_rows.sort(
            key=lambda item: float(item[2]["sigma_g_w2"]) + float(item[2]["sigma_w1_w2"]),
            reverse=True,
        )
        funnel_steps.append(
            FunnelStep(
                step="channel_a_ir_excess_cut",
                criterion=f"(sigma_w1_w2>=4 or sigma_g_w2>=5) & delta_g_w2>1.2 & W1-W2>0.25 [{locus_method}]",
                count_in=count_gaia_clean,
                count_out=len(ir_survivor_rows),
                rejected=max(0, count_gaia_clean - len(ir_survivor_rows)),
            )
        )

        # Discover VizieR tables once
        vizier_meta = _discover_vizier_tables(session)

        eval_cap = max_candidates if max_candidates is not None else 30
        ir_to_evaluate = ir_survivor_rows[:eval_cap]
        evaluated_source_ids: set[str] = set()
        channel_a_vetted_pool: list[dict[str, Any]] = []

        for row_d, wise_norm, ir_m in ir_to_evaluate:
            src_id = _format_source_id(row_d["source_id"])
            evaluated_source_ids.add(src_id)
            cand_id = f"WD_GaiaDR3_{src_id}"
            ra_2016 = float(row_d["ra"])
            dec_2016 = float(row_d["dec"])
            pmra = _fval(row_d.get("pmra"))
            pmdec = _fval(row_d.get("pmdec"))
            plx = float(row_d["parallax"])
            g_mag = float(row_d["phot_g_mean_mag"])
            wise_ra = _fval(row_d.get("wise_ra")) or ra_2016
            wise_dec = _fval(row_d.get("wise_dec")) or dec_2016

            rejection_reasons: list[str] = []
            checks: dict[str, Any] = {"ir_excess": ir_m}

            # 1. IRSA AllWISE + CatWISE2020 J2015.5 verification
            aw_irsa_rows, cw_rows = _query_irsa_allwise_and_catwise(ra_2016, dec_2016, session)
            catwise_info: dict[str, Any] = {"pass": False, "sep_arcsec": None, "reasons": ["no_catwise_match"]}
            catwise_name = ""
            if cw_rows:
                # Pick closest CatWISE source to Gaia J2016.0
                c_g = SkyCoord(ra=ra_2016 * u.deg, dec=dec_2016 * u.deg, frame="icrs")
                cw_sorted = sorted(
                    cw_rows,
                    key=lambda r: float(
                        c_g.separation(SkyCoord(ra=float(r["ra"]) * u.deg, dec=float(r["dec"]) * u.deg, frame="icrs")).arcsec
                    ),
                )
                cw_best = cw_sorted[0]
                catwise_name = _sval(cw_best.get("source_name"))
                cw_ok, catwise_info = catwise_quality_ok(
                    cw_best,
                    gaia_ra=ra_2016,
                    gaia_dec=dec_2016,
                    gaia_pmra=pmra,
                    gaia_pmdec=pmdec,
                )
                if not cw_ok:
                    rejection_reasons.extend(catwise_info["reasons"])
            else:
                rejection_reasons.append("no_catwise2020_match")

            if aw_irsa_rows:
                c_g = SkyCoord(ra=ra_2016 * u.deg, dec=dec_2016 * u.deg, frame="icrs")
                aw_best = sorted(
                    aw_irsa_rows,
                    key=lambda r: float(
                        c_g.separation(SkyCoord(ra=float(r["ra"]) * u.deg, dec=float(r["dec"]) * u.deg, frame="icrs")).arcsec
                    ),
                )[0]
                aw_irsa_ok, aw_irsa_msg = allwise_quality_ok(aw_best)
                aw_irsa_sep = float(
                    c_g.separation(SkyCoord(ra=float(aw_best["ra"]) * u.deg, dec=float(aw_best["dec"]) * u.deg, frame="icrs")).arcsec
                )
                checks["irsa_allwise"] = {
                    "pass": aw_irsa_ok and aw_irsa_sep < CUT_THRESHOLDS["allwise_ang_dist_max_arcsec"],
                    "sep_arcsec": round(aw_irsa_sep, 4),
                    "msg": aw_irsa_msg,
                }
                if not aw_irsa_ok or aw_irsa_sep >= CUT_THRESHOLDS["allwise_ang_dist_max_arcsec"]:
                    rejection_reasons.append(f"irsa_allwise_fail({aw_irsa_msg},sep={aw_irsa_sep:.2f})")
            else:
                esa_sep = _fval(row_d.get("angular_distance"))
                if esa_sep is None and wise_ra is not None and wise_dec is not None:
                    c_g = SkyCoord(ra=ra_2016 * u.deg, dec=dec_2016 * u.deg, frame="icrs")
                    c_w = SkyCoord(ra=float(wise_ra) * u.deg, dec=float(wise_dec) * u.deg, frame="icrs")
                    esa_sep = float(c_g.separation(c_w).arcsec)
                esa_sep_ok = (esa_sep is not None) and (esa_sep < CUT_THRESHOLDS["allwise_ang_dist_max_arcsec"])
                checks["irsa_allwise"] = {
                    "pass": bool(esa_sep_ok),
                    "sep_arcsec": round(esa_sep, 4) if esa_sep is not None else None,
                    "msg": "esa_fallback_ok" if esa_sep_ok else "esa_fallback_sep_fail",
                }
                if not esa_sep_ok:
                    rejection_reasons.append(f"allwise_sep_fail(esa_sep={esa_sep})")
            checks["catwise2020"] = catwise_info

            # 2. Gaia DR3 12" neighbor cone around J2016.0 & WISE J2010.5
            mid_ra = 0.5 * (ra_2016 + wise_ra)
            mid_dec = 0.5 * (dec_2016 + wise_dec)
            try:
                nb_df = _query_gaia_neighbor_cone(mid_ra, mid_dec, 14.0, session)
            except SandboxNetworkBlockedError:
                raise
            except Exception as exc:
                nb_df = pd.DataFrame()
                errors.append(f"{cand_id} Gaia neighbor query error: {exc}")

            gaia_nb_check = filter_gaia_neighbors(
                target_source_id=src_id,
                target_g_mag=g_mag,
                target_ra_2016=ra_2016,
                target_dec_2016=dec_2016,
                neighbors=nb_df,
                wise_ra=wise_ra,
                wise_dec=wise_dec,
            )
            checks["gaia_neighbors"] = gaia_nb_check
            if not gaia_nb_check["pass"]:
                rejection_reasons.extend(gaia_nb_check["reasons"])

            # 3. PS1 / LS-DR10 optical 8" cone check with epoch-propagated self-exclusion
            opt_df, opt_epoch, opt_survey = _query_optical_survey_cone(wise_ra, wise_dec, 8.0, session)
            opt_check = filter_optical_survey_neighbors(
                target_ra_2016=ra_2016,
                target_dec_2016=dec_2016,
                pmra_mas_yr=pmra,
                pmdec_mas_yr=pmdec,
                parallax_mas=plx,
                wise_ra=wise_ra,
                wise_dec=wise_dec,
                survey_sources=opt_df,
                survey_epoch=opt_epoch,
            )
            opt_check["survey"] = opt_survey
            checks["optical_neighbors"] = opt_check
            if not opt_check["pass"]:
                rejection_reasons.extend(opt_check["reasons"])

            # 4. SIMBAD + VizieR cross-match
            ra_2000, dec_2000 = propagate_coordinates(
                ra_2016, dec_2016, pmra_mas_yr=pmra, pmdec_mas_yr=pmdec, parallax_mas=plx, from_epoch=2016.0, to_epoch=2000.0
            )
            simbad_df = _query_simbad_cone(ra_2016, dec_2016, ra_2000, dec_2000, 10.0, session)
            simbad_info = classify_simbad_wd_match(simbad_df)
            if getattr(simbad_df, "attrs", {}).get("simbad_query_failed"):
                rejection_reasons.append("simbad_query_failed")
            simbad_bib_hit, simbad_bib_info = _query_simbad_debris_bib(simbad_df, session)
            gf21_pwd, debris_hits = _query_vizier_wd_and_debris(ra_2016, dec_2016, ra_2000, dec_2000, vizier_meta, session)
            novelty_status, is_known_debris = classify_vizier_novelty(
                simbad_status=simbad_info["simbad_status"],
                simbad_excluded=bool(simbad_info["excluded"]),
                gf21_pwd=gf21_pwd,
                debris_catalog_hits=debris_hits,
                simbad_debris_bib_hit=simbad_bib_hit,
            )
            checks["simbad"] = simbad_info
            checks["simbad_bib"] = simbad_bib_info
            checks["vizier"] = {"gf21_pwd": gf21_pwd, "debris_hits": debris_hits}

            if simbad_info["excluded"]:
                rejection_reasons.append(f"simbad_excluded_otype({simbad_info['simbad_otype']})")

            # 5. Cutout download + visual rubric + 4-panel PNG (for all clean/control survivors)
            combined_nearby = gaia_nb_check["nearby_sources"] + opt_check["remaining_neighbors"]
            metrics_box = (
                f"W1-W2={ir_m['w1_minus_w2']:.2f} ({ir_m['sigma_w1_w2']:.1f}sig)\n"
                f"d(G-W2)={ir_m['delta_g_w2']:.2f} ({ir_m['sigma_g_w2']:.1f}sig)\n"
                f"G={g_mag:.2f} d={1000.0/plx:.1f}pc"
            )
            rubric_res, cutout_png = _fetch_and_evaluate_cutouts(
                cand_id=cand_id,
                ra_2016=ra_2016,
                dec_2016=dec_2016,
                pmra=pmra,
                pmdec=pmdec,
                parallax=plx,
                wise_ra=wise_ra,
                wise_dec=wise_dec,
                metrics_box=metrics_box,
                nearby_sources=combined_nearby,
                cutouts_dir=cutouts_dir,
                session=session,
            )
            checks["artifact_rubric"] = rubric_res
            if not rubric_res["pass"]:
                rejection_reasons.append(f"artifact_rubric({rubric_res['notes']})")

            # 6. Check TESS if available for Channel A survivor
            tess_res: dict[str, Any] | None = None
            lc_png_path = ""
            tic_id = ""
            try:
                lc_data = _fetch_tess_lightcurve_for_target(ra_2016, dec_2016)
                if lc_data is not None:
                    tic_id = lc_data["tic_id"]
                    tess_res = analyze_tess_lightcurve(
                        lc_data["time"],
                        lc_data["pdcsap_flux"],
                        sap_flux=lc_data["sap_flux"],
                        quality=lc_data["quality"],
                        sap_bkg=lc_data["sap_bkg"],
                        mom_centr1=lc_data["mom_centr1"],
                        mom_centr2=lc_data["mom_centr2"],
                        crowdsap=lc_data["crowdsap"],
                        author=lc_data["author"],
                        limited_metadata_flag=lc_data["limited_metadata_flag"],
                    )
                    checks["tess"] = {k: v for k, v in tess_res.items() if k not in {"cleaned", "centroid_offset_px"}}
                    if tess_res.get("pass"):
                        lc_png = lightcurves_dir / f"{cand_id}_tess.png"
                        plot_tess_lightcurve_3panel(
                            lc_png,
                            tess_res["cleaned"]["time"],
                            tess_res["cleaned"]["pdcsap_flux"],
                            sap_flux=tess_res["cleaned"]["sap_flux"],
                            dip_time_d=tess_res["dip_time_btjd"],
                            dip_duration_d=float(tess_res["dip_duration_hr"]) / 24.0,
                            sap_bkg=tess_res["cleaned"]["sap_bkg"],
                            centroid_offset_px=tess_res["centroid_offset_px"],
                            title=f"{cand_id} (TIC {tic_id}) | Author={tess_res['author']} SDE={tess_res['bls_sde']:.2f} SNR={tess_res['dip_snr']:.2f}",
                        )
                        lc_png_path = str(lc_png)
            except SandboxNetworkBlockedError:
                raise
            except Exception as exc:
                errors.append(f"{cand_id} TESS lookup error: {exc}")

            has_tess_pass = bool(tess_res and tess_res.get("pass"))
            target_portal, secondary_portals = route_wd_portal(
                has_ir_excess=True,
                has_tess_dip=has_tess_pass,
                bls_sde=float(tess_res["bls_sde"]) if tess_res else 0.0,
                dip_snr=float(tess_res["dip_snr"]) if tess_res else 0.0,
            )

            if is_known_debris and not rejection_reasons:
                vetting_status = "KNOWN_DEBRIS_RECOVERED"
            elif rejection_reasons:
                vetting_status = f"REJECTED_{rejection_reasons[0].split('(')[0].upper()}"
            else:
                vetting_status = "VETTED_SUBMISSION_READY"

            rec = _build_candidate_record(
                cand_id=cand_id,
                gaia_row=row_d,
                wise_norm=wise_norm,
                ir_metrics=ir_m,
                catwise_info=catwise_info,
                catwise_name=catwise_name,
                simbad_info=simbad_info,
                novelty_status=novelty_status,
                target_portal=target_portal,
                secondary_portals=secondary_portals,
                cutout_png_path=cutout_png,
                lightcurve_png_path=lc_png_path,
                rubric_result=rubric_res,
                vetting_status=vetting_status,
                tess_res=tess_res,
                tic_id=tic_id,
                gf21_pwd=gf21_pwd,
            )
            raw_records.append(rec)
            if vetting_status == "VETTED_SUBMISSION_READY":
                vetted_records.append(rec)
                channel_a_vetted_pool.append({"source_id": src_id, "record": rec})

            audit_records.append(
                VettingAuditRecord(
                    candidate_id=cand_id,
                    track=TRACK_NAME,
                    vetting_status=vetting_status,
                    novelty_status=novelty_status,
                    simbad_status=simbad_info["simbad_status"],
                    target_portal=target_portal,
                    checks=checks,
                    rejection_reasons=rejection_reasons,
                    measurements=rec.extra_fields,
                    coordinates={
                        "ra_deg": rec.ra_deg,
                        "dec_deg": rec.dec_deg,
                        "ra_j2000_deg": rec.ra_j2000_deg,
                        "dec_j2000_deg": rec.dec_j2000_deg,
                    },
                )
            )

        funnel_steps.append(
            FunnelStep(
                step="channel_a_vetting_and_novelty",
                criterion="CatWISE J2015.5 + Gaia/PS1 blending + SIMBAD/VizieR novelty + cutout rubric",
                count_in=len(ir_to_evaluate),
                count_out=len(channel_a_vetted_pool),
                rejected=max(0, len(ir_to_evaluate) - len(channel_a_vetted_pool)),
            )
        )

        # ------------------------------------------------------------------
        # Channel B: Bright Isolated Gaia WDs Searched in TESS Light Curves
        # ------------------------------------------------------------------
        bright_df = _query_bright_wds_for_tess(session, queries_log, errors, limit=80)
        bright_df = filter_gaia_wd_dataframe(bright_df)
        tess_checked = 0
        tess_hits = 0
        tess_vetted = 0
        max_tess = int(CUT_THRESHOLDS["max_tess_targets"])

        if not bright_df.empty:
            for _, row_s in bright_df.iterrows():
                if tess_checked >= max_tess:
                    break
                row_d = row_s.to_dict()
                src_id = _format_source_id(row_d["source_id"])
                if src_id in evaluated_source_ids:
                    continue

                ra_2016 = float(row_d["ra"])
                dec_2016 = float(row_d["dec"])
                g_mag = float(row_d["phot_g_mean_mag"])
                plx = float(row_d["parallax"])
                pmra = _fval(row_d.get("pmra"))
                pmdec = _fval(row_d.get("pmdec"))

                # Ensure isolated Gaia neighbor check (< 6" brighter than G + 3)
                try:
                    nb_df = _query_gaia_neighbor_cone(ra_2016, dec_2016, 10.0, session)
                    nb_chk = filter_gaia_neighbors(
                        target_source_id=src_id,
                        target_g_mag=g_mag,
                        target_ra_2016=ra_2016,
                        target_dec_2016=dec_2016,
                        neighbors=nb_df,
                    )
                    if not nb_chk["pass"]:
                        continue
                except SandboxNetworkBlockedError:
                    raise
                except Exception as exc:
                    _record_error(f"Channel B Gaia neighbor query error for {src_id}: {exc}")
                    nb_chk = {"pass": True, "nearby_sources": [], "reasons": []}

                tess_checked += 1
                try:
                    lc_data = _fetch_tess_lightcurve_for_target(ra_2016, dec_2016)
                except SandboxNetworkBlockedError:
                    raise
                except Exception as exc:
                    errors.append(f"Channel B TESS fetch error for {src_id}: {exc}")
                    continue

                if lc_data is None:
                    continue

                tess_res = analyze_tess_lightcurve(
                    lc_data["time"],
                    lc_data["pdcsap_flux"],
                    sap_flux=lc_data["sap_flux"],
                    quality=lc_data["quality"],
                    sap_bkg=lc_data["sap_bkg"],
                    mom_centr1=lc_data["mom_centr1"],
                    mom_centr2=lc_data["mom_centr2"],
                    crowdsap=lc_data["crowdsap"],
                    author=lc_data["author"],
                    limited_metadata_flag=lc_data["limited_metadata_flag"],
                )
                if not tess_res.get("detected"):
                    continue

                tess_hits += 1
                cand_id = f"WD_GaiaDR3_{src_id}"
                tic_id = lc_data["tic_id"]
                rejection_reasons: list[str] = list(tess_res.get("reasons", []))

                ra_2000, dec_2000 = propagate_coordinates(
                    ra_2016, dec_2016, pmra_mas_yr=pmra, pmdec_mas_yr=pmdec, parallax_mas=plx, from_epoch=2016.0, to_epoch=2000.0
                )
                simbad_df = _query_simbad_cone(ra_2016, dec_2016, ra_2000, dec_2000, 10.0, session)
                simbad_info = classify_simbad_wd_match(simbad_df)
                if getattr(simbad_df, "attrs", {}).get("simbad_query_failed"):
                    rejection_reasons.append("simbad_query_failed")
                simbad_bib_hit, simbad_bib_info = _query_simbad_debris_bib(simbad_df, session)
                gf21_pwd, debris_hits = _query_vizier_wd_and_debris(ra_2016, dec_2016, ra_2000, dec_2000, vizier_meta, session)
                novelty_status, is_known_debris = classify_vizier_novelty(
                    simbad_status=simbad_info["simbad_status"],
                    simbad_excluded=bool(simbad_info["excluded"]),
                    gf21_pwd=gf21_pwd,
                    debris_catalog_hits=debris_hits,
                    simbad_debris_bib_hit=simbad_bib_hit,
                )
                if simbad_info["excluded"]:
                    rejection_reasons.append(f"simbad_excluded_otype({simbad_info['simbad_otype']})")

                metrics_box = (
                    f"TESS {tess_res['author']} TIC {tic_id}\n"
                    f"SDE={tess_res['bls_sde']:.2f} SNR={tess_res['dip_snr']:.2f}\n"
                    f"Depth={tess_res['dip_depth_ppm']:.0f}ppm"
                )
                rubric_res, cutout_png = _fetch_and_evaluate_cutouts(
                    cand_id=cand_id,
                    ra_2016=ra_2016,
                    dec_2016=dec_2016,
                    pmra=pmra,
                    pmdec=pmdec,
                    parallax=plx,
                    wise_ra=None,
                    wise_dec=None,
                    metrics_box=metrics_box,
                    nearby_sources=nb_chk["nearby_sources"],
                    cutouts_dir=cutouts_dir,
                    session=session,
                )
                if not rubric_res["pass"]:
                    rejection_reasons.append(f"artifact_rubric({rubric_res['notes']})")

                lc_png = lightcurves_dir / f"{cand_id}_tess.png"
                plot_tess_lightcurve_3panel(
                    lc_png,
                    tess_res["cleaned"]["time"],
                    tess_res["cleaned"]["pdcsap_flux"],
                    sap_flux=tess_res["cleaned"]["sap_flux"],
                    dip_time_d=tess_res["dip_time_btjd"],
                    dip_duration_d=float(tess_res["dip_duration_hr"]) / 24.0,
                    sap_bkg=tess_res["cleaned"]["sap_bkg"],
                    centroid_offset_px=tess_res["centroid_offset_px"],
                    title=f"{cand_id} (TIC {tic_id}) | Author={tess_res['author']} SDE={tess_res['bls_sde']:.2f} SNR={tess_res['dip_snr']:.2f}",
                )

                target_portal, secondary_portals = route_wd_portal(
                    has_ir_excess=False,
                    has_tess_dip=True,
                    bls_sde=float(tess_res["bls_sde"]),
                    dip_snr=float(tess_res["dip_snr"]),
                )

                if is_known_debris and not rejection_reasons:
                    vetting_status = "KNOWN_DEBRIS_RECOVERED"
                elif rejection_reasons:
                    vetting_status = f"REJECTED_{rejection_reasons[0].split('(')[0].upper()}"
                else:
                    vetting_status = "VETTED_SUBMISSION_READY"
                    tess_vetted += 1

                rec = _build_candidate_record(
                    cand_id=cand_id,
                    gaia_row=row_d,
                    wise_norm={},
                    ir_metrics=None,
                    catwise_info=None,
                    catwise_name="",
                    simbad_info=simbad_info,
                    novelty_status=novelty_status,
                    target_portal=target_portal,
                    secondary_portals=secondary_portals,
                    cutout_png_path=cutout_png,
                    lightcurve_png_path=str(lc_png),
                    rubric_result=rubric_res,
                    vetting_status=vetting_status,
                    tess_res=tess_res,
                    tic_id=tic_id,
                    gf21_pwd=gf21_pwd,
                )
                raw_records.append(rec)
                if vetting_status == "VETTED_SUBMISSION_READY":
                    vetted_records.append(rec)
                audit_records.append(
                    VettingAuditRecord(
                        candidate_id=cand_id,
                        track=TRACK_NAME,
                        vetting_status=vetting_status,
                        novelty_status=novelty_status,
                        simbad_status=simbad_info["simbad_status"],
                        target_portal=target_portal,
                        checks={
                            "tess": {k: v for k, v in tess_res.items() if k not in {"cleaned", "centroid_offset_px"}},
                            "gaia_neighbors": nb_chk,
                            "simbad": simbad_info,
                            "simbad_bib": simbad_bib_info,
                            "vizier": {"gf21_pwd": gf21_pwd, "debris_hits": debris_hits},
                            "artifact_rubric": rubric_res,
                        },
                        rejection_reasons=rejection_reasons,
                        measurements=rec.extra_fields,
                        coordinates={
                            "ra_deg": rec.ra_deg,
                            "dec_deg": rec.dec_deg,
                            "ra_j2000_deg": rec.ra_j2000_deg,
                            "dec_j2000_deg": rec.dec_j2000_deg,
                        },
                    )
                )

        funnel_steps.append(
            FunnelStep(
                step="channel_b_tess_dip_search",
                criterion="Isolated Gaia WDs (G<16.5, max=40) searched via SPOC/TESS-SPOC BLS + 0.1-4h boxcar",
                count_in=tess_checked,
                count_out=tess_vetted,
                rejected=max(0, tess_checked - tess_vetted),
            )
        )

    except SandboxNetworkBlockedError as exc:
        errors.append(str(exc))
    finally:
        _ACTIVE_ERRORS.reset(err_token)

    audit = VettingAudit(track=TRACK_NAME, records=audit_records)
    audit_dict = audit.to_dict()

    funnel = QueryFunnel(
        track=TRACK_NAME,
        queries=queries_log,
        funnel_steps=funnel_steps,
        cut_thresholds=dict(CUT_THRESHOLDS),
        final_vetted_count=len(vetted_records),
        known_recovered_count=int(audit_dict["known_recovered_count"]),
        errors=errors,
    )

    write_query_funnel(funnel, funnel_path)
    write_candidates_csv(raw_records, raw_csv_path, extra_columns=WD_EXTRA_COLUMNS, require_vetted=False)
    write_candidates_csv(vetted_records, vetted_csv_path, extra_columns=WD_EXTRA_COLUMNS, require_vetted=True)
    write_vetting_audit(audit_dict, audit_json_path)

    return TrackResult(
        track=TRACK_NAME,
        output_dir=str(out_dir),
        funnel_path=str(funnel_path),
        raw_csv_path=str(raw_csv_path),
        vetted_csv_path=str(vetted_csv_path),
        audit_json_path=str(audit_json_path),
        vetted_count=len(vetted_records),
        known_recovered_count=int(audit_dict["known_recovered_count"]),
        errors=errors,
    ).to_dict()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Track 1: White Dwarf Planetary Debris / IR-Excess Search")
    parser.add_argument("--output-dir", type=Path, default=None, help="Output directory (defaults to track_wd_debris/)")
    parser.add_argument("--max-candidates", type=int, default=None, help="Maximum Channel A candidates to vet")
    parser.add_argument("--dry-run", action="store_true", help="Write valid empty schema artifacts without network calls")
    args = parser.parse_args(argv)

    result = run_track(output_dir=args.output_dir, max_candidates=args.max_candidates, dry_run=args.dry_run)
    print(
        f"[{result['track']}] vetted={result['vetted_count']} "
        f"known_recovered={result['known_recovered_count']} "
        f"errors={len(result['errors'])} -> {result['output_dir']}"
    )
    if result["errors"]:
        for err in result["errors"]:
            print(f"  ERROR: {err}", file=sys.stderr)
        return 1 if result["vetted_count"] == 0 and any("sandbox" in e.lower() for e in result["errors"]) else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
