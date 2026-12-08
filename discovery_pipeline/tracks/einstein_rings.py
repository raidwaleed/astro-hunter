"""Track 2: Einstein Rings / Strong Gravitational Lenses discovery and vetting."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import io
import math
from pathlib import Path
import re
import time
from typing import Any, Iterable

from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.stats import sigma_clipped_stats
import astropy.units as u
import numpy as np
import pandas as pd
import requests
from scipy import ndimage
from scipy.spatial import cKDTree

from discovery_pipeline.common.config import (
    CACHE_ROOT,
    DATALAB_TAP_ASYNC,
    DATALAB_TAP_SYNC,
    GAIA_TAP_FALLBACKS,
    GAIA_TAP_SYNC,
    SIMBAD_TAP_FALLBACKS,
    SIMBAD_TAP_SYNC,
    TRACK_OUTPUT_DIRS,
    VIZIER_TAP_SYNC,
    configure_matplotlib_agg,
    galactic_lb,
)
from discovery_pipeline.common.cutouts import (
    evaluate_cutout_rubric,
    fetch_legacysurvey_fits,
    fetch_legacysurvey_jpeg,
    plot_multipanel_cutout,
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
    TapQueryError,
    get_shared_session,
    request_with_retry,
    run_tap_async,
    run_tap_sync,
)

TRACK_NAME = "einstein_rings"
TARGET_PORTAL = "SPACE_WARPS"
VIZIER_CFA_ASU_URL = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
NERSC_DR10_BASE_URL = "https://portal.nersc.gov/cfs/cosmo/data/legacysurvey/dr10"
NED_TAP_SYNC_URL = "https://ned.ipac.caltech.edu/tap/sync"

CUT_THRESHOLDS: dict[str, Any] = {
    "min_abs_galactic_b_deg": 20.0,
    "dec_min_deg": -65.0,
    "dec_max_deg": 32.0,
    "max_ebv": 0.15,
    "allowed_maskbits": [0, 4096],
    "allowed_morph_types": ["DEV", "SER(sersic>=3.0)"],
    "max_ellipticity": 0.45,
    "min_nobs_grz": 2,
    "dered_mag_r_min": 16.5,
    "dered_mag_r_max": 20.5,
    "min_g_minus_r": 1.1,
    "min_r_minus_z": 0.55,
    "shape_r_min_arcsec": 0.6,
    "shape_r_max_arcsec": 3.5,
    "max_rchisq_z": 2.0,
    "subquery_a_min_rchisq_g": 1.8,
    "subquery_a_min_rchisq_g_z_ratio": 1.25,
    "subquery_b_sep_min_arcsec": 1.0,
    "subquery_b_sep_max_arcsec": 4.5,
    "subquery_b_max_g_minus_r": 0.7,
    "subquery_b_g_min": 19.5,
    "subquery_b_g_max": 23.8,
    "max_abs_core_resid_z_snr": 5.0,
    "min_arc_peak_snr": 5.0,
    "min_unsmoothed_arc_peak_snr": 3.0,
    "min_sci_diff_arc_peak_snr": 4.0,
    "min_arc_to_etg_g_ratio": 0.25,
    "min_delta_gr_total": 0.30,
    "min_core_mean_g_snr": -4.5,
    "min_ring_az_coverage": 0.25,
    "sector_peak_snr_threshold": 2.5,
    "min_arc_clump_contrast": 0.30,
    "min_delta_gr_color": 0.35,
    "min_tangential_alignment": 0.55,
    "known_lens_match_arcsec": 10.0,
    "gaia_foreground_star_arcsec": 5.0,
}

EINSTEIN_RING_EXTRA_COLUMNS: tuple[str, ...] = (
    "ls_id",
    "brickid",
    "objid",
    "morph_type",
    "sersic",
    "shape_r_arcsec",
    "ellipticity",
    "maskbits",
    "ebv",
    "dered_mag_g",
    "dered_mag_r",
    "dered_mag_z",
    "g_minus_r",
    "r_minus_z",
    "rchisq_g",
    "rchisq_r",
    "rchisq_z",
    "rchisq_g_z_ratio",
    "selection_channel",
    "companion_sep_arcsec",
    "companion_g_mag",
    "companion_g_minus_r",
    "residual_mode",
    "core_resid_z_snr",
    "arc_peak_snr",
    "ring_az_coverage",
    "arc_clump_contrast",
    "delta_gr_color",
    "tangential_alignment",
    "known_lens_catalog",
    "known_lens_id",
    "known_lens_sep_arcsec",
)

# Known strong-lens catalogs in VizieR (SPEC Section 4.2)
KNOWN_LENS_VIZIER_PREFIXES: tuple[tuple[str, str], ...] = (
    ("SLACS_2008", "J/ApJ/682/964"),
    ("SLACS_2009", "J/ApJ/705/1099"),
    ("BELLS_2012", "J/ApJ/744/41"),
    ("BELLS_GALLERY_2016", "J/ApJ/824/86"),
    ("SUGOHI_2017", "J/ApJ/851/48"),
    ("SUGOHI_2020", "J/PASJ/72/84"),
    ("LS_DR8_LENSES_2020", "J/ApJS/247/12"),
    ("LS_DR9_LENSES_2021", "J/ApJ/909/27"),
    ("DES_LENSES_2019", "J/MNRAS/484/3879"),
    ("DESI_LENSES_2022", "J/ApJS/259/20"),
)

SIMBAD_DISQUALIFYING_OTYPES: frozenset[str] = frozenset(
    {
        "LEG",
        "LE?",
        "LEV",
        "LEI",
        "QSO",
        "AGN",
        "SY1",
        "SY2",
        "SYG",
        "BLL",
        "BLA",
        "*",
        "**",
        "PM*",
        "WD*",
        "V*",
        "EB*",
        "CV*",
        "STAR",
    }
)

# Default extragalactic footprint strips well inside LS DR10 (DES + DECaLS SGC/NGC)
DEFAULT_FOOTPRINT_STRIPS: tuple[tuple[float, float, float, float], ...] = (
    # (ra_min, ra_max, dec_min, dec_max)
    (18.0, 44.0, -34.0, -18.0),   # DES / SGC deep high-|b|
    (320.0, 348.0, -8.0, 6.0),    # Stripe 82 / SGC
    (150.0, 186.0, 2.0, 18.0),    # DECaLS NGC high-|b|
    (194.0, 224.0, -4.0, 12.0),   # DECaLS NGC equatorial
)


@dataclass
class SpatialTile:
    """RA/Dec tile pre-checked for high Galactic latitude |b|."""

    label: str
    ra_min: float
    ra_max: float
    dec_min: float
    dec_max: float
    ra_center: float
    dec_center: float
    gal_b_center: float
    gal_b_min_corner: float


def _finite_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        fval = float(val)
    except (TypeError, ValueError):
        return None
    return fval if math.isfinite(fval) else None


def make_candidate_id(ra_deg: float, dec_deg: float) -> str:
    """Create deterministic ER_LSDR10 candidate identifier."""
    sign = "p" if dec_deg >= 0.0 else "m"
    return f"ER_LSDR10_{ra_deg:09.5f}_{sign}{abs(dec_deg):08.5f}"


def build_high_b_tiles(
    strips: Iterable[tuple[float, float, float, float]] = DEFAULT_FOOTPRINT_STRIPS,
    *,
    tile_size_deg: float = 2.0,
    min_abs_b_deg: float = 20.0,
    dec_bounds: tuple[float, float] = (-65.0, 32.0),
    max_tiles: int | None = None,
) -> list[SpatialTile]:
    """Generate spatial RA/Dec tiles pre-filtered via SkyCoord for |b| > 20 deg.

    ls_dr10.tractor has no gal_b column, so Galactic latitude filtering is
    enforced per tile in Python before issuing any ADQL query.
    """
    step = max(0.25, float(tile_size_deg))
    tiles: list[SpatialTile] = []

    for ra_start, ra_end, dec_start, dec_end in strips:
        d0_clip = max(float(dec_start), dec_bounds[0])
        d1_clip = min(float(dec_end), dec_bounds[1])
        if d1_clip <= d0_clip:
            continue

        ra_cur = float(ra_start)
        while ra_cur < float(ra_end) - 1e-6:
            ra_next = min(ra_cur + step, float(ra_end))
            dec_cur = d0_clip
            while dec_cur < d1_clip - 1e-6:
                dec_next = min(dec_cur + step, d1_clip)
                ra_c = 0.5 * (ra_cur + ra_next)
                dec_c = 0.5 * (dec_cur + dec_next)
                sample_ras = np.array([ra_c, ra_cur, ra_next, ra_cur, ra_next], dtype=float)
                sample_decs = np.array([dec_c, dec_cur, dec_cur, dec_next, dec_next], dtype=float)
                _, gal_bs = galactic_lb(sample_ras, sample_decs)
                min_abs_b = float(np.min(np.abs(gal_bs)))
                if min_abs_b >= float(min_abs_b_deg):
                    tiles.append(
                        SpatialTile(
                            label=f"tile_ra{ra_cur:.1f}_{ra_next:.1f}_dec{dec_cur:.1f}_{dec_next:.1f}",
                            ra_min=round(ra_cur, 4),
                            ra_max=round(ra_next, 4),
                            dec_min=round(dec_cur, 4),
                            dec_max=round(dec_next, 4),
                            ra_center=round(ra_c, 4),
                            dec_center=round(dec_c, 4),
                            gal_b_center=round(float(gal_bs[0]), 2),
                            gal_b_min_corner=round(min_abs_b, 2),
                        )
                    )
                    if max_tiles is not None and len(tiles) >= int(max_tiles):
                        return tiles
                dec_cur = dec_next
            ra_cur = ra_next
    return tiles


def build_subquery_a_adql(tile: SpatialTile, *, top_n: int = 500) -> str:
    """Build portable ADQL for Sub-query A (ETG deflector with blue Tractor residual)."""
    return f"""
SELECT TOP {int(top_n)}
    ls_id, brickid, objid, ra, dec, type, sersic, shape_r, shape_e1, shape_e2,
    maskbits, ebv, nobs_g, nobs_r, nobs_z, flux_g, flux_r, flux_z,
    rchisq_g, rchisq_r, rchisq_z, dered_mag_g, dered_mag_r, dered_mag_z
FROM ls_dr10.tractor
WHERE ra BETWEEN {tile.ra_min} AND {tile.ra_max}
  AND dec BETWEEN {tile.dec_min} AND {tile.dec_max}
  AND dec BETWEEN -65.0 AND 32.0
  AND ebv < 0.15
  AND (maskbits = 0 OR maskbits = 4096)
  AND (type = 'DEV' OR (type = 'SER' AND sersic >= 3.0))
  AND SQRT(shape_e1 * shape_e1 + shape_e2 * shape_e2) < 0.45
  AND nobs_g >= 2 AND nobs_r >= 2 AND nobs_z >= 2
  AND dered_mag_r BETWEEN 16.5 AND 20.5
  AND (dered_mag_g - dered_mag_r) > 1.1
  AND (dered_mag_r - dered_mag_z) > 0.55
  AND shape_r BETWEEN 0.6 AND 3.5
  AND flux_g > 0 AND flux_r > 0 AND flux_z > 0
  AND rchisq_z < 2.0
  AND rchisq_g > 1.8
  AND (rchisq_g / CASE WHEN rchisq_z > 0.5 THEN rchisq_z ELSE 0.5 END) > 1.25
ORDER BY rchisq_g DESC
""".strip()


def build_etg_base_adql(tile: SpatialTile, *, top_n: int = 1500) -> str:
    """Build portable ADQL for all clean ETG deflectors in a tile (for Sub-query B pairing)."""
    return f"""
SELECT TOP {int(top_n)}
    ls_id, brickid, objid, ra, dec, type, sersic, shape_r, shape_e1, shape_e2,
    maskbits, ebv, nobs_g, nobs_r, nobs_z, flux_g, flux_r, flux_z,
    rchisq_g, rchisq_r, rchisq_z, dered_mag_g, dered_mag_r, dered_mag_z
FROM ls_dr10.tractor
WHERE ra BETWEEN {tile.ra_min} AND {tile.ra_max}
  AND dec BETWEEN {tile.dec_min} AND {tile.dec_max}
  AND dec BETWEEN -65.0 AND 32.0
  AND ebv < 0.15
  AND (maskbits = 0 OR maskbits = 4096)
  AND (type = 'DEV' OR (type = 'SER' AND sersic >= 3.0))
  AND SQRT(shape_e1 * shape_e1 + shape_e2 * shape_e2) < 0.45
  AND nobs_g >= 2 AND nobs_r >= 2 AND nobs_z >= 2
  AND dered_mag_r BETWEEN 16.5 AND 20.5
  AND (dered_mag_g - dered_mag_r) > 1.1
  AND (dered_mag_r - dered_mag_z) > 0.55
  AND shape_r BETWEEN 0.6 AND 3.5
  AND flux_g > 0 AND flux_r > 0 AND flux_z > 0
  AND rchisq_z < 2.0
""".strip()


def build_blue_companions_tile_adql(
    ra_min: float,
    ra_max: float,
    dec_min: float,
    dec_max: float,
    *,
    top_n: int = 5000,
) -> str:
    """Build portable ADQL for faint blue arc/companion sources in a sub-tile."""
    return f"""
SELECT TOP {int(top_n)}
    ls_id, brickid, objid, ra, dec, maskbits, ebv,
    flux_g, flux_r, dered_mag_g, dered_mag_r, dered_mag_z
FROM ls_dr10.tractor
WHERE ra BETWEEN {ra_min} AND {ra_max}
  AND dec BETWEEN {dec_min} AND {dec_max}
  AND dec BETWEEN -65.0 AND 32.0
  AND ebv < 0.15
  AND (maskbits = 0 OR maskbits = 4096)
  AND flux_g > 0 AND flux_r > 0
  AND dered_mag_g BETWEEN 19.5 AND 23.8
  AND (dered_mag_g - dered_mag_r) < 0.7
""".strip()


def build_blue_companions_boxes_adql(
    etg_coords: list[tuple[float, float]],
    *,
    half_box_arcsec: float = 5.5,
) -> str:
    """Build targeted ADQL around a batch of ETG deflectors (avoids self-join and TOP truncation)."""
    d_dec = float(half_box_arcsec) / 3600.0
    clauses: list[str] = []
    for ra_deg, dec_deg in etg_coords:
        cos_d = max(0.1, math.cos(math.radians(dec_deg)))
        d_ra = d_dec / cos_d
        clauses.append(
            f"(ra BETWEEN {ra_deg - d_ra:.6f} AND {ra_deg + d_ra:.6f} "
            f"AND dec BETWEEN {dec_deg - d_dec:.6f} AND {dec_deg + d_dec:.6f})"
        )
    spatial_or = " OR ".join(clauses)
    return f"""
SELECT ls_id, brickid, objid, ra, dec, maskbits, ebv,
       flux_g, flux_r, dered_mag_g, dered_mag_r, dered_mag_z
FROM ls_dr10.tractor
WHERE ({spatial_or})
  AND ebv < 0.15
  AND (maskbits = 0 OR maskbits = 4096)
  AND flux_g > 0 AND flux_r > 0
  AND dered_mag_g BETWEEN 19.5 AND 23.8
  AND (dered_mag_g - dered_mag_r) < 0.7
""".strip()


def select_etg_deflectors(df: pd.DataFrame) -> pd.DataFrame:
    """Pure/mockable ETG/LRG deflector selection matching SPEC Section 4.2 cuts."""
    if df is None or df.empty:
        return pd.DataFrame()

    work = df.copy()
    num_cols = (
        "ra",
        "dec",
        "sersic",
        "shape_r",
        "shape_e1",
        "shape_e2",
        "maskbits",
        "ebv",
        "nobs_g",
        "nobs_r",
        "nobs_z",
        "flux_g",
        "flux_r",
        "flux_z",
        "rchisq_g",
        "rchisq_r",
        "rchisq_z",
        "dered_mag_g",
        "dered_mag_r",
        "dered_mag_z",
    )
    for col in num_cols:
        if col in work.columns:
            work[col] = pd.to_numeric(work[col], errors="coerce")

    work["type_clean"] = work["type"].astype(str).str.strip().str.upper()
    ellipticity = np.hypot(work["shape_e1"].fillna(1.0), work["shape_e2"].fillna(1.0))
    work["ellipticity"] = ellipticity

    _, gal_b = galactic_lb(work["ra"].to_numpy(dtype=float), work["dec"].to_numpy(dtype=float))
    work["gal_b_deg"] = gal_b

    g_minus_r = work["dered_mag_g"] - work["dered_mag_r"]
    r_minus_z = work["dered_mag_r"] - work["dered_mag_z"]
    work["g_minus_r"] = g_minus_r
    work["r_minus_z"] = r_minus_z
    work["rchisq_g_z_ratio"] = work["rchisq_g"] / np.maximum(work["rchisq_z"], 0.5)

    mask = (
        np.isfinite(work["ra"])
        & np.isfinite(work["dec"])
        & (np.abs(work["gal_b_deg"]) > CUT_THRESHOLDS["min_abs_galactic_b_deg"])
        & (work["dec"] >= CUT_THRESHOLDS["dec_min_deg"])
        & (work["dec"] <= CUT_THRESHOLDS["dec_max_deg"])
        & (work["ebv"] < CUT_THRESHOLDS["max_ebv"])
        & (work["maskbits"].isin([0, 4096]))
        & ((work["type_clean"] == "DEV") | ((work["type_clean"] == "SER") & (work["sersic"] >= 3.0)))
        & (work["ellipticity"] < CUT_THRESHOLDS["max_ellipticity"])
        & (work["nobs_g"] >= CUT_THRESHOLDS["min_nobs_grz"])
        & (work["nobs_r"] >= CUT_THRESHOLDS["min_nobs_grz"])
        & (work["nobs_z"] >= CUT_THRESHOLDS["min_nobs_grz"])
        & (work["dered_mag_r"] >= CUT_THRESHOLDS["dered_mag_r_min"])
        & (work["dered_mag_r"] <= CUT_THRESHOLDS["dered_mag_r_max"])
        & (g_minus_r > CUT_THRESHOLDS["min_g_minus_r"])
        & (r_minus_z > CUT_THRESHOLDS["min_r_minus_z"])
        & (work["shape_r"] >= CUT_THRESHOLDS["shape_r_min_arcsec"])
        & (work["shape_r"] <= CUT_THRESHOLDS["shape_r_max_arcsec"])
        & (work["flux_g"] > 0.0)
        & (work["flux_r"] > 0.0)
        & (work["flux_z"] > 0.0)
        & (work["rchisq_z"] < CUT_THRESHOLDS["max_rchisq_z"])
    )
    return work.loc[mask].copy().reset_index(drop=True)


def pair_blue_companions_local(
    etg_df: pd.DataFrame,
    blue_df: pd.DataFrame,
    *,
    min_sep_arcsec: float = 1.0,
    max_sep_arcsec: float = 4.5,
) -> pd.DataFrame:
    """Pair ETG deflectors with nearby blue companions in 1.0"-4.5" using SkyCoord/cKDTree."""
    if etg_df is None or etg_df.empty or blue_df is None or blue_df.empty:
        return pd.DataFrame()

    bwork = blue_df.copy()
    for col in ("ra", "dec", "maskbits", "flux_g", "flux_r", "dered_mag_g", "dered_mag_r"):
        if col in bwork.columns:
            bwork[col] = pd.to_numeric(bwork[col], errors="coerce")

    bmask = (
        np.isfinite(bwork["ra"])
        & np.isfinite(bwork["dec"])
        & (bwork["maskbits"].isin([0, 4096]))
        & (bwork["flux_g"] > 0.0)
        & (bwork["flux_r"] > 0.0)
        & (bwork["dered_mag_g"] >= CUT_THRESHOLDS["subquery_b_g_min"])
        & (bwork["dered_mag_g"] <= CUT_THRESHOLDS["subquery_b_g_max"])
        & ((bwork["dered_mag_g"] - bwork["dered_mag_r"]) < CUT_THRESHOLDS["subquery_b_max_g_minus_r"])
    )
    bwork = bwork.loc[bmask].reset_index(drop=True)
    if bwork.empty:
        return pd.DataFrame()

    etg_coords = SkyCoord(
        ra=etg_df["ra"].to_numpy(dtype=float) * u.deg,
        dec=etg_df["dec"].to_numpy(dtype=float) * u.deg,
        frame="icrs",
    )
    blue_coords = SkyCoord(
        ra=bwork["ra"].to_numpy(dtype=float) * u.deg,
        dec=bwork["dec"].to_numpy(dtype=float) * u.deg,
        frame="icrs",
    )

    etg_xyz = etg_coords.cartesian.xyz.value.T
    blue_xyz = blue_coords.cartesian.xyz.value.T
    tree = cKDTree(blue_xyz)

    max_chord = 2.0 * math.sin(0.5 * math.radians(max_sep_arcsec / 3600.0))
    matches_list = tree.query_ball_point(etg_xyz, r=max_chord)

    paired_rows: list[dict[str, Any]] = []
    for idx, cand_indices in enumerate(matches_list):
        if not cand_indices:
            continue
        etg_row = etg_df.iloc[idx]
        etg_ls_id = str(etg_row.get("ls_id", ""))
        e_coord = etg_coords[idx]
        sub_coords = blue_coords[cand_indices]
        seps = e_coord.separation(sub_coords).arcsec

        valid_pairs: list[tuple[float, int]] = []
        for c_i, sep_val in zip(cand_indices, seps):
            if min_sep_arcsec <= float(sep_val) <= max_sep_arcsec:
                if etg_ls_id and str(bwork.iloc[c_i].get("ls_id", "")) == etg_ls_id:
                    continue
                valid_pairs.append((float(sep_val), int(c_i)))

        if not valid_pairs:
            continue

        valid_pairs.sort(key=lambda t: t[0])
        best_sep, best_idx = valid_pairs[0]
        comp = bwork.iloc[best_idx]
        row_dict = etg_row.to_dict()
        row_dict["companion_sep_arcsec"] = round(best_sep, 4)
        row_dict["companion_g_mag"] = float(comp["dered_mag_g"])
        row_dict["companion_g_minus_r"] = float(comp["dered_mag_g"] - comp["dered_mag_r"])
        row_dict["companion_count"] = len(valid_pairs)
        paired_rows.append(row_dict)

    return pd.DataFrame(paired_rows)


def _normalize_grz_cube(cube: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Extract (g, r, z) 2D arrays from (3, H, W) or (H, W, 3) FITS cutout cube."""
    arr = np.asarray(cube, dtype=float)
    if arr.ndim != 3:
        raise ValueError(f"Expected 3D grz cube, got shape {arr.shape}")
    if arr.shape[0] >= 3 and arr.shape[1] > 4 and arr.shape[2] > 4:
        return arr[0], arr[1], arr[2]
    if arr.shape[2] >= 3 and arr.shape[0] > 4 and arr.shape[1] > 4:
        return arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    raise ValueError(f"Unrecognized 3D grz cube shape {arr.shape}")


def _robust_sky_stats(arr: np.ndarray, r_arcsec: np.ndarray) -> tuple[float, float]:
    """Estimate sky median and sigma in outer annulus r in [7.5", 11.5"]."""
    finite = np.isfinite(arr)
    max_r = float(np.max(r_arcsec))
    r_in = 7.5 if max_r >= 9.5 else 0.60 * max_r
    r_out = 11.5 if max_r >= 11.5 else 0.95 * max_r
    sky_mask = finite & (r_arcsec >= r_in) & (r_arcsec <= r_out)
    if np.sum(sky_mask) < 25:
        sky_mask = finite & (r_arcsec >= 0.55 * max_r)
    if np.sum(sky_mask) < 16:
        sky_mask = finite

    vals = arr[sky_mask]
    if vals.size == 0:
        return 0.0, 1e-9

    _, med, std = sigma_clipped_stats(vals, sigma=3.0, maxiters=5)
    mad = float(np.median(np.abs(vals - float(med))))
    mad_sigma = 1.4826 * mad
    sigma = mad_sigma if (math.isfinite(mad_sigma) and mad_sigma > 0.0) else float(std)
    if not math.isfinite(sigma) or sigma <= 0.0:
        sigma = 1e-9
    return float(med), float(sigma)


def _psf_match_subtract(
    science_cube: np.ndarray,
    r_arcsec: np.ndarray,
    pixscale_arcsec: float,
    psf_fwhm_g_arcsec: float,
    psf_fwhm_z_arcsec: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """PSF-matched g - alpha*z (and r - alpha_r*z) residual fallback when resid FITS is absent."""
    g_raw, r_raw, z_raw = _normalize_grz_cube(science_cube)
    g_med, _ = _robust_sky_stats(g_raw, r_arcsec)
    r_med, _ = _robust_sky_stats(r_raw, r_arcsec)
    z_med, _ = _robust_sky_stats(z_raw, r_arcsec)

    g_sub = np.where(np.isfinite(g_raw), g_raw - g_med, 0.0)
    r_sub = np.where(np.isfinite(r_raw), r_raw - r_med, 0.0)
    z_sub = np.where(np.isfinite(z_raw), z_raw - z_med, 0.0)

    fwhm_diff_sq = max(0.0, float(psf_fwhm_g_arcsec) ** 2 - float(psf_fwhm_z_arcsec) ** 2)
    sigma_match_px = math.sqrt(fwhm_diff_sq) / (2.35482 * float(pixscale_arcsec))
    if sigma_match_px > 0.05:
        z_matched = ndimage.gaussian_filter(z_sub, sigma=sigma_match_px)
    else:
        z_matched = z_sub.copy()

    if float(psf_fwhm_g_arcsec) < float(psf_fwhm_z_arcsec):
        rev_diff_sq = float(psf_fwhm_z_arcsec) ** 2 - float(psf_fwhm_g_arcsec) ** 2
        g_for_fit = ndimage.gaussian_filter(
            g_sub, sigma=math.sqrt(rev_diff_sq) / (2.35482 * float(pixscale_arcsec))
        )
    else:
        g_for_fit = g_sub

    core_mask = (r_arcsec <= 0.8) & np.isfinite(g_raw) & np.isfinite(z_raw)
    if not np.any(core_mask):
        core_mask = r_arcsec <= 1.2

    denom = float(np.sum(z_matched[core_mask] ** 2))
    alpha_g = float(np.sum(g_for_fit[core_mask] * z_matched[core_mask]) / denom) if denom > 1e-12 else 0.0
    alpha_r = float(np.sum(r_sub[core_mask] * z_matched[core_mask]) / denom) if denom > 1e-12 else 0.0
    alpha_g = max(0.0, alpha_g)
    alpha_r = max(0.0, alpha_r)

    res_g = g_for_fit - alpha_g * z_matched
    res_r = r_sub - alpha_r * z_matched
    res_z = np.zeros_like(z_sub)
    return res_g, res_r, res_z


def evaluate_einstein_ring_cutout(
    science_cube: np.ndarray,
    pixscale_arcsec: float = 0.262,
    *,
    resid_cube: np.ndarray | None = None,
    nearby_sources: list[dict[str, Any]] | None = None,
    psf_fwhm_g_arcsec: float = 1.3,
    psf_fwhm_z_arcsec: float = 1.1,
) -> dict[str, Any]:
    """Evaluate LS-DR10-resid (or PSF-matched g - alpha*z fallback) Einstein-ring morphology.

    Returns dict with keys: pass, residual_mode, metrics, checks, artifact_rubric, rejection_reasons.
    """
    g_sci, r_sci, z_sci = _normalize_grz_cube(science_cube)
    h, w = g_sci.shape
    cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
    yy, xx = np.indices((h, w), dtype=float)
    dx_arcsec = (xx - cx) * float(pixscale_arcsec)
    dy_arcsec = (yy - cy) * float(pixscale_arcsec)
    r_arcsec = np.hypot(dx_arcsec, dy_arcsec)
    theta_deg = np.degrees(np.arctan2(dy_arcsec, dx_arcsec))  # [-180, 180]

    if resid_cube is not None:
        res_g_raw, res_r_raw, res_z_raw = _normalize_grz_cube(resid_cube)
        residual_mode = "ls_dr10_resid"
        sci_res_g_raw, sci_res_r_raw, _ = _psf_match_subtract(
            science_cube, r_arcsec, pixscale_arcsec, psf_fwhm_g_arcsec, psf_fwhm_z_arcsec
        )
    else:
        res_g_raw, res_r_raw, res_z_raw = _psf_match_subtract(
            science_cube, r_arcsec, pixscale_arcsec, psf_fwhm_g_arcsec, psf_fwhm_z_arcsec
        )
        sci_res_g_raw, sci_res_r_raw = res_g_raw, res_r_raw
        residual_mode = "psf_matched_g_minus_alpha_z"

    sky_med_g, sky_sig_g = _robust_sky_stats(res_g_raw, r_arcsec)
    sky_med_r, sky_sig_r = _robust_sky_stats(res_r_raw, r_arcsec)
    sky_med_z, sky_sig_z = _robust_sky_stats(res_z_raw, r_arcsec)

    res_g = np.where(np.isfinite(res_g_raw), res_g_raw - sky_med_g, np.nan)
    res_r = np.where(np.isfinite(res_r_raw), res_r_raw - sky_med_r, np.nan)
    res_z = np.where(np.isfinite(res_z_raw), res_z_raw - sky_med_z, np.nan)

    # Core residual check in z within r < 0.8" (and DEV-overshoot negative-core check in R_g)
    core_mask = (r_arcsec < 0.8) & np.isfinite(res_z)
    if np.any(core_mask):
        core_resid_z_snr = float(np.mean(res_z[core_mask]) / sky_sig_z)
    else:
        core_resid_z_snr = 0.0

    core_g_mask = (r_arcsec < 0.9) & np.isfinite(res_g)
    if resid_cube is not None and np.any(core_g_mask):
        core_mean_g_snr = float(np.mean(res_g[core_g_mask]) / sky_sig_g)
    else:
        core_mean_g_snr = 0.0

    # Smooth R_g with sigma = 1.0 px Gaussian and measure smoothed sky noise
    filled_g = np.where(np.isfinite(res_g), res_g, 0.0)
    res_g_smooth = ndimage.gaussian_filter(filled_g, sigma=1.0)
    res_g_smooth = np.where(np.isfinite(res_g), res_g_smooth, np.nan)
    _, smooth_sky_sig_g = _robust_sky_stats(res_g_smooth, r_arcsec)
    snr_g_smooth = res_g_smooth / smooth_sky_sig_g

    annulus_mask = (r_arcsec >= 1.0) & (r_arcsec <= 4.5) & np.isfinite(snr_g_smooth)
    outer_arc_mask = (r_arcsec >= 1.35) & (r_arcsec <= 4.5) & np.isfinite(snr_g_smooth)
    if not np.any(outer_arc_mask):
        outer_arc_mask = annulus_mask
    if not np.any(annulus_mask):
        return {
            "pass": False,
            "residual_mode": residual_mode,
            "metrics": {},
            "checks": {},
            "artifact_rubric": {"pass": False, "notes": "FAIL: empty_annulus"},
            "rejection_reasons": ["EMPTY_ANNULUS"],
            "res_g": res_g,
            "res_g_smooth": res_g_smooth,
            "snr_g_smooth": snr_g_smooth,
        }

    arc_peak_snr = float(np.nanmax(snr_g_smooth[outer_arc_mask]))
    unsmoothed_arc_peak_snr = float(np.nanmax(res_g[outer_arc_mask]) / sky_sig_g)

    # Contrast of residual arc against total science g-band light at the arc peak
    g_sci_med, _ = _robust_sky_stats(g_sci, r_arcsec)
    r_sci_med, _ = _robust_sky_stats(r_sci, r_arcsec)
    g_sci_sub = np.where(np.isfinite(g_sci), g_sci - g_sci_med, 0.0)
    g_sci_smooth = ndimage.gaussian_filter(g_sci_sub, sigma=1.0)
    masked_snr_outer = np.where(outer_arc_mask, snr_g_smooth, -np.inf)
    peak_idx = np.unravel_index(int(np.argmax(masked_snr_outer)), masked_snr_outer.shape)
    arc_to_etg_g_ratio = float(res_g_smooth[peak_idx] / max(float(g_sci_smooth[peak_idx]), 1e-6))

    # Cross-check against science-image PSF-matched (g - alpha*z) so Tractor DEV/SER profile
    # mismatches on plain red ETGs cannot spoof blue arcs.
    sci_med_g, sci_sig_g = _robust_sky_stats(sci_res_g_raw, r_arcsec)
    sci_med_r, sci_sig_r = _robust_sky_stats(sci_res_r_raw, r_arcsec)
    sci_res_g = np.where(np.isfinite(sci_res_g_raw), sci_res_g_raw - sci_med_g, np.nan)
    sci_res_r = np.where(np.isfinite(sci_res_r_raw), sci_res_r_raw - sci_med_r, np.nan)
    sci_filled_g = np.where(np.isfinite(sci_res_g), sci_res_g, 0.0)
    sci_res_g_smooth = np.where(np.isfinite(sci_res_g), ndimage.gaussian_filter(sci_filled_g, sigma=1.0), np.nan)
    _, sci_smooth_sig_g = _robust_sky_stats(sci_res_g_smooth, r_arcsec)
    sci_snr_g_smooth = sci_res_g_smooth / sci_smooth_sig_g
    sci_diff_arc_peak_snr = float(np.nanmax(sci_snr_g_smooth[outer_arc_mask]))

    # 12 azimuthal sectors of 30 deg each covering [-180, 180)
    sector_peaks: list[float] = []
    for k in range(12):
        lo_deg = -180.0 + k * 30.0
        hi_deg = lo_deg + 30.0
        if k == 11:
            sec_mask = annulus_mask & (theta_deg >= lo_deg) & (theta_deg <= hi_deg)
        else:
            sec_mask = annulus_mask & (theta_deg >= lo_deg) & (theta_deg < hi_deg)
        if np.any(sec_mask):
            sector_peaks.append(float(np.nanmax(snr_g_smooth[sec_mask])))
        else:
            sector_peaks.append(0.0)

    sector_arr = np.asarray(sector_peaks, dtype=float)
    n_active_sectors = int(np.sum(sector_arr >= CUT_THRESHOLDS["sector_peak_snr_threshold"]))
    ring_az_coverage = float(n_active_sectors / 12.0)

    sector_nonneg = np.maximum(sector_arr, 0.0)
    mean_sec = float(np.mean(sector_nonneg))
    arc_clump_contrast = float(np.std(sector_nonneg) / max(mean_sec, 1e-6))

    # Color difference: (g - r)_core - (g - r)_arc >= 0.35 mag (verified on residual AND raw science pixels)
    core_sci_mask = (r_arcsec < 0.8) & np.isfinite(g_sci) & np.isfinite(r_sci)
    f_g_core = float(np.sum(g_sci[core_sci_mask] - g_sci_med)) if np.any(core_sci_mask) else 0.0
    f_r_core = float(np.sum(r_sci[core_sci_mask] - r_sci_med)) if np.any(core_sci_mask) else 0.0

    arc_pix_mask = outer_arc_mask & (snr_g_smooth >= 2.5) & np.isfinite(res_r)
    if np.sum(arc_pix_mask) < 4:
        p85 = float(np.nanpercentile(snr_g_smooth[outer_arc_mask], 85.0))
        arc_pix_mask = outer_arc_mask & (snr_g_smooth >= p85) & np.isfinite(res_r)

    n_arc_pix = int(np.sum(arc_pix_mask))
    f_g_arc = float(np.sum(res_g[arc_pix_mask])) if n_arc_pix > 0 else 0.0
    f_r_arc = float(np.sum(res_r[arc_pix_mask])) if n_arc_pix > 0 else 0.0

    if f_g_core > 0.0 and f_r_core > 0.0:
        gr_core = -2.5 * math.log10(f_g_core / f_r_core)
    else:
        gr_core = float("nan")

    if f_g_arc > 0.0 and n_arc_pix > 0:
        f_r_arc_clamped = max(f_r_arc, 0.5 * sky_sig_r * math.sqrt(n_arc_pix))
        gr_arc = -2.5 * math.log10(f_g_arc / f_r_arc_clamped)
    else:
        gr_arc = float("nan")

    delta_gr_color = float(gr_core - gr_arc) if (math.isfinite(gr_core) and math.isfinite(gr_arc)) else -9.9

    # Raw unsubtracted science color at the arc pixels (rejects faint red-galaxy core residuals)
    f_g_tot_arc = float(np.sum(g_sci[arc_pix_mask] - g_sci_med)) if n_arc_pix > 0 else 0.0
    f_r_tot_arc = float(np.sum(r_sci[arc_pix_mask] - r_sci_med)) if n_arc_pix > 0 else 0.0
    if f_g_tot_arc > 0.0 and f_r_tot_arc > 0.0 and math.isfinite(gr_core):
        gr_tot_arc = -2.5 * math.log10(f_g_tot_arc / f_r_tot_arc)
        delta_gr_total = float(gr_core - gr_tot_arc)
    else:
        gr_tot_arc = 99.0
        delta_gr_total = -9.9

    # Also measure (g - r)_arc on science-image PSF-matched difference pixels
    sci_arc_mask = outer_arc_mask & (sci_snr_g_smooth >= 2.5) & np.isfinite(sci_res_r)
    if np.sum(sci_arc_mask) < 4:
        p85_s = float(np.nanpercentile(sci_snr_g_smooth[outer_arc_mask], 85.0))
        sci_arc_mask = outer_arc_mask & (sci_snr_g_smooth >= p85_s) & np.isfinite(sci_res_r)
    n_sci_arc_pix = int(np.sum(sci_arc_mask))
    f_g_sci_arc = float(np.sum(sci_res_g[sci_arc_mask])) if n_sci_arc_pix > 0 else 0.0
    f_r_sci_arc = float(np.sum(sci_res_r[sci_arc_mask])) if n_sci_arc_pix > 0 else 0.0
    if f_g_sci_arc > 0.0 and n_sci_arc_pix > 0 and math.isfinite(gr_core):
        f_r_sci_clamped = max(f_r_sci_arc, 0.5 * sci_sig_r * math.sqrt(n_sci_arc_pix))
        gr_sci_arc = -2.5 * math.log10(f_g_sci_arc / f_r_sci_clamped)
        delta_gr_color_sci = float(gr_core - gr_sci_arc)
    else:
        delta_gr_color_sci = -9.9

    # Tangential alignment via weighted gradient orientation perpendicular to radial vector
    grad_y, grad_x = np.gradient(np.where(np.isfinite(res_g_smooth), res_g_smooth, 0.0))
    grad_sq = grad_x**2 + grad_y**2
    rad_dot = (grad_x * dx_arcsec + grad_y * dy_arcsec) / np.maximum(r_arcsec, 1e-6)
    tan_mask = annulus_mask & (snr_g_smooth >= 1.5)
    if np.sum(tan_mask) < 4:
        tan_mask = annulus_mask & (snr_g_smooth > 0.0)
    denom_grad = float(np.sum(grad_sq[tan_mask]))
    if denom_grad > 1e-12:
        tangential_alignment = float(np.sum((rad_dot[tan_mask] ** 2)) / denom_grad)
    else:
        tangential_alignment = 0.0

    # Artifact rubric in extended_lens mode (allows multi-knot lensed arcs in 1.0"-4.5")
    artifact_rubric = evaluate_cutout_rubric(
        science_cube,
        pixscale_arcsec=float(pixscale_arcsec),
        mode="extended_lens",
        nearby_sources=nearby_sources or [],
        psf_fwhm_arcsec=float(psf_fwhm_g_arcsec),
    )

    checks = {
        "core_resid_z_check": (
            abs(core_resid_z_snr) < CUT_THRESHOLDS["max_abs_core_resid_z_snr"]
            and core_mean_g_snr >= CUT_THRESHOLDS["min_core_mean_g_snr"]
        ),
        "arc_peak_snr_check": (
            arc_peak_snr >= CUT_THRESHOLDS["min_arc_peak_snr"]
            and unsmoothed_arc_peak_snr >= CUT_THRESHOLDS["min_unsmoothed_arc_peak_snr"]
            and sci_diff_arc_peak_snr >= CUT_THRESHOLDS["min_sci_diff_arc_peak_snr"]
            and arc_to_etg_g_ratio >= CUT_THRESHOLDS["min_arc_to_etg_g_ratio"]
        ),
        "ring_az_coverage_check": ring_az_coverage >= CUT_THRESHOLDS["min_ring_az_coverage"],
        "arc_clump_contrast_check": arc_clump_contrast >= CUT_THRESHOLDS["min_arc_clump_contrast"],
        "delta_gr_color_check": (
            delta_gr_color >= CUT_THRESHOLDS["min_delta_gr_color"]
            and delta_gr_color_sci >= CUT_THRESHOLDS["min_delta_gr_color"]
            and delta_gr_total >= CUT_THRESHOLDS["min_delta_gr_total"]
        ),
        "tangential_alignment_check": tangential_alignment >= CUT_THRESHOLDS["min_tangential_alignment"],
        "artifact_rubric_check": bool(artifact_rubric["pass"]),
    }

    rejection_reasons: list[str] = []
    if not checks["core_resid_z_check"]:
        rejection_reasons.append("CORE_RESID_Z_HIGH")
    if not checks["arc_peak_snr_check"]:
        rejection_reasons.append("ARC_PEAK_SNR_LOW")
    if not checks["ring_az_coverage_check"]:
        rejection_reasons.append("RING_AZ_COVERAGE_LOW")
    if not checks["arc_clump_contrast_check"]:
        rejection_reasons.append("ARC_CLUMP_CONTRAST_LOW")
    if not checks["delta_gr_color_check"]:
        rejection_reasons.append("DELTA_GR_COLOR_LOW")
    if not checks["tangential_alignment_check"]:
        rejection_reasons.append("TANGENTIAL_ALIGNMENT_LOW")
    if not checks["artifact_rubric_check"]:
        rejection_reasons.append("ARTIFACT_RUBRIC_FAIL")

    metrics = {
        "sky_sigma_g": round(float(sky_sig_g), 6),
        "sky_sigma_z": round(float(sky_sig_z), 6),
        "core_resid_z_snr": round(float(core_resid_z_snr), 3),
        "core_mean_g_snr": round(float(core_mean_g_snr), 3),
        "arc_peak_snr": round(float(arc_peak_snr), 3),
        "unsmoothed_arc_peak_snr": round(float(unsmoothed_arc_peak_snr), 3),
        "sci_diff_arc_peak_snr": round(float(sci_diff_arc_peak_snr), 3),
        "arc_to_etg_g_ratio": round(float(arc_to_etg_g_ratio), 3),
        "ring_az_coverage": round(float(ring_az_coverage), 4),
        "active_sectors_12": int(n_active_sectors),
        "arc_clump_contrast": round(float(arc_clump_contrast), 3),
        "gr_core": round(float(gr_core), 3) if math.isfinite(gr_core) else None,
        "gr_arc": round(float(gr_arc), 3) if math.isfinite(gr_arc) else None,
        "gr_tot_arc": round(float(gr_tot_arc), 3) if math.isfinite(gr_tot_arc) else None,
        "delta_gr_color": round(float(delta_gr_color), 3),
        "delta_gr_color_sci": round(float(delta_gr_color_sci), 3),
        "delta_gr_total": round(float(delta_gr_total), 3),
        "tangential_alignment": round(float(tangential_alignment), 3),
        "sector_peaks": [round(float(x), 2) for x in sector_peaks],
    }

    return {
        "pass": len(rejection_reasons) == 0,
        "residual_mode": residual_mode,
        "metrics": metrics,
        "checks": checks,
        "artifact_rubric": artifact_rubric,
        "rejection_reasons": rejection_reasons,
        "res_g": res_g,
        "res_g_smooth": res_g_smooth,
        "snr_g_smooth": snr_g_smooth,
    }


def query_gaia_nearby(
    ra_deg: float,
    dec_deg: float,
    *,
    radius_arcsec: float = 90.0,
    session: requests.Session | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Query Gaia DR3 around candidate for foreground star vetting & bright-star halo rubric."""
    radius_deg = float(radius_arcsec) / 3600.0
    adql = f"""
SELECT source_id, ra, dec, parallax, parallax_over_error, pmra, pmdec, pm, phot_g_mean_mag,
       DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_deg:.7f}, {dec_deg:.7f})) * 3600.0 AS sep_arcsec
FROM gaiadr3.gaia_source
WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {radius_deg:.6f}))
  AND (phot_g_mean_mag < 14.5 OR DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_deg:.7f}, {dec_deg:.7f})) * 3600.0 <= 15.0)
ORDER BY sep_arcsec ASC
""".strip()
    df, meta = run_tap_sync(
        adql,
        GAIA_TAP_SYNC,
        fallback_endpoints=GAIA_TAP_FALLBACKS,
        session=session,
        timeout=45.0,
        return_meta=True,
    )
    meta["name"] = f"gaia_cone_{ra_deg:.4f}_{dec_deg:.4f}"
    if df.empty:
        return [], meta
    rows = df.to_dict(orient="records")
    return rows, meta


def query_simbad_cone(
    ra_deg: float,
    dec_deg: float,
    *,
    radius_arcsec: float = 10.0,
    session: requests.Session | None = None,
    skip_simbad_tap: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, Any], bool]:
    """Query SIMBAD TAP (falling back to NED TAP if SIMBAD is unreachable) within radius_arcsec."""
    radius_deg = float(radius_arcsec) / 3600.0
    adql = f"""
SELECT TOP 20 main_id, otype, ra, dec,
       DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_deg:.7f}, {dec_deg:.7f})) * 3600.0 AS sep_arcsec
FROM basic
WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {radius_deg:.6f}))
ORDER BY sep_arcsec ASC
""".strip()
    sim_exc: Exception | None = None
    if not skip_simbad_tap:
        try:
            df, meta = run_tap_sync(
                adql,
                SIMBAD_TAP_SYNC,
                fallback_endpoints=SIMBAD_TAP_FALLBACKS,
                session=session,
                timeout=10.0,
                max_attempts=1,
                return_meta=True,
            )
            meta["name"] = f"simbad_cone_{ra_deg:.4f}_{dec_deg:.4f}"
            rows = [] if df.empty else df.to_dict(orient="records")
            return rows, meta, True
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            sim_exc = exc

    # SIMBAD unreachable -> query NED TAP objdir as extragalactic cross-check
    ned_adql = (
        f"SELECT TOP 10 * FROM objdir "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {radius_deg:.6f}))"
    )
    try:
        df_ned, ned_meta = run_tap_sync(
            ned_adql,
            NED_TAP_SYNC_URL,
            session=session,
            timeout=15.0,
            max_attempts=1,
            return_meta=True,
        )
        ned_meta["name"] = f"ned_cone_fallback_{ra_deg:.4f}_{dec_deg:.4f}"
        ned_rows: list[dict[str, Any]] = []
        if not df_ned.empty:
            c0 = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
            for _, r in df_ned.iterrows():
                r_ra = _finite_float(r.get("ra"))
                r_dec = _finite_float(r.get("dec"))
                sep = (
                    float(c0.separation(SkyCoord(ra=r_ra * u.deg, dec=r_dec * u.deg, frame="icrs")).arcsec)
                    if (r_ra is not None and r_dec is not None)
                    else 0.0
                )
                ned_rows.append(
                    {
                        "main_id": str(r.get("prefname", r.get("name", ""))),
                        "otype": str(r.get("pretype", r.get("type", "G"))),
                        "ra": r_ra,
                        "dec": r_dec,
                        "sep_arcsec": round(sep, 3),
                    }
                )
        return ned_rows, ned_meta, False
    except SandboxNetworkBlockedError:
        raise
    except Exception as ned_exc:
        raise (sim_exc or ned_exc)


def _parse_vizier_asu_tsv(text: str) -> pd.DataFrame:
    """Parse VizieR ASU-TSV text output into a DataFrame."""
    lines = [ln for ln in (text or "").splitlines() if ln.strip() and not ln.startswith("#")]
    if len(lines) < 3:
        return pd.DataFrame()
    header = [h.strip() for h in lines[0].split("\t")]
    # Skip units row (line 1) and dashed separator row (line 2)
    data_start = 1
    if len(lines) > 2 and set(lines[2].replace("\t", "").strip()) <= {"-", " "}:
        data_start = 3
    elif len(lines) > 1 and set(lines[1].replace("\t", "").strip()) <= {"-", " "}:
        data_start = 2
    rows: list[list[str]] = []
    for ln in lines[data_start:]:
        parts = ln.split("\t")
        if len(parts) < len(header):
            parts.extend([""] * (len(header) - len(parts)))
        rows.append([p.strip() for p in parts[: len(header)]])
    return pd.DataFrame(rows, columns=header) if rows else pd.DataFrame(columns=header)


def query_vizier_cfa_known_lenses(
    coords: list[tuple[str, float, float]],
    *,
    radius_arcsec: float = 10.0,
    session: requests.Session | None = None,
) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]], list[str]]:
    """Query VizieR CfA Harvard ASU-TSV mirror concurrently across all 10 known strong-lens catalogs."""
    hits: dict[str, list[dict[str, Any]]] = {cid: [] for cid, _, _ in coords}
    query_records: list[dict[str, Any]] = []
    errors: list[str] = []
    sess = session or get_shared_session()

    def _one_query(cid: str, ra_deg: float, dec_deg: float, cat_label: str, prefix: str) -> tuple[str, dict[str, Any] | None, list[dict[str, Any]], str | None]:
        t0 = time.monotonic()
        params = {
            "-source": prefix,
            "-c": f"{ra_deg:.6f} {dec_deg:+.6f}",
            "-c.rs": f"{float(radius_arcsec):.1f}",
            "-out": "_RAJ2000,_DEJ2000,_r,*",
            "-out.max": "20",
        }
        try:
            resp = request_with_retry("GET", VIZIER_CFA_ASU_URL, params=params, session=sess, timeout=20.0, max_attempts=2)
            df = _parse_vizier_asu_tsv(resp.text)
            elapsed = round(time.monotonic() - t0, 3)
            rec = {
                "name": f"vizier_cfa_{cat_label}_{cid}",
                "endpoint": VIZIER_CFA_ASU_URL,
                "adql_or_params": f"source={prefix} c={ra_deg:.5f},{dec_deg:+.5f} rs={radius_arcsec}",
                "rows_returned": int(len(df)),
                "elapsed_s": elapsed,
            }
            found_hits: list[dict[str, Any]] = []
            if not df.empty:
                for idx, r in df.iterrows():
                    sep = _finite_float(r.get("_r"))
                    if sep is None or sep > float(radius_arcsec):
                        continue
                    lens_id = next(
                        (str(r[col]).strip() for col in ("Name", "ID", "Lens", "ObjID", "SDSS", "DES") if col in df.columns and str(r[col]).strip()),
                        f"{cat_label}_{idx}",
                    )
                    found_hits.append(
                        {
                            "catalog": cat_label,
                            "table_name": prefix,
                            "lens_id": lens_id,
                            "sep_arcsec": round(sep, 3),
                        }
                    )
            return cid, rec, found_hits, None
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            return cid, None, [], f"VizieR CfA {prefix} ({cid}): {exc}"

    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = [
            pool.submit(_one_query, cid, ra_deg, dec_deg, cat_label, prefix)
            for cid, ra_deg, dec_deg in coords
            for cat_label, prefix in KNOWN_LENS_VIZIER_PREFIXES
        ]
        for fut in as_completed(futs):
            cid, rec, f_hits, err = fut.result()
            if rec is not None:
                query_records.append(rec)
            if f_hits:
                hits[cid].extend(f_hits)
            if err is not None:
                errors.append(err)

    return hits, query_records, errors


def resolve_vizier_lens_tables(
    session: requests.Session | None = None,
) -> list[dict[str, str]]:
    """Discover exact VizieR table names and RA/Dec columns for known-lens catalogs."""
    like_clauses = " OR ".join(f"table_name LIKE '{prefix}%'" for _, prefix in KNOWN_LENS_VIZIER_PREFIXES)
    adql = f"""
SELECT t.table_name, c.column_name
FROM TAP_SCHEMA.tables AS t
JOIN TAP_SCHEMA.columns AS c ON t.table_name = c.table_name
WHERE ({like_clauses})
  AND c.column_name IN ('RAJ2000', 'DEJ2000', '_RA', '_DE', 'RA_ICRS', 'DE_ICRS', 'RA', 'DEC', 'ra', 'dec', 'Name', 'ID', 'Lens', 'ObjID')
""".strip()
    df = run_tap_sync(adql, VIZIER_TAP_SYNC, session=session, timeout=15.0, max_attempts=1)
    if df.empty:
        return []

    by_table: dict[str, set[str]] = {}
    for _, row in df.iterrows():
        tname = str(row["table_name"]).strip()
        cname = str(row["column_name"]).strip()
        by_table.setdefault(tname, set()).add(cname)

    resolved: list[dict[str, str]] = []
    for cat_label, prefix in KNOWN_LENS_VIZIER_PREFIXES:
        matching = sorted(t for t in by_table if t.startswith(prefix))
        for tname in matching:
            cols = by_table[tname]
            if {"RAJ2000", "DEJ2000"}.issubset(cols):
                ra_col, dec_col = "RAJ2000", "DEJ2000"
            elif {"RA_ICRS", "DE_ICRS"}.issubset(cols):
                ra_col, dec_col = "RA_ICRS", "DE_ICRS"
            elif {"_RA", "_DE"}.issubset(cols):
                ra_col, dec_col = "_RA", "_DE"
            elif {"RA", "DEC"}.issubset(cols):
                ra_col, dec_col = "RA", "DEC"
            elif {"ra", "dec"}.issubset(cols):
                ra_col, dec_col = "ra", "dec"
            else:
                continue
            id_col = next((c for c in ("Name", "ID", "Lens", "ObjID") if c in cols), ra_col)
            resolved.append(
                {
                    "catalog": cat_label,
                    "table_name": tname,
                    "ra_col": ra_col,
                    "dec_col": dec_col,
                    "id_col": id_col,
                }
            )
            break  # primary table per catalog
    return resolved


def query_vizier_known_lenses_batch(
    coords: list[tuple[str, float, float]],
    tables: list[dict[str, str]],
    *,
    radius_arcsec: float = 10.0,
    session: requests.Session | None = None,
) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]], list[str]]:
    """Query VizieR known-lens catalogs for a list of (candidate_id, ra_deg, dec_deg)."""
    hits: dict[str, list[dict[str, Any]]] = {cid: [] for cid, _, _ in coords}
    query_records: list[dict[str, Any]] = []
    errors: list[str] = []

    if not coords or not tables:
        return hits, query_records, errors

    pad_deg = max(0.02, float(radius_arcsec) / 3600.0)
    cand_coords = SkyCoord(
        ra=[c[1] for c in coords] * u.deg,
        dec=[c[2] for c in coords] * u.deg,
        frame="icrs",
    )

    for tbl in tables:
        tname = tbl["table_name"]
        ra_c = tbl["ra_col"]
        dec_c = tbl["dec_col"]
        id_c = tbl["id_col"]
        box_clauses = [
            f'("{ra_c}" BETWEEN {ra - pad_deg:.5f} AND {ra + pad_deg:.5f} '
            f'AND "{dec_c}" BETWEEN {dec - pad_deg:.5f} AND {dec + pad_deg:.5f})'
            for _, ra, dec in coords
        ]
        # Chunk OR clauses in groups of 25
        for start in range(0, len(box_clauses), 25):
            chunk_boxes = " OR ".join(box_clauses[start : start + 25])
            sel_cols = f'"{ra_c}" AS ra, "{dec_c}" AS dec' if id_c == ra_c else f'"{id_c}" AS lens_id, "{ra_c}" AS ra, "{dec_c}" AS dec'
            adql = f'SELECT {sel_cols} FROM "{tname}" WHERE {chunk_boxes}'
            try:
                df, meta = run_tap_sync(adql, VIZIER_TAP_SYNC, session=session, timeout=45.0, return_meta=True)
                meta["name"] = f"vizier_{tbl['catalog']}_{start}"
                query_records.append(meta)
                if df.empty:
                    continue
                cat_coords = SkyCoord(
                    ra=pd.to_numeric(df["ra"], errors="coerce").to_numpy(dtype=float) * u.deg,
                    dec=pd.to_numeric(df["dec"], errors="coerce").to_numpy(dtype=float) * u.deg,
                    frame="icrs",
                )
                for c_idx, (cid, _, _) in enumerate(coords):
                    seps = cand_coords[c_idx].separation(cat_coords).arcsec
                    match_idx = np.where(seps <= float(radius_arcsec))[0]
                    for m_i in match_idx:
                        row_d = df.iloc[int(m_i)].to_dict()
                        hits[cid].append(
                            {
                                "catalog": tbl["catalog"],
                                "table_name": tname,
                                "lens_id": str(row_d.get("lens_id", f"{tbl['catalog']}_{m_i}")),
                                "sep_arcsec": round(float(seps[int(m_i)]), 3),
                            }
                        )
            except SandboxNetworkBlockedError:
                raise
            except Exception as exc:
                errors.append(f"VizieR {tname}: {exc}")

    return hits, query_records, errors


def classify_known_lens_and_star(
    gaia_rows: list[dict[str, Any]],
    simbad_rows: list[dict[str, Any]],
    vizier_hits: list[dict[str, Any]],
    *,
    gaia_star_radius_arcsec: float = 5.0,
    simbad_radius_arcsec: float = 10.0,
    vizier_radius_arcsec: float = 10.0,
    simbad_available: bool = True,
) -> dict[str, Any]:
    """Pure/mockable exclusion classifier combining Gaia DR3, SIMBAD/NED, and VizieR hits."""
    # 1. Foreground star check in Gaia DR3 within 5"
    fg_star_hit: dict[str, Any] | None = None
    for row in gaia_rows or []:
        sep = _finite_float(row.get("sep_arcsec"))
        if sep is None or sep > float(gaia_star_radius_arcsec):
            continue
        plx_snr = _finite_float(row.get("parallax_over_error")) or 0.0
        pm = _finite_float(row.get("pm"))
        if pm is None:
            pmra = _finite_float(row.get("pmra"))
            pmdec = _finite_float(row.get("pmdec"))
            pm = math.hypot(pmra, pmdec) if (pmra is not None and pmdec is not None) else 0.0
        if plx_snr > 3.0 or pm > 5.0:
            fg_star_hit = {
                "source_id": str(row.get("source_id", "")),
                "sep_arcsec": round(sep, 3),
                "parallax_over_error": round(plx_snr, 2),
                "pm_mas_yr": round(pm, 2),
            }
            break

    # 2. VizieR known lens check within 10"
    vizier_sorted = sorted(
        [h for h in (vizier_hits or []) if (_finite_float(h.get("sep_arcsec")) or 999.0) <= float(vizier_radius_arcsec)],
        key=lambda x: float(x.get("sep_arcsec", 999.0)),
    )
    vizier_match = vizier_sorted[0] if vizier_sorted else None

    # 3. SIMBAD / NED check within 10"
    simbad_sorted = sorted(
        [r for r in (simbad_rows or []) if (_finite_float(r.get("sep_arcsec")) or 999.0) <= float(simbad_radius_arcsec)],
        key=lambda x: float(x.get("sep_arcsec", 999.0)),
    )
    simbad_status = "NOT_IN_SIMBAD" if simbad_available else "SIMBAD_UNAVAILABLE_NED_CLEAR"
    simbad_main_id = ""
    simbad_otype = ""
    simbad_sep: float | str = ""
    simbad_is_lens = False
    simbad_is_disq_nonlens = False

    if simbad_sorted:
        top = simbad_sorted[0]
        simbad_main_id = str(top.get("main_id", "")).strip()
        simbad_otype = str(top.get("otype", "")).strip()
        simbad_sep = round(float(top.get("sep_arcsec", 0.0)), 3)
        ot_up = simbad_otype.upper()
        id_lo = simbad_main_id.lower()

        if ot_up in {"LEG", "LE?", "LEV", "LEI"} or (
            ot_up == "GRG" and any(tok in id_lo for tok in ("lens", "slacs", "bells", "sugohi", "des j", "desi"))
        ):
            simbad_is_lens = True
            simbad_status = "SIMBAD_KNOWN_LENS" if simbad_available else "NED_KNOWN_LENS"
        elif ot_up in SIMBAD_DISQUALIFYING_OTYPES or ot_up.endswith("*"):
            simbad_is_disq_nonlens = True
            simbad_status = "SIMBAD_STAR_OR_QSO_EXCLUDED" if simbad_available else "NED_STAR_OR_QSO_EXCLUDED"
        else:
            simbad_status = "SIMBAD_KNOWN_GALAXY" if simbad_available else "SIMBAD_UNAVAILABLE_NED_GALAXY"

    if vizier_match is not None or simbad_is_lens:
        known_cat = vizier_match["catalog"] if vizier_match else "SIMBAD"
        known_id = vizier_match["lens_id"] if vizier_match else simbad_main_id
        known_sep = vizier_match["sep_arcsec"] if vizier_match else simbad_sep
        return {
            "is_novel": False,
            "is_known_lens": True,
            "is_foreground_star": fg_star_hit is not None,
            "simbad_status": simbad_status,
            "simbad_main_id": simbad_main_id,
            "simbad_otype": simbad_otype,
            "simbad_sep_arcsec": simbad_sep,
            "novelty_status": "KNOWN_LENS_RECOVERED",
            "known_lens_catalog": str(known_cat),
            "known_lens_id": str(known_id),
            "known_lens_sep_arcsec": known_sep,
            "foreground_star": fg_star_hit,
        }

    if fg_star_hit is not None or simbad_is_disq_nonlens:
        return {
            "is_novel": False,
            "is_known_lens": False,
            "is_foreground_star": True,
            "simbad_status": "GAIA_FOREGROUND_STAR_EXCLUDED" if fg_star_hit else simbad_status,
            "simbad_main_id": simbad_main_id,
            "simbad_otype": simbad_otype,
            "simbad_sep_arcsec": simbad_sep,
            "novelty_status": "KNOWN_EXCLUDED",
            "known_lens_catalog": "",
            "known_lens_id": "",
            "known_lens_sep_arcsec": "",
            "foreground_star": fg_star_hit,
        }

    return {
        "is_novel": True,
        "is_known_lens": False,
        "is_foreground_star": False,
        "simbad_status": simbad_status,
        "simbad_main_id": simbad_main_id,
        "simbad_otype": simbad_otype,
        "simbad_sep_arcsec": simbad_sep,
        "novelty_status": "NOVEL_CANDIDATE",
        "known_lens_catalog": "",
        "known_lens_id": "",
        "known_lens_sep_arcsec": "",
        "foreground_star": None,
    }


def render_einstein_ring_4panel(
    output_path: Path | str,
    *,
    candidate_id: str,
    ra_deg: float,
    dec_deg: float,
    color_rgb: np.ndarray | None,
    resid_rgb: np.ndarray | None,
    science_cube: np.ndarray,
    eval_result: dict[str, Any],
    pixscale_arcsec: float = 0.262,
) -> Path:
    """Render 4-panel Einstein ring verification PNG (SPEC Section 4.2)."""
    configure_matplotlib_agg()
    g_sci, _, _ = _normalize_grz_cube(science_cube)
    res_g = eval_result["res_g"]
    metrics = eval_result["metrics"]

    if color_rgb is None:
        # Construct false-color RGB from (z, r, g) if JPEG not passed (already bottom-up FITS)
        g_s, r_s, z_s = _normalize_grz_cube(science_cube)
        rgb_stack = np.stack([z_s, r_s, g_s], axis=-1)
        lo, hi = np.nanpercentile(rgb_stack, [1.0, 99.5])
        color_panel_data = np.clip((rgb_stack - lo) / max(hi - lo, 1e-6), 0.0, 1.0)
    else:
        # fetch_legacysurvey_jpeg returns top-down RGB (row 0 = North), whereas
        # plot_multipanel_cutout renders with origin="lower" (row 0 = South).
        color_arr = np.asarray(color_rgb)
        color_panel_data = color_arr[::-1, :, :] if color_arr.ndim == 3 else color_arr[::-1, :]

    if resid_rgb is None:
        resid_panel_data = res_g
    else:
        resid_arr = np.asarray(resid_rgb)
        resid_panel_data = resid_arr[::-1, :, :] if resid_arr.ndim == 3 else resid_arr[::-1, :]

    annulus_circles = [
        {"radius_arcsec": 1.0, "color": "cyan", "linestyle": "--", "label": '1.0" inner'},
        {"radius_arcsec": 4.5, "color": "lime", "linestyle": "--", "label": '4.5" outer'},
    ]
    metrics_text = (
        f"mode: {eval_result['residual_mode']}\n"
        f"arc_peak_snr: {metrics.get('arc_peak_snr')}\n"
        f"az_cov: {metrics.get('ring_az_coverage')} ({metrics.get('active_sectors_12')}/12)\n"
        f"clump_c: {metrics.get('arc_clump_contrast')}\n"
        f"d(g-r): {metrics.get('delta_gr_color')}\n"
        f"tan_align: {metrics.get('tangential_alignment')}\n"
        f"core_z_snr: {metrics.get('core_resid_z_snr')}"
    )

    panels = [
        {
            "title": "1. LS-DR10 grz Color",
            "data": color_panel_data,
            "pixscale_arcsec": pixscale_arcsec,
            "crosshairs": [{"dx_arcsec": 0.0, "dy_arcsec": 0.0, "color": "lime", "size": 9}],
            "circles": annulus_circles,
        },
        {
            "title": "2. Tractor Residual (ls-dr10-resid)",
            "data": resid_panel_data,
            "pixscale_arcsec": pixscale_arcsec,
            "cmap": "RdBu_r",
            "stretch": "linear",
            "crosshairs": [{"dx_arcsec": 0.0, "dy_arcsec": 0.0, "color": "yellow", "size": 9}],
            "circles": annulus_circles,
        },
        {
            "title": '3. Blue Residual R_g (1.0"-4.5")',
            "data": res_g,
            "pixscale_arcsec": pixscale_arcsec,
            "cmap": "viridis",
            "stretch": "asinh",
            "crosshairs": [{"dx_arcsec": 0.0, "dy_arcsec": 0.0, "color": "white", "size": 9}],
            "circles": annulus_circles,
            "metrics_box": metrics_text,
        },
        {
            "title": "4. g-band FITS + R_g Contours",
            "data": g_sci,
            "contours": eval_result["snr_g_smooth"],
            "pixscale_arcsec": pixscale_arcsec,
            "cmap": "magma",
            "stretch": "asinh",
            "crosshairs": [{"dx_arcsec": 0.0, "dy_arcsec": 0.0, "color": "lime", "size": 9}],
            "circles": annulus_circles,
        },
    ]

    return plot_multipanel_cutout(
        panels,
        output_path,
        title=f"{candidate_id} | ICRS ({ra_deg:.5f}, {dec_deg:+.5f}) | Track 2 Strong-Lens Check",
        figsize=(16.0, 4.4),
        dpi=150,
    )


def _merge_subquery_candidates(
    subquery_a_df: pd.DataFrame,
    subquery_b_df: pd.DataFrame,
) -> pd.DataFrame:
    """Merge Sub-query A and Sub-query B candidate tables without duplicates."""
    frames: list[pd.DataFrame] = []
    if subquery_a_df is not None and not subquery_a_df.empty:
        a = subquery_a_df.copy()
        a["from_a"] = True
        frames.append(a)
    if subquery_b_df is not None and not subquery_b_df.empty:
        b = subquery_b_df.copy()
        b["from_b"] = True
        frames.append(b)
    if not frames:
        return pd.DataFrame()

    if len(frames) == 1:
        df = frames[0]
        df["selection_channel"] = "SUBQUERY_A_RESID" if "from_a" in df.columns else "SUBQUERY_B_COMPANION"
        for col, default in (("companion_sep_arcsec", np.nan), ("companion_g_mag", np.nan), ("companion_g_minus_r", np.nan)):
            if col not in df.columns:
                df[col] = default
        return df

    a_df, b_df = frames[0], frames[1]
    a_df["ls_key"] = a_df["ls_id"].astype(str)
    b_df["ls_key"] = b_df["ls_id"].astype(str)
    b_keys = set(b_df["ls_key"].tolist())
    a_keys = set(a_df["ls_key"].tolist())

    b_lookup = b_df.set_index("ls_key")
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()

    for _, row in a_df.iterrows():
        k = row["ls_key"]
        if k in seen:
            continue
        seen.add(k)
        d = row.to_dict()
        if k in b_keys:
            b_match = b_lookup.loc[k]
            if isinstance(b_match, pd.DataFrame):
                b_match = b_match.iloc[0]
            d["selection_channel"] = "BOTH_A_AND_B"
            d["companion_sep_arcsec"] = b_match.get("companion_sep_arcsec", np.nan)
            d["companion_g_mag"] = b_match.get("companion_g_mag", np.nan)
            d["companion_g_minus_r"] = b_match.get("companion_g_minus_r", np.nan)
        else:
            d["selection_channel"] = "SUBQUERY_A_RESID"
            d["companion_sep_arcsec"] = np.nan
            d["companion_g_mag"] = np.nan
            d["companion_g_minus_r"] = np.nan
        rows.append(d)

    for _, row in b_df.iterrows():
        k = row["ls_key"]
        if k in seen:
            continue
        seen.add(k)
        d = row.to_dict()
        d["selection_channel"] = "SUBQUERY_B_COMPANION"
        rows.append(d)

    merged = pd.DataFrame(rows)
    # Prioritize BOTH_A_AND_B and SUBQUERY_A_RESID (unmodeled blue residuals!), then SUBQUERY_B_COMPANION
    priority_map = {"BOTH_A_AND_B": 0, "SUBQUERY_A_RESID": 1, "SUBQUERY_B_COMPANION": 2}
    merged["_prio"] = merged["selection_channel"].map(priority_map).fillna(3)
    merged["rchisq_g"] = pd.to_numeric(merged["rchisq_g"], errors="coerce").fillna(0.0)
    merged = merged.sort_values(["_prio", "rchisq_g"], ascending=[True, False]).drop(columns=["_prio", "ls_key"], errors="ignore")
    return merged.reset_index(drop=True)


def _build_candidate_record(
    row: dict[str, Any],
    *,
    simbad_status: str = "NOT_IN_SIMBAD",
    simbad_main_id: str = "",
    simbad_otype: str = "",
    simbad_sep_arcsec: float | str = "",
    novelty_status: str = "NOVEL_CANDIDATE",
    cutout_png_path: str = "",
    artifact_rubric_pass: bool = False,
    artifact_rubric_notes: str = "",
    vetting_status: str = "PENDING",
    eval_metrics: dict[str, Any] | None = None,
    residual_mode: str = "",
    known_info: dict[str, Any] | None = None,
) -> CandidateRecord:
    ra_deg = float(row["ra"])
    dec_deg = float(row["dec"])
    cid = make_candidate_id(ra_deg, dec_deg)
    brickid = int(row.get("brickid", 0)) if _finite_float(row.get("brickid")) is not None else 0
    objid = int(row.get("objid", 0)) if _finite_float(row.get("objid")) is not None else 0
    ls_id = str(row.get("ls_id", f"LSDR10_{brickid}_{objid}"))

    m = eval_metrics or {}
    k = known_info or {}

    extra = {
        "ls_id": ls_id,
        "brickid": brickid,
        "objid": objid,
        "morph_type": str(row.get("type", "")).strip(),
        "sersic": round(float(row.get("sersic", 0.0)), 3) if _finite_float(row.get("sersic")) is not None else "",
        "shape_r_arcsec": round(float(row.get("shape_r", 0.0)), 3) if _finite_float(row.get("shape_r")) is not None else "",
        "ellipticity": round(float(row.get("ellipticity", 0.0)), 4) if _finite_float(row.get("ellipticity")) is not None else "",
        "maskbits": int(row.get("maskbits", 0)) if _finite_float(row.get("maskbits")) is not None else 0,
        "ebv": round(float(row.get("ebv", 0.0)), 4) if _finite_float(row.get("ebv")) is not None else "",
        "dered_mag_g": round(float(row.get("dered_mag_g", 0.0)), 3),
        "dered_mag_r": round(float(row.get("dered_mag_r", 0.0)), 3),
        "dered_mag_z": round(float(row.get("dered_mag_z", 0.0)), 3),
        "g_minus_r": round(float(row.get("g_minus_r", float(row["dered_mag_g"]) - float(row["dered_mag_r"]))), 3),
        "r_minus_z": round(float(row.get("r_minus_z", float(row["dered_mag_r"]) - float(row["dered_mag_z"]))), 3),
        "rchisq_g": round(float(row.get("rchisq_g", 0.0)), 3),
        "rchisq_r": round(float(row.get("rchisq_r", 0.0)), 3) if _finite_float(row.get("rchisq_r")) is not None else "",
        "rchisq_z": round(float(row.get("rchisq_z", 0.0)), 3),
        "rchisq_g_z_ratio": round(
            float(row.get("rchisq_g_z_ratio", float(row["rchisq_g"]) / max(float(row["rchisq_z"]), 0.5))), 3
        ),
        "selection_channel": str(row.get("selection_channel", "SUBQUERY_A_RESID")),
        "companion_sep_arcsec": (
            round(float(row["companion_sep_arcsec"]), 3)
            if _finite_float(row.get("companion_sep_arcsec")) is not None
            else ""
        ),
        "companion_g_mag": (
            round(float(row["companion_g_mag"]), 3)
            if _finite_float(row.get("companion_g_mag")) is not None
            else ""
        ),
        "companion_g_minus_r": (
            round(float(row["companion_g_minus_r"]), 3)
            if _finite_float(row.get("companion_g_minus_r")) is not None
            else ""
        ),
        "residual_mode": residual_mode,
        "core_resid_z_snr": m.get("core_resid_z_snr", ""),
        "arc_peak_snr": m.get("arc_peak_snr", ""),
        "ring_az_coverage": m.get("ring_az_coverage", ""),
        "arc_clump_contrast": m.get("arc_clump_contrast", ""),
        "delta_gr_color": m.get("delta_gr_color", ""),
        "tangential_alignment": m.get("tangential_alignment", ""),
        "known_lens_catalog": k.get("known_lens_catalog", ""),
        "known_lens_id": k.get("known_lens_id", ""),
        "known_lens_sep_arcsec": k.get("known_lens_sep_arcsec", ""),
    }

    return CandidateRecord.from_coordinates(
        candidate_id=cid,
        track=TRACK_NAME,
        coord_epoch="J2000.0",
        ra_deg=ra_deg,
        dec_deg=dec_deg,
        primary_catalog_id=ls_id,
        secondary_catalog_ids=f"brickid={brickid};objid={objid}",
        simbad_status=simbad_status,
        simbad_main_id=simbad_main_id,
        simbad_otype=simbad_otype,
        simbad_sep_arcsec=simbad_sep_arcsec,
        novelty_status=novelty_status,
        target_portal=TARGET_PORTAL,
        secondary_portals="",
        cutout_png_path=cutout_png_path,
        lightcurve_png_path="",
        artifact_rubric_pass=artifact_rubric_pass,
        artifact_rubric_notes=artifact_rubric_notes,
        vetting_status=vetting_status,
        extra_fields=extra,
    )


def _fitscol(tab: Any, name: str) -> np.ndarray:
    """Case-insensitive FITS table column accessor."""
    names = tab.names
    if name in names:
        return np.asarray(tab[name])
    up = name.upper()
    if up in names:
        return np.asarray(tab[up])
    lo = name.lower()
    if lo in names:
        return np.asarray(tab[lo])
    raise KeyError(f"Column {name!r} not found in FITS table")


def parse_tractor_table_array(tab: Any, *, etg_only_prefilter: bool = False) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Vectorized parser for LS DR10 Tractor/Sweep FITS recarray -> (etg_or_all_df, blue_df)."""
    if tab is None or len(tab) == 0:
        return pd.DataFrame(), pd.DataFrame()

    ra = _fitscol(tab, "ra").astype(float)
    dec = _fitscol(tab, "dec").astype(float)
    maskbits = _fitscol(tab, "maskbits").astype(np.int64)
    ebv = _fitscol(tab, "ebv").astype(float)
    flux_g = _fitscol(tab, "flux_g").astype(float)
    flux_r = _fitscol(tab, "flux_r").astype(float)
    flux_z = _fitscol(tab, "flux_z").astype(float)
    mw_g = np.maximum(_fitscol(tab, "mw_transmission_g").astype(float), 1e-6)
    mw_r = np.maximum(_fitscol(tab, "mw_transmission_r").astype(float), 1e-6)
    mw_z = np.maximum(_fitscol(tab, "mw_transmission_z").astype(float), 1e-6)

    with np.errstate(divide="ignore", invalid="ignore"):
        mag_g = np.where(flux_g > 0.0, 22.5 - 2.5 * np.log10(flux_g / mw_g), 99.0)
        mag_r = np.where(flux_r > 0.0, 22.5 - 2.5 * np.log10(flux_r / mw_r), 99.0)
        mag_z = np.where(flux_z > 0.0, 22.5 - 2.5 * np.log10(flux_z / mw_z), 99.0)

    def _subset_df(mask: np.ndarray) -> pd.DataFrame:
        idx = np.where(mask)[0]
        if idx.size == 0:
            return pd.DataFrame()
        brickid = _fitscol(tab, "brickid")[idx].astype(np.int64)
        objid = _fitscol(tab, "objid")[idx].astype(np.int64)
        types_raw = _fitscol(tab, "type")[idx]
        return pd.DataFrame(
            {
                "ls_id": [f"DR10_{int(b)}_{int(o)}" for b, o in zip(brickid, objid)],
                "brickid": brickid,
                "objid": objid,
                "ra": ra[idx],
                "dec": dec[idx],
                "type": [t.decode().strip() if isinstance(t, bytes) else str(t).strip() for t in types_raw],
                "sersic": _fitscol(tab, "sersic")[idx].astype(float),
                "shape_r": _fitscol(tab, "shape_r")[idx].astype(float),
                "shape_e1": _fitscol(tab, "shape_e1")[idx].astype(float),
                "shape_e2": _fitscol(tab, "shape_e2")[idx].astype(float),
                "maskbits": maskbits[idx],
                "ebv": ebv[idx],
                "nobs_g": _fitscol(tab, "nobs_g")[idx].astype(np.int64),
                "nobs_r": _fitscol(tab, "nobs_r")[idx].astype(np.int64),
                "nobs_z": _fitscol(tab, "nobs_z")[idx].astype(np.int64),
                "flux_g": flux_g[idx],
                "flux_r": flux_r[idx],
                "flux_z": flux_z[idx],
                "rchisq_g": _fitscol(tab, "rchisq_g")[idx].astype(float),
                "rchisq_r": _fitscol(tab, "rchisq_r")[idx].astype(float),
                "rchisq_z": _fitscol(tab, "rchisq_z")[idx].astype(float),
                "dered_mag_g": mag_g[idx],
                "dered_mag_r": mag_r[idx],
                "dered_mag_z": mag_z[idx],
            }
        )

    if not etg_only_prefilter:
        all_df = _subset_df(np.ones(len(ra), dtype=bool))
        return all_df, pd.DataFrame()

    # Fast vectorized prefilter for huge sweep files (millions of rows -> thousands of ETGs)
    sersic = _fitscol(tab, "sersic").astype(float)
    shape_r = _fitscol(tab, "shape_r").astype(float)
    shape_e1 = _fitscol(tab, "shape_e1").astype(float)
    shape_e2 = _fitscol(tab, "shape_e2").astype(float)
    nobs_g = _fitscol(tab, "nobs_g").astype(np.int64)
    nobs_r = _fitscol(tab, "nobs_r").astype(np.int64)
    nobs_z = _fitscol(tab, "nobs_z").astype(np.int64)
    rchisq_z = _fitscol(tab, "rchisq_z").astype(float)
    raw_types = np.asarray(_fitscol(tab, "type"))
    is_dev = (raw_types == b"DEV") | (raw_types == "DEV")
    is_ser3 = ((raw_types == b"SER") | (raw_types == "SER")) & (sersic >= 3.0)

    etg_mask = (
        (dec >= -65.0)
        & (dec <= 32.0)
        & (ebv < 0.15)
        & ((maskbits == 0) | (maskbits == 4096))
        & (is_dev | is_ser3)
        & (np.hypot(shape_e1, shape_e2) < 0.45)
        & (nobs_g >= 2)
        & (nobs_r >= 2)
        & (nobs_z >= 2)
        & (mag_r >= 16.5)
        & (mag_r <= 20.5)
        & ((mag_g - mag_r) > 1.1)
        & ((mag_r - mag_z) > 0.55)
        & (shape_r >= 0.6)
        & (shape_r <= 3.5)
        & (flux_g > 0.0)
        & (flux_r > 0.0)
        & (flux_z > 0.0)
        & (rchisq_z < 2.0)
    )
    blue_mask = (
        (dec >= -65.0)
        & (dec <= 32.0)
        & (ebv < 0.15)
        & ((maskbits == 0) | (maskbits == 4096))
        & (flux_g > 0.0)
        & (flux_r > 0.0)
        & (mag_g >= 19.5)
        & (mag_g <= 23.8)
        & ((mag_g - mag_r) < 0.7)
    )
    etg_df = select_etg_deflectors(_subset_df(etg_mask))
    blue_df = _subset_df(blue_mask)
    return etg_df, blue_df


def parse_tractor_brick_fits(fits_bytes: bytes) -> pd.DataFrame:
    """Parse an official Legacy Survey DR10 Tractor FITS brick table into ls_dr10.tractor schema."""
    with fits.open(io.BytesIO(fits_bytes)) as hdul:
        df, _ = parse_tractor_table_array(hdul[1].data, etg_only_prefilter=False)
        return df


def discover_nersc_sweep_files(
    *,
    preferred_prefixes: tuple[str, ...] = (
        "sweep-020m030-",
        "sweep-025m030-",
        "sweep-020m025-",
        "sweep-025m025-",
        "sweep-030m030-",
        "sweep-015m030-",
        "sweep-320m005-",
        "sweep-330p000-",
    ),
    max_sweeps: int = 3,
    session: requests.Session | None = None,
) -> list[str]:
    """Discover exact sweep filenames from NERSC DR10 sweep/10.1/ directory index."""
    sess = session or get_shared_session()
    for subdir in ("10.1", "10.0"):
        url = f"{NERSC_DR10_BASE_URL}/south/sweep/{subdir}/"
        try:
            resp = request_with_retry("GET", url, session=sess, timeout=20.0, max_attempts=1)
            found = sorted(set(re.findall(r'(sweep-[0-9]{3}[pm][0-9]{3}-[0-9]{3}[pm][0-9]{3}\.fits(?:\.gz)?)', resp.text)))
            print(f"[einstein_rings] Sweep index {subdir}: {len(found)} files", flush=True)
            if not found:
                continue
            chosen: list[str] = []
            for pref in preferred_prefixes:
                for fname in found:
                    if fname.startswith(pref):
                        chosen.append(f"{subdir}/{fname}")
                        break
                if len(chosen) >= int(max_sweeps):
                    break
            if chosen:
                return chosen
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            print(f"[einstein_rings] Sweep index {subdir} err: {exc}", flush=True)
            continue
    return []


def fetch_nersc_sweep_etgs_and_blues(
    sweep_relpaths: list[str],
    *,
    session: requests.Session | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, list[dict[str, Any]], list[str]]:
    """Stream official NERSC DR10 10x5 deg sweep FITS files and extract clean ETGs + blue sources."""
    sess = session or get_shared_session()
    sweep_dir = CACHE_ROOT / "sweeps"
    sweep_dir.mkdir(parents=True, exist_ok=True)
    base_sweep_url = f"{NERSC_DR10_BASE_URL}/south/sweep/"

    etg_parts: list[pd.DataFrame] = []
    blue_parts: list[pd.DataFrame] = []
    queries: list[dict[str, Any]] = []
    errors: list[str] = []

    for relpath in sweep_relpaths:
        url = f"{base_sweep_url}{relpath}"
        fname = Path(relpath).name
        local_path = sweep_dir / fname
        t0 = time.monotonic()
        try:
            if not local_path.is_file() or local_path.stat().st_size < 1_000_000:
                print(f"[einstein_rings] Downloading DR10 sweep {relpath}...", flush=True)
                with request_with_retry("GET", url, session=sess, timeout=240.0, max_attempts=2, stream=True) as resp:
                    tmp_path = local_path.with_suffix(".tmp")
                    with tmp_path.open("wb") as fh:
                        for chunk in resp.iter_content(chunk_size=1024 * 1024):
                            if chunk:
                                fh.write(chunk)
                    tmp_path.replace(local_path)
            with fits.open(local_path, memmap=True) as hdul:
                etg_df, blue_df = parse_tractor_table_array(hdul[1].data, etg_only_prefilter=True)
            elapsed = round(time.monotonic() - t0, 3)
            queries.append(
                {
                    "name": f"nersc_sweep_{fname}",
                    "endpoint": url,
                    "adql_or_params": relpath,
                    "rows_returned": int(len(etg_df)),
                    "elapsed_s": elapsed,
                }
            )
            print(
                f"[einstein_rings]   Sweep {fname}: {len(etg_df)} clean ETGs, {len(blue_df)} blue sources ({elapsed}s)",
                flush=True,
            )
            if not etg_df.empty:
                etg_parts.append(etg_df)
            if not blue_df.empty:
                blue_parts.append(blue_df)
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            errors.append(f"Sweep {relpath} failed: {exc}")

    all_etg = pd.concat(etg_parts, ignore_index=True) if etg_parts else pd.DataFrame()
    all_blue = pd.concat(blue_parts, ignore_index=True) if blue_parts else pd.DataFrame()
    return all_etg, all_blue, queries, errors


def fetch_nersc_bricks_index(
    *,
    session: requests.Session | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Download and cache the official LS DR10 South survey-bricks FITS table from NERSC."""
    cache_path = CACHE_ROOT / "survey-bricks-dr10-south.fits.gz"
    url = f"{NERSC_DR10_BASE_URL}/south/survey-bricks-dr10-south.fits.gz"
    t0 = time.monotonic()
    if not cache_path.is_file() or cache_path.stat().st_size < 10000:
        resp = request_with_retry("GET", url, session=session, timeout=45.0, max_attempts=2)
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_bytes(resp.content)

    with fits.open(cache_path) as hdul:
        tab = hdul[1].data
        cols = set(tab.names)
        df = pd.DataFrame(
            {
                "brickname": [
                    b.decode().strip() if isinstance(b, bytes) else str(b).strip() for b in tab["brickname"]
                ],
                "ra": np.asarray(tab["ra"], dtype=float),
                "dec": np.asarray(tab["dec"], dtype=float),
                "brickid": np.asarray(tab["brickid"], dtype=np.int64) if "brickid" in cols else np.arange(len(tab)),
                "nobs_med_g": np.asarray(tab["nobs_med_g"], dtype=float) if "nobs_med_g" in cols else np.full(len(tab), 3.0),
                "nobs_med_r": np.asarray(tab["nobs_med_r"], dtype=float) if "nobs_med_r" in cols else np.full(len(tab), 3.0),
                "nobs_med_z": np.asarray(tab["nobs_med_z"], dtype=float) if "nobs_med_z" in cols else np.full(len(tab), 3.0),
            }
        )
    elapsed = round(time.monotonic() - t0, 3)
    meta = {
        "name": "nersc_survey_bricks_dr10_south",
        "endpoint": url,
        "adql_or_params": "survey-bricks-dr10-south.fits.gz",
        "rows_returned": int(len(df)),
        "elapsed_s": elapsed,
    }
    return df, meta


def fetch_tile_bricks_datalab(
    tile: SpatialTile,
    *,
    session: requests.Session | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Query NOIRLab Data Lab ls_dr10.bricks_s for brickid/brickname in a tile."""
    adql = (
        f"SELECT brickid, brickname, ra, dec FROM ls_dr10.bricks_s "
        f"WHERE ra BETWEEN {tile.ra_min} AND {tile.ra_max} "
        f"AND dec BETWEEN {tile.dec_min} AND {tile.dec_max}"
    )
    df, meta = run_tap_sync(adql, DATALAB_TAP_SYNC, session=session, timeout=15.0, max_attempts=1, return_meta=True)
    meta["name"] = f"bricks_s_{tile.label}"
    return df, meta


def fetch_nersc_tractor_brick(
    brickname: str,
    dec_deg: float,
    *,
    session: requests.Session | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Download official Legacy Survey DR10 Tractor FITS brick catalog from NERSC."""
    hemi = "south" if float(dec_deg) < 32.375 else "north"
    ra3 = str(brickname).strip()[:3]
    url = f"{NERSC_DR10_BASE_URL}/{hemi}/tractor/{ra3}/tractor-{str(brickname).strip()}.fits"
    t0 = time.monotonic()
    resp = request_with_retry("GET", url, session=session, timeout=35.0, max_attempts=2)
    df = parse_tractor_brick_fits(resp.content)
    elapsed = round(time.monotonic() - t0, 3)
    meta = {
        "name": f"nersc_tractor_{brickname}",
        "endpoint": url,
        "adql_or_params": f"brickname={brickname}",
        "rows_returned": int(len(df)),
        "elapsed_s": elapsed,
    }
    return df, meta


def _run_datalab_query_with_async_fallback(
    adql: str,
    name: str,
    *,
    session: requests.Session | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    df, meta = run_tap_sync(
        adql, DATALAB_TAP_SYNC, session=session, timeout=20.0, max_attempts=1, return_meta=True
    )
    meta["name"] = name
    return df, meta


def run_track(
    output_dir: Path | str | None = None,
    max_candidates: int | None = None,
    dry_run: bool = False,
    *,
    max_tiles: int = 16,
    tile_size_deg: float = 2.0,
    bricks_per_tile: int = 6,
    max_cutouts_to_vet: int = 85,
    session: requests.Session | None = None,
) -> dict[str, Any]:
    """Execute Track 2 (Einstein Rings / Strong Lenses) query, cutout vetting, and exclusion."""
    out_dir = Path(output_dir) if output_dir is not None else TRACK_OUTPUT_DIRS[TRACK_NAME]
    cutouts_dir = out_dir / "cutouts"
    out_dir.mkdir(parents=True, exist_ok=True)
    cutouts_dir.mkdir(parents=True, exist_ok=True)

    funnel_path = out_dir / "query_funnel.json"
    raw_csv_path = out_dir / "raw_candidates.csv"
    vetted_csv_path = out_dir / "vetted_candidates.csv"
    audit_json_path = out_dir / "vetting_audit.json"

    funnel = QueryFunnel(track=TRACK_NAME, cut_thresholds=dict(CUT_THRESHOLDS))
    audit = VettingAudit(track=TRACK_NAME)

    tiles = build_high_b_tiles(
        tile_size_deg=tile_size_deg,
        min_abs_b_deg=CUT_THRESHOLDS["min_abs_galactic_b_deg"],
        max_tiles=max_tiles,
    )

    if dry_run:
        funnel.funnel_steps.append(
            FunnelStep(
                step="tile_planning_dry_run",
                criterion=f"|b| > {CUT_THRESHOLDS['min_abs_galactic_b_deg']} deg, {tile_size_deg}x{tile_size_deg} deg tiles",
                count_in=len(tiles),
                count_out=len(tiles),
                rejected=0,
            )
        )
        write_candidates_csv([], raw_csv_path, extra_columns=EINSTEIN_RING_EXTRA_COLUMNS, require_vetted=False)
        write_candidates_csv([], vetted_csv_path, extra_columns=EINSTEIN_RING_EXTRA_COLUMNS, require_vetted=True)
        write_vetting_audit(audit, audit_json_path)
        write_query_funnel(funnel, funnel_path)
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

    sess = session or get_shared_session()
    sub_a_frames: list[pd.DataFrame] = []
    sub_b_frames: list[pd.DataFrame] = []
    total_base_etgs = 0
    datalab_tractor_down = False
    datalab_bricks_down = False
    nersc_bricks_index: pd.DataFrame | None = None

    for t_idx, tile in enumerate(tiles, start=1):
        print(f"[einstein_rings] Querying tile {t_idx}/{len(tiles)}: {tile.label} (|b|={abs(tile.gal_b_center):.1f})", flush=True)
        # Step 1: Try NOIRLab Data Lab ls_dr10.tractor Sub-query A + Sub-query B (skip if already down)
        datalab_ok = False
        if not datalab_tractor_down:
            try:
                adql_a = build_subquery_a_adql(tile, top_n=500)
                df_a, meta_a = _run_datalab_query_with_async_fallback(adql_a, f"subquery_a_{tile.label}", session=sess)
                funnel.queries.append(meta_a)
                print(f"[einstein_rings]   DataLab Sub-query A: {len(df_a)} rows ({meta_a['elapsed_s']}s)", flush=True)
                if not df_a.empty:
                    sub_a_frames.append(select_etg_deflectors(df_a))
                adql_etg = build_etg_base_adql(tile, top_n=400)
                df_etg, meta_etg = _run_datalab_query_with_async_fallback(adql_etg, f"etg_base_{tile.label}", session=sess)
                funnel.queries.append(meta_etg)
                df_etg_clean = select_etg_deflectors(df_etg)
                total_base_etgs += len(df_etg_clean)
                if not df_etg_clean.empty:
                    df_etg_clean = df_etg_clean.sort_values("rchisq_g", ascending=False).reset_index(drop=True)
                    etg_target = df_etg_clean.head(50)
                    coord_pairs = [(float(r["ra"]), float(r["dec"])) for _, r in etg_target.iterrows()]
                    blue_parts: list[pd.DataFrame] = []
                    for b_start in range(0, len(coord_pairs), 25):
                        batch = coord_pairs[b_start : b_start + 25]
                        adql_blue = build_blue_companions_boxes_adql(batch, half_box_arcsec=5.5)
                        df_blue, meta_blue = _run_datalab_query_with_async_fallback(
                            adql_blue, f"blue_comp_{tile.label}_b{b_start}", session=sess
                        )
                        funnel.queries.append(meta_blue)
                        if not df_blue.empty:
                            blue_parts.append(df_blue)
                    if blue_parts:
                        df_blue_tile = pd.concat(blue_parts, ignore_index=True).drop_duplicates(subset=["ls_id"])
                        paired = pair_blue_companions_local(etg_target, df_blue_tile, min_sep_arcsec=1.0, max_sep_arcsec=4.5)
                        if not paired.empty:
                            sub_b_frames.append(paired)
                datalab_ok = True
            except SandboxNetworkBlockedError as exc:
                funnel.errors.append(f"SandboxNetworkBlockedError on {tile.label}: {exc}")
                break
            except Exception as dl_exc:
                datalab_tractor_down = True
                funnel.errors.append(f"{tile.label} DataLab ls_dr10.tractor fallback to NERSC bricks: {dl_exc}")
                print(f"[einstein_rings]   DataLab tractor timed out; using official NERSC DR10 Tractor bricks...", flush=True)

        if not datalab_ok:
            # Try wide NERSC DR10 sweep catalog once when DataLab is down (covers 75 sq deg fast!)
            if t_idx == 1 and datalab_tractor_down:
                try:
                    sweep_files = discover_nersc_sweep_files(max_sweeps=3, session=sess)
                    if sweep_files:
                        sw_etg, sw_blue, sw_queries, sw_errs = fetch_nersc_sweep_etgs_and_blues(
                            sweep_files, session=sess
                        )
                        funnel.queries.extend(sw_queries)
                        funnel.errors.extend(sw_errs)
                        if not sw_etg.empty:
                            total_base_etgs += len(sw_etg)
                            sub_a_sw = sw_etg[
                                (sw_etg["rchisq_g"] > CUT_THRESHOLDS["subquery_a_min_rchisq_g"])
                                & (sw_etg["rchisq_g_z_ratio"] > CUT_THRESHOLDS["subquery_a_min_rchisq_g_z_ratio"])
                            ]
                            if not sub_a_sw.empty:
                                sub_a_frames.append(sub_a_sw)
                            if not sw_blue.empty:
                                # Pair ETGs with tight blue companions (1.0"-4.5")
                                paired_sw = pair_blue_companions_local(
                                    sw_etg, sw_blue, min_sep_arcsec=1.0, max_sep_arcsec=4.5
                                )
                                if not paired_sw.empty:
                                    sub_b_frames.append(paired_sw)
                            print(
                                f"[einstein_rings] Wide sweep yield: ETGs={total_base_etgs}, "
                                f"Sub-query A={sum(len(x) for x in sub_a_frames)}, "
                                f"Sub-query B={sum(len(x) for x in sub_b_frames)}",
                                flush=True,
                            )
                            break  # 100 sq deg sweep supersedes small tile loop
                except SandboxNetworkBlockedError:
                    raise
                except Exception as sw_exc:
                    funnel.errors.append(f"Wide sweep fallback failed ({sw_exc}); continuing per-tile bricks")

            try:
                bricks_df = pd.DataFrame()
                if not datalab_bricks_down:
                    try:
                        bricks_df, b_meta = fetch_tile_bricks_datalab(tile, session=sess)
                        funnel.queries.append(b_meta)
                    except SandboxNetworkBlockedError:
                        raise
                    except Exception as b_exc:
                        datalab_bricks_down = True
                        funnel.errors.append(f"DataLab ls_dr10.bricks_s unavailable ({b_exc}); using NERSC survey-bricks-dr10-south")
                        print(f"[einstein_rings]   DataLab bricks_s timed out; fetching NERSC survey-bricks-dr10-south index...", flush=True)

                if bricks_df.empty and datalab_bricks_down:
                    if nersc_bricks_index is None:
                        nersc_bricks_index, nb_meta = fetch_nersc_bricks_index(session=sess)
                        funnel.queries.append(nb_meta)
                        print(f"[einstein_rings]   Loaded NERSC brick index: {len(nersc_bricks_index)} bricks", flush=True)
                    bricks_df = nersc_bricks_index[
                        nersc_bricks_index["ra"].between(tile.ra_min, tile.ra_max)
                        & nersc_bricks_index["dec"].between(tile.dec_min, tile.dec_max)
                        & (nersc_bricks_index["nobs_med_g"] >= 2)
                        & (nersc_bricks_index["nobs_med_r"] >= 2)
                        & (nersc_bricks_index["nobs_med_z"] >= 2)
                    ]

                if bricks_df.empty:
                    continue
                chosen_bricks = bricks_df.head(int(bricks_per_tile)).to_dict(orient="records")
                with ThreadPoolExecutor(max_workers=6) as pool:
                    fut_map = {
                        pool.submit(
                            fetch_nersc_tractor_brick,
                            str(b["brickname"]),
                            float(b["dec"]),
                            session=sess,
                        ): b
                        for b in chosen_bricks
                    }
                    for fut in as_completed(fut_map):
                        try:
                            df_brick, n_meta = fut.result()
                            funnel.queries.append(n_meta)
                            if df_brick.empty:
                                continue
                            etg_df = select_etg_deflectors(df_brick)
                            total_base_etgs += len(etg_df)
                            if etg_df.empty:
                                continue
                            sub_a_brick = etg_df[
                                (etg_df["rchisq_g"] > CUT_THRESHOLDS["subquery_a_min_rchisq_g"])
                                & (etg_df["rchisq_g_z_ratio"] > CUT_THRESHOLDS["subquery_a_min_rchisq_g_z_ratio"])
                            ]
                            if not sub_a_brick.empty:
                                sub_a_frames.append(sub_a_brick)
                            blue_brick = df_brick[
                                (df_brick["maskbits"].isin([0, 4096]))
                                & (df_brick["flux_g"] > 0.0)
                                & (df_brick["flux_r"] > 0.0)
                                & (df_brick["dered_mag_g"].between(19.5, 23.8))
                                & ((df_brick["dered_mag_g"] - df_brick["dered_mag_r"]) < 0.7)
                            ]
                            if not blue_brick.empty:
                                paired_brick = pair_blue_companions_local(
                                    etg_df, blue_brick, min_sep_arcsec=1.0, max_sep_arcsec=4.5
                                )
                                if not paired_brick.empty:
                                    sub_b_frames.append(paired_brick)
                        except SandboxNetworkBlockedError:
                            raise
                        except Exception as br_exc:
                            funnel.errors.append(f"Brick fetch error in {tile.label}: {br_exc}")
                print(
                    f"[einstein_rings]   Tile {t_idx} bricks={len(chosen_bricks)}, cum_ETGs={total_base_etgs}, "
                    f"cum_A={sum(len(x) for x in sub_a_frames)}, cum_B={sum(len(x) for x in sub_b_frames)}",
                    flush=True,
                )
            except SandboxNetworkBlockedError as exc:
                funnel.errors.append(f"SandboxNetworkBlockedError on {tile.label} bricks: {exc}")
                break
            except Exception as tile_exc:
                funnel.errors.append(f"{tile.label} bricks fallback failed: {tile_exc}")
                print(f"[einstein_rings]   Tile {t_idx} error: {tile_exc}", flush=True)

    df_sub_a = pd.concat(sub_a_frames, ignore_index=True) if sub_a_frames else pd.DataFrame()
    df_sub_b = pd.concat(sub_b_frames, ignore_index=True) if sub_b_frames else pd.DataFrame()
    merged_df = _merge_subquery_candidates(df_sub_a, df_sub_b)

    funnel.funnel_steps.append(
        FunnelStep(
            step="tile_etg_base_selection",
            criterion="High-|b| (>20 deg), clean ETG (DEV or SER>=3, e<0.45, g-r>1.1, r-z>0.55, rchisq_z<2.0)",
            count_in=len(tiles),
            count_out=int(total_base_etgs),
            rejected=0,
        )
    )
    funnel.funnel_steps.append(
        FunnelStep(
            step="subquery_a_and_b_union",
            criterion='Sub-query A (rchisq_g>1.8 & ratio>1.25) UNION Sub-query B (blue companion 1.0"-4.5")',
            count_in=int(total_base_etgs),
            count_out=int(len(merged_df)),
            rejected=max(0, int(total_base_etgs) - int(len(merged_df))),
        )
    )

    raw_records: list[CandidateRecord] = []
    for _, row in merged_df.iterrows():
        raw_records.append(_build_candidate_record(row.to_dict(), vetting_status="RAW_CANDIDATE"))

    write_candidates_csv(raw_records, raw_csv_path, extra_columns=EINSTEIN_RING_EXTRA_COLUMNS, require_vetted=False)

    # Cap cutout downloads to reasonable batch size (or user max_candidates * 4)
    eval_limit = max_cutouts_to_vet
    if max_candidates is not None:
        eval_limit = max(int(max_candidates) * 5, int(max_candidates))
    eval_df = merged_df.head(eval_limit).copy()

    # Resolve VizieR known-lens tables once (with CfA Harvard ASU-TSV fallback if CDS TAP is down)
    vizier_tables: list[dict[str, str]] = []
    use_vizier_cfa_fallback = False
    if not eval_df.empty:
        try:
            vizier_tables = resolve_vizier_lens_tables(session=sess)
            if not vizier_tables:
                use_vizier_cfa_fallback = True
        except SandboxNetworkBlockedError as exc:
            funnel.errors.append(f"VizieR table resolution blocked: {exc}")
        except Exception as exc:
            use_vizier_cfa_fallback = True
            funnel.errors.append(f"VizieR CDS TAP unavailable (falling back to VizieR CfA ASU-TSV): {exc}")

    # Evaluate cutouts & morphology first, then batch cross-match survivors (or evaluate all in eval_df)
    morph_survivors: list[tuple[dict[str, Any], dict[str, Any], np.ndarray, np.ndarray | None, np.ndarray | None]] = []
    cutout_passed_count = 0

    print(
        f"[einstein_rings] Merged candidates={len(merged_df)}, evaluating top {len(eval_df)} cutouts (paced to avoid 429)...",
        flush=True,
    )

    eval_rows = [row.to_dict() for _, row in eval_df.iterrows()]
    for c_idx, row_d in enumerate(eval_rows, start=1):
        ra_deg = float(row_d["ra"])
        dec_deg = float(row_d["dec"])
        cid = make_candidate_id(ra_deg, dec_deg)
        if c_idx == 1 or c_idx % 10 == 0 or c_idx == len(eval_rows):
            print(f"[einstein_rings]   Cutout {c_idx}/{len(eval_rows)} (survivors={cutout_passed_count}): {cid}", flush=True)

        try:
            sci_fits = fetch_legacysurvey_fits(ra_deg, dec_deg, layer="ls-dr10", size=96, pixscale=0.262, bands="grz", session=sess)
            res_fits = fetch_legacysurvey_fits(ra_deg, dec_deg, layer="ls-dr10-resid", size=96, pixscale=0.262, bands="grz", session=sess)
            time.sleep(0.6)
        except SandboxNetworkBlockedError as exc:
            funnel.errors.append(f"Cutout download blocked at {cid}: {exc}")
            break
        except Exception as exc:
            if "429" in str(exc):
                time.sleep(8.0)
            funnel.errors.append(f"Cutout download failed for {cid}: {exc}")
            audit.records.append(
                VettingAuditRecord(
                    candidate_id=cid,
                    track=TRACK_NAME,
                    vetting_status="REJECTED_CUTOUT_FETCH_ERROR",
                    novelty_status="UNKNOWN",
                    simbad_status="NOT_CHECKED",
                    target_portal=TARGET_PORTAL,
                    checks={"cutout_download": False},
                    rejection_reasons=["CUTOUT_FETCH_ERROR"],
                    measurements={},
                    coordinates={"ra_deg": ra_deg, "dec_deg": dec_deg, "coord_epoch": "J2000.0"},
                )
            )
            continue

        pre_eval = evaluate_einstein_ring_cutout(
            sci_fits["data"],
            pixscale_arcsec=0.262,
            resid_cube=res_fits["data"],
            nearby_sources=[],
        )
        if not pre_eval["pass"]:
            audit.records.append(
                VettingAuditRecord(
                    candidate_id=cid,
                    track=TRACK_NAME,
                    vetting_status=f"REJECTED_{pre_eval['rejection_reasons'][0]}",
                    novelty_status="NOT_EVALUATED",
                    simbad_status="NOT_CHECKED",
                    target_portal=TARGET_PORTAL,
                    checks=pre_eval["checks"],
                    rejection_reasons=pre_eval["rejection_reasons"],
                    measurements=pre_eval["metrics"],
                    coordinates={"ra_deg": ra_deg, "dec_deg": dec_deg, "coord_epoch": "J2000.0"},
                )
            )
            continue

        cutout_passed_count += 1
        color_rgb = None
        resid_rgb = None
        try:
            color_rgb = fetch_legacysurvey_jpeg(ra_deg, dec_deg, layer="ls-dr10", size=96, pixscale=0.262, session=sess)["image"]
            resid_rgb = fetch_legacysurvey_jpeg(ra_deg, dec_deg, layer="ls-dr10-resid", size=96, pixscale=0.262, session=sess)["image"]
        except Exception:
            pass

        morph_survivors.append((row_d, pre_eval, sci_fits["data"], color_rgb, resid_rgb))

    funnel.funnel_steps.append(
        FunnelStep(
            step="cutout_residual_morphology_and_color",
            criterion=(
                "ls-dr10-resid |core_z_snr|<5.0, arc_peak_snr>=5.0, az_cov>=0.25, "
                "clump_contrast>=0.30, delta_gr>=0.35, tan_align>=0.55"
            ),
            count_in=int(len(eval_df)),
            count_out=int(cutout_passed_count),
            rejected=max(0, int(len(eval_df)) - int(cutout_passed_count)),
        )
    )

    # Batch VizieR check on morphology survivors
    print(f"[einstein_rings] Morphology survivors={len(morph_survivors)}; running Gaia/SIMBAD/VizieR exclusion...", flush=True)
    surv_coords = [(make_candidate_id(float(r["ra"]), float(r["dec"])), float(r["ra"]), float(r["dec"])) for r, _, _, _, _ in morph_survivors]
    vizier_hits_map: dict[str, list[dict[str, Any]]] = {cid: [] for cid, _, _ in surv_coords}
    if surv_coords:
        if vizier_tables and not use_vizier_cfa_fallback:
            v_hits, v_queries, v_errs = query_vizier_known_lenses_batch(surv_coords, vizier_tables, radius_arcsec=10.0, session=sess)
            vizier_hits_map = v_hits
            funnel.queries.extend(v_queries)
            funnel.errors.extend(v_errs)
        else:
            v_hits, v_queries, v_errs = query_vizier_cfa_known_lenses(surv_coords, radius_arcsec=10.0, session=sess)
            vizier_hits_map = v_hits
            funnel.queries.extend(v_queries)
            funnel.errors.extend(v_errs)

    vetted_records: list[CandidateRecord] = []
    known_recovered_count = 0
    simbad_down_streak = 0

    for row_d, pre_eval, sci_cube, color_rgb, resid_rgb in morph_survivors:
        ra_deg = float(row_d["ra"])
        dec_deg = float(row_d["dec"])
        cid = make_candidate_id(ra_deg, dec_deg)

        gaia_rows: list[dict[str, Any]] = []
        simbad_rows: list[dict[str, Any]] = []
        simbad_available = False
        try:
            gaia_rows, g_meta = query_gaia_nearby(ra_deg, dec_deg, radius_arcsec=90.0, session=sess)
            funnel.queries.append(g_meta)
        except SandboxNetworkBlockedError as exc:
            funnel.errors.append(f"Gaia query blocked at {cid}: {exc}")
            break
        except Exception as exc:
            funnel.errors.append(f"Gaia cone query failed for {cid}: {exc}")

        try:
            simbad_rows, s_meta, simbad_available = query_simbad_cone(
                ra_deg, dec_deg, radius_arcsec=10.0, session=sess, skip_simbad_tap=(simbad_down_streak >= 2)
            )
            funnel.queries.append(s_meta)
            if not simbad_available:
                simbad_down_streak += 1
            else:
                simbad_down_streak = 0
        except SandboxNetworkBlockedError as exc:
            funnel.errors.append(f"SIMBAD query blocked at {cid}: {exc}")
            break
        except Exception as exc:
            simbad_down_streak += 1
            funnel.errors.append(f"SIMBAD/NED cone query failed for {cid}: {exc}")

        # Re-run extended_lens artifact rubric WITH Gaia nearby_sources (bright foreground star / halo check)
        full_rubric = evaluate_cutout_rubric(
            sci_cube,
            pixscale_arcsec=0.262,
            mode="extended_lens",
            nearby_sources=gaia_rows,
            psf_fwhm_arcsec=1.3,
        )
        excl = classify_known_lens_and_star(
            gaia_rows,
            simbad_rows,
            vizier_hits_map.get(cid, []),
            simbad_available=simbad_available,
        )

        # Render 4-panel PNG for every morphology survivor (novel & known recovered)
        png_path = cutouts_dir / f"{cid}.png"
        render_einstein_ring_4panel(
            png_path,
            candidate_id=cid,
            ra_deg=ra_deg,
            dec_deg=dec_deg,
            color_rgb=color_rgb,
            resid_rgb=resid_rgb,
            science_cube=sci_cube,
            eval_result=pre_eval,
            pixscale_arcsec=0.262,
        )

        checks = dict(pre_eval["checks"])
        checks["artifact_rubric_check"] = bool(full_rubric["pass"])
        checks["known_lens_excluded"] = bool(not excl["is_known_lens"])
        checks["foreground_star_excluded"] = bool(not excl["is_foreground_star"])

        rejection_reasons = list(pre_eval["rejection_reasons"])
        if not full_rubric["pass"] and "ARTIFACT_RUBRIC_FAIL" not in rejection_reasons:
            rejection_reasons.append("ARTIFACT_RUBRIC_FAIL")

        if excl["is_known_lens"]:
            vetting_status = "KNOWN_LENS_RECOVERED"
            known_recovered_count += 1
        elif excl["is_foreground_star"]:
            vetting_status = "REJECTED_FOREGROUND_STAR"
            rejection_reasons.append("FOREGROUND_STAR")
        elif not full_rubric["pass"]:
            vetting_status = "REJECTED_ARTIFACT_RUBRIC"
        else:
            vetting_status = "VETTED_SUBMISSION_READY"

        audit.records.append(
            VettingAuditRecord(
                candidate_id=cid,
                track=TRACK_NAME,
                vetting_status=vetting_status,
                novelty_status=excl["novelty_status"],
                simbad_status=excl["simbad_status"],
                target_portal=TARGET_PORTAL,
                checks=checks,
                rejection_reasons=rejection_reasons,
                measurements=pre_eval["metrics"],
                coordinates={
                    "ra_deg": ra_deg,
                    "dec_deg": dec_deg,
                    "coord_epoch": "J2000.0",
                    "cutout_png_path": str(png_path),
                    "known_lens_catalog": excl["known_lens_catalog"],
                    "known_lens_id": excl["known_lens_id"],
                },
            )
        )

        if vetting_status == "VETTED_SUBMISSION_READY":
            print(
                f"[einstein_rings]   SURVIVOR {cid}: snr={pre_eval['metrics']['arc_peak_snr']}, "
                f"az={pre_eval['metrics']['ring_az_coverage']}, d(g-r)={pre_eval['metrics']['delta_gr_color']}, "
                f"tan={pre_eval['metrics']['tangential_alignment']}, simbad={excl['simbad_status']}",
                flush=True,
            )
            cand = _build_candidate_record(
                row_d,
                simbad_status=excl["simbad_status"],
                simbad_main_id=excl["simbad_main_id"],
                simbad_otype=excl["simbad_otype"],
                simbad_sep_arcsec=excl["simbad_sep_arcsec"],
                novelty_status=excl["novelty_status"],
                cutout_png_path=str(png_path),
                artifact_rubric_pass=bool(full_rubric["pass"]),
                artifact_rubric_notes=str(full_rubric["notes"]),
                vetting_status=vetting_status,
                eval_metrics=pre_eval["metrics"],
                residual_mode=pre_eval["residual_mode"],
                known_info=excl,
            )
            vetted_records.append(cand)
            if max_candidates is not None and len(vetted_records) >= int(max_candidates):
                break

    funnel.funnel_steps.append(
        FunnelStep(
            step="gaia_simbad_vizier_and_rubric_exclusion",
            criterion="Not in SLACS/BELLS/SuGOHI/DESI/SIMBAD lenses, no Gaia foreground star/halo, extended_lens rubric PASS",
            count_in=len(morph_survivors),
            count_out=len(vetted_records),
            rejected=max(0, len(morph_survivors) - len(vetted_records)),
        )
    )
    funnel.final_vetted_count = len(vetted_records)
    funnel.known_recovered_count = known_recovered_count

    write_candidates_csv(vetted_records, vetted_csv_path, extra_columns=EINSTEIN_RING_EXTRA_COLUMNS, require_vetted=True)
    write_vetting_audit(audit, audit_json_path)
    write_query_funnel(funnel, funnel_path)

    return TrackResult(
        track=TRACK_NAME,
        output_dir=str(out_dir),
        funnel_path=str(funnel_path),
        raw_csv_path=str(raw_csv_path),
        vetted_csv_path=str(vetted_csv_path),
        audit_json_path=str(audit_json_path),
        vetted_count=len(vetted_records),
        known_recovered_count=known_recovered_count,
        errors=list(funnel.errors),
    ).to_dict()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Track 2: Einstein Rings / Strong Gravitational Lenses")
    parser.add_argument("--output-dir", type=Path, default=None, help="Output directory (default: track_einstein_rings)")
    parser.add_argument("--max-candidates", type=int, default=None, help="Optional cap on vetted candidates")
    parser.add_argument("--max-tiles", type=int, default=16, help="Maximum high-|b| spatial tiles to query")
    parser.add_argument("--tile-size-deg", type=float, default=2.0, help="Spatial tile width in degrees")
    parser.add_argument("--max-cutouts", type=int, default=85, help="Maximum candidate cutouts to inspect")
    parser.add_argument("--dry-run", action="store_true", help="Plan tiles and write valid empty outputs without network calls")
    args = parser.parse_args(argv)

    result = run_track(
        output_dir=args.output_dir,
        max_candidates=args.max_candidates,
        dry_run=args.dry_run,
        max_tiles=args.max_tiles,
        tile_size_deg=args.tile_size_deg,
        max_cutouts_to_vet=args.max_cutouts,
    )
    print(
        f"[{result['track']}] vetted={result['vetted_count']}, "
        f"known_recovered={result['known_recovered_count']}, errors={len(result['errors'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
