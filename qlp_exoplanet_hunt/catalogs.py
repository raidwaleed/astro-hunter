"""External catalog, TAP, and ExoFOP-TESS query utilities for qlp_exoplanet_hunt."""

from __future__ import annotations

import logging
import os
import random
import re
import time
import warnings
from io import StringIO
from pathlib import Path
from typing import Any, Iterable

import astropy.units as u
import numpy as np
import pandas as pd
import requests
from astropy.coordinates import SkyCoord
from astropy.time import Time
from astroquery.mast import Catalogs
from requests.adapters import HTTPAdapter

from .config import (
    CACHE_DIR,
    EXOFOP_CTOI_URL,
    EXOFOP_TARGET_URL,
    EXOFOP_TOI_URL,
    EXTRA_EXCLUDE_TICS,
    GAIA_ENDPOINTS,
    LMC_CORE_BOUNDS,
    SCVZ_TILES,
    SIMBAD_TAP_URL,
)

LOGGER = logging.getLogger(__name__)

TRANSIENT_HTTP_CODES = frozenset({429, 502, 503, 504})
EXOFOP_CACHE_TTL_SECONDS = 24.0 * 3600.0
MIN_EXOFOP_ROWS = 1000

TIC_OUTPUT_COLUMNS = [
    "tic",
    "ra_deg",
    "dec_deg",
    "tmag",
    "teff",
    "radius_rsun",
    "gaia_id",
    "pmra",
    "pmdec",
    "dist_pc",
]


class SandboxNetworkBlockedError(RuntimeError):
    """Raised immediately when an outbound request is blocked by sandbox proxy policy."""


def _is_sandbox_policy_text(text: str | None) -> bool:
    return bool(text) and ("not allowed by policy" in text.lower())


def _check_sandbox_blocked_response(resp: requests.Response) -> None:
    if getattr(resp, "status_code", None) == 403 and _is_sandbox_policy_text(getattr(resp, "text", "")):
        raise SandboxNetworkBlockedError(
            f"Outbound network blocked by sandbox policy (HTTP 403): {getattr(resp, 'url', '')}"
        )


def _check_sandbox_blocked_exception(exc: BaseException) -> None:
    msg = str(exc)
    if _is_sandbox_policy_text(msg) or (
        "403" in msg and "policy" in msg.lower()
    ):
        raise SandboxNetworkBlockedError(f"Outbound network blocked by sandbox policy: {msg}") from exc


def create_session(
    pool_connections: int = 12,
    pool_maxsize: int = 12,
    max_retries: int = 2,
) -> requests.Session:
    """Create a configured requests.Session with connection pooling and explicit User-Agent."""
    sess = requests.Session()
    adapter = HTTPAdapter(
        pool_connections=pool_connections,
        pool_maxsize=pool_maxsize,
        max_retries=max_retries,
    )
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    sess.headers.update({"User-Agent": "astro-hunter-qlp/1.0"})
    return sess


def _parse_retry_after(header_val: str | None) -> float | None:
    if not header_val:
        return None
    try:
        val = float(header_val.strip())
        return max(0.0, min(val, 60.0))
    except (TypeError, ValueError):
        return None


def request_with_retry(
    sess: requests.Session,
    method: str,
    url: str,
    *,
    max_attempts: int = 4,
    backoff_base: float = 1.0,
    timeout: float = 30.0,
    raise_for_status: bool = True,
    **kwargs: Any,
) -> requests.Response:
    """Execute an HTTP request with sandbox-403 detection and transient retry/backoff."""
    m = method.upper()
    last_exc: BaseException | None = None

    for attempt in range(max_attempts):
        try:
            if m == "GET" and callable(getattr(sess, "get", None)):
                resp = sess.get(url, timeout=timeout, **kwargs)
            elif m == "POST" and callable(getattr(sess, "post", None)):
                resp = sess.post(url, timeout=timeout, **kwargs)
            else:
                resp = sess.request(m, url, timeout=timeout, **kwargs)

            _check_sandbox_blocked_response(resp)

            if resp.status_code in TRANSIENT_HTTP_CODES:
                if attempt + 1 < max_attempts:
                    retry_after = _parse_retry_after(resp.headers.get("Retry-After"))
                    wait_s = (
                        retry_after
                        if retry_after is not None
                        else backoff_base * (2**attempt) + random.uniform(0.0, 0.25)
                    )
                    time.sleep(wait_s)
                    continue
                if raise_for_status:
                    resp.raise_for_status()
                return resp

            if raise_for_status and resp.status_code >= 400:
                resp.raise_for_status()
            return resp

        except SandboxNetworkBlockedError:
            raise
        except requests.HTTPError as exc:
            _check_sandbox_blocked_exception(exc)
            resp_obj = getattr(exc, "response", None)
            if resp_obj is not None:
                _check_sandbox_blocked_response(resp_obj)
                if resp_obj.status_code in TRANSIENT_HTTP_CODES and attempt + 1 < max_attempts:
                    last_exc = exc
                    wait_s = backoff_base * (2**attempt) + random.uniform(0.0, 0.25)
                    time.sleep(wait_s)
                    continue
            raise
        except requests.RequestException as exc:
            _check_sandbox_blocked_exception(exc)
            last_exc = exc
            if attempt + 1 < max_attempts:
                wait_s = backoff_base * (2**attempt) + random.uniform(0.0, 0.25)
                time.sleep(wait_s)
                continue
            raise

    assert last_exc is not None
    raise last_exc


def _parse_and_validate_exofop_csv(csv_text: str, label: str) -> set[int]:
    if not csv_text or not csv_text.strip():
        raise ValueError(f"ExoFOP {label} CSV is empty")
    df = pd.read_csv(StringIO(csv_text))
    if "TIC ID" not in df.columns:
        raise ValueError(f"ExoFOP {label} CSV missing required 'TIC ID' column (cols={list(df.columns)})")
    tics_series = pd.to_numeric(df["TIC ID"], errors="coerce").dropna()
    tics = {int(v) for v in tics_series if v > 0}
    if len(tics) < MIN_EXOFOP_ROWS:
        raise ValueError(
            f"ExoFOP {label} CSV contains only {len(tics)} valid TIC IDs (< {MIN_EXOFOP_ROWS})"
        )
    return tics


def fetch_known_exofop_tics(
    sess: requests.Session,
    cache_dir: str | Path = CACHE_DIR,
    refresh: bool = False,
) -> set[int]:
    """Fetch ExoFOP-TESS TOI and cTOI TIC exclusion lists with atomic cache and fail-closed checks."""
    cache_root = Path(cache_dir)
    cache_root.mkdir(parents=True, exist_ok=True)

    sources = [
        ("TOI", EXOFOP_TOI_URL, cache_root / "exofop_toi.csv", 120.0),
        ("cTOI", EXOFOP_CTOI_URL, cache_root / "exofop_ctoi.csv", 45.0),
    ]

    known_tics: set[int] = set()
    now = time.time()

    for label, url, cache_path, timeout_s in sources:
        loaded_tics: set[int] | None = None

        if not refresh and cache_path.exists():
            try:
                age_s = now - cache_path.stat().st_mtime
                if age_s < EXOFOP_CACHE_TTL_SECONDS:
                    loaded_tics = _parse_and_validate_exofop_csv(
                        cache_path.read_text(encoding="utf-8"),
                        label,
                    )
            except Exception as exc:
                LOGGER.warning("Cached ExoFOP %s file invalid (%s); attempting live download.", label, exc)
                loaded_tics = None

        if loaded_tics is None:
            tmp_path = Path(f"{cache_path}.tmp")
            try:
                resp = request_with_retry(sess, "GET", url, timeout=timeout_s)
                loaded_tics = _parse_and_validate_exofop_csv(resp.text, label)
                tmp_path.write_text(resp.text, encoding="utf-8")
                os.replace(tmp_path, cache_path)
            except SandboxNetworkBlockedError:
                if tmp_path.exists():
                    tmp_path.unlink(missing_ok=True)
                raise
            except Exception as exc:
                if tmp_path.exists():
                    tmp_path.unlink(missing_ok=True)
                if cache_path.exists():
                    try:
                        loaded_tics = _parse_and_validate_exofop_csv(
                            cache_path.read_text(encoding="utf-8"),
                            label,
                        )
                        LOGGER.warning(
                            "Live ExoFOP %s download failed (%s); using validated fallback cache %s.",
                            label,
                            exc,
                            cache_path,
                        )
                    except Exception as cache_exc:
                        raise RuntimeError(
                            f"Failed to fetch ExoFOP {label} ({exc}) and fallback cache invalid ({cache_exc})"
                        ) from exc
                else:
                    raise RuntimeError(
                        f"Failed to fetch ExoFOP {label} ({exc}) and no cache exists at {cache_path}"
                    ) from exc

        known_tics.update(loaded_tics)

    known_tics.update(EXTRA_EXCLUDE_TICS)
    return known_tics


def _clean_gaia_id(val: Any) -> str:
    if val is None or pd.isna(val):
        return ""
    if isinstance(val, bytes):
        s = val.decode("utf-8", errors="ignore").strip()
    else:
        s = str(val).strip()
    if not s or s.lower() in {"nan", "none", "<na>", "--"}:
        return ""
    if s.endswith(".0") and s[:-2].isdigit():
        s = s[:-2]
    return s


def _normalize_tile_bounds(tile: dict[str, Any]) -> tuple[list[float], list[float]]:
    if "ra" in tile and "dec" in tile:
        return [float(tile["ra"][0]), float(tile["ra"][1])], [float(tile["dec"][0]), float(tile["dec"][1])]
    if all(k in tile for k in ("ra_min", "ra_max", "dec_min", "dec_max")):
        return [float(tile["ra_min"]), float(tile["ra_max"])], [float(tile["dec_min"]), float(tile["dec_max"])]
    raise ValueError(f"Invalid tile specification: {tile!r}")


def _extract_tic_series(df: pd.DataFrame, candidates: Iterable[str], *, as_str: bool = False) -> pd.Series:
    col_map = {c.lower(): c for c in df.columns}
    for name in candidates:
        actual = col_map.get(name.lower())
        if actual is not None:
            if as_str:
                return df[actual].map(_clean_gaia_id)
            return pd.to_numeric(df[actual], errors="coerce")
    if as_str:
        return pd.Series([""] * len(df), index=df.index, dtype=object)
    return pd.Series(np.nan, index=df.index, dtype=float)


def _query_tic_criteria_with_retry(
    *,
    max_attempts: int = 3,
    **criteria: Any,
) -> pd.DataFrame:
    last_exc: BaseException | None = None
    for attempt in range(max_attempts):
        try:
            tbl = Catalogs.query_criteria(catalog="Tic", **criteria)
            if tbl is None:
                return pd.DataFrame()
            if isinstance(tbl, pd.DataFrame):
                return tbl
            return tbl.to_pandas()
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            _check_sandbox_blocked_exception(exc)
            last_exc = exc
            if attempt + 1 < max_attempts:
                time.sleep(1.5 * (2**attempt) + random.uniform(0.0, 0.3))
                continue
            raise
    assert last_exc is not None
    raise last_exc


def _normalize_tic_raw_frame(raw_df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "tic": _extract_tic_series(raw_df, ("ID", "tic", "TIC", "TICID")),
            "ra_deg": _extract_tic_series(raw_df, ("ra", "ra_deg", "RA")),
            "dec_deg": _extract_tic_series(raw_df, ("dec", "dec_deg", "DEC")),
            "tmag": _extract_tic_series(raw_df, ("Tmag", "tmag", "TESSMAG")),
            "teff": _extract_tic_series(raw_df, ("Teff", "teff")),
            "radius_rsun": _extract_tic_series(raw_df, ("rad", "radius_rsun", "RADIUS")),
            "gaia_id": _extract_tic_series(raw_df, ("GAIA", "gaia_id", "gaia"), as_str=True),
            "pmra": _extract_tic_series(raw_df, ("pmRA", "pmra")),
            "pmdec": _extract_tic_series(raw_df, ("pmDEC", "pmdec")),
            "dist_pc": _extract_tic_series(raw_df, ("d", "dist_pc")),
        }
    )


def _filter_tic_frames(
    frames: list[pd.DataFrame],
    *,
    tmag_range: tuple[float, float],
    teff_max: float,
    rad_max: float,
    exclude_lmc: bool = True,
    exclude_tics: set[int] | None = None,
) -> pd.DataFrame:
    if not frames:
        return pd.DataFrame(columns=TIC_OUTPUT_COLUMNS)

    df = pd.concat(frames, ignore_index=True)

    finite_mask = (
        np.isfinite(df["tic"])
        & (df["tic"] > 0)
        & np.isfinite(df["ra_deg"])
        & np.isfinite(df["dec_deg"])
        & np.isfinite(df["tmag"])
        & np.isfinite(df["teff"])
        & np.isfinite(df["radius_rsun"])
    )
    df = df.loc[finite_mask].copy()
    if df.empty:
        return pd.DataFrame(columns=TIC_OUTPUT_COLUMNS)

    df["tic"] = df["tic"].astype(int)

    keep_mask = (
        (df["tmag"] >= float(tmag_range[0]))
        & (df["tmag"] <= float(tmag_range[1]))
        & (df["teff"] < float(teff_max))
        & (df["radius_rsun"] >= 0.08)
        & (df["radius_rsun"] < float(rad_max))
    )
    if exclude_lmc:
        lmc_mask = (
            (df["ra_deg"] >= LMC_CORE_BOUNDS["ra_min"])
            & (df["ra_deg"] <= LMC_CORE_BOUNDS["ra_max"])
            & (df["dec_deg"] >= LMC_CORE_BOUNDS["dec_min"])
            & (df["dec_deg"] <= LMC_CORE_BOUNDS["dec_max"])
        )
        keep_mask &= ~lmc_mask
    if exclude_tics:
        keep_mask &= ~df["tic"].isin(exclude_tics)

    df = df.loc[keep_mask].drop_duplicates(subset=["tic"], keep="first")
    df = df.sort_values("tic", ascending=True).reset_index(drop=True)
    return df[TIC_OUTPUT_COLUMNS]


def query_tic_mk_dwarfs(
    tiles: list[dict[str, Any]] | None = None,
    *,
    tmag_range: tuple[float, float] = (9.0, 13.5),
    teff_max: float = 4800.0,
    rad_max: float = 0.80,
    exclude_tics: set[int] | Iterable[int] | None = None,
    max_targets: int | None = None,
) -> pd.DataFrame:
    """Query MAST TIC v8.2 for cool M/K dwarfs, excluding ExoFOP targets and the LMC core."""
    if tiles is None:
        tiles = SCVZ_TILES
    if max_targets is not None and max_targets <= 0:
        return pd.DataFrame(columns=TIC_OUTPUT_COLUMNS)

    excl_set = {int(x) for x in exclude_tics} if exclude_tics is not None else set()
    frames: list[pd.DataFrame] = []

    for tile in tiles:
        ra_bounds, dec_bounds = _normalize_tile_bounds(tile)
        raw_df = _query_tic_criteria_with_retry(
            Tmag=[float(tmag_range[0]), float(tmag_range[1])],
            Teff=[2400.0, float(teff_max)],
            rad=[0.08, float(rad_max)],
            lumclass="DWARF",
            objType="STAR",
            ra=ra_bounds,
            dec=dec_bounds,
        )
        if raw_df is None or raw_df.empty:
            continue
        frames.append(_normalize_tic_raw_frame(raw_df))

    df = _filter_tic_frames(
        frames,
        tmag_range=tmag_range,
        teff_max=teff_max,
        rad_max=rad_max,
        exclude_lmc=True,
        exclude_tics=excl_set or None,
    )
    if max_targets is not None and not df.empty:
        df = df.iloc[: int(max_targets)].reset_index(drop=True)
    return df


def query_tic_by_ids(
    tic_ids: Iterable[int],
    *,
    tmag_range: tuple[float, float] = (9.0, 13.5),
    teff_max: float = 4800.0,
    rad_max: float = 0.80,
    batch_size: int = 200,
) -> pd.DataFrame:
    """Query MAST TIC v8.2 by explicit TIC IDs in batches with strict host cuts."""
    unique_ids = sorted({int(t) for t in tic_ids if int(t) > 0})
    if not unique_ids:
        return pd.DataFrame(columns=TIC_OUTPUT_COLUMNS)

    step = max(1, int(batch_size))
    frames: list[pd.DataFrame] = []

    for start in range(0, len(unique_ids), step):
        chunk = unique_ids[start : start + step]
        raw_df = _query_tic_criteria_with_retry(ID=[str(t) for t in chunk])
        if raw_df is None or raw_df.empty:
            continue
        frames.append(_normalize_tic_raw_frame(raw_df))

    return _filter_tic_frames(
        frames,
        tmag_range=tmag_range,
        teff_max=teff_max,
        rad_max=rad_max,
        exclude_lmc=False,
    )


def query_simbad_harvard(
    sess: requests.Session,
    ra_deg: float,
    dec_deg: float,
    radius_arcsec: float = 15.0,
) -> dict[str, Any]:
    """Query the Harvard SIMBAD TAP mirror within radius_arcsec."""
    if not (np.isfinite(ra_deg) and np.isfinite(dec_deg)):
        return {
            "status": "ERROR",
            "simbad_status": "ERROR",
            "main_id": "",
            "otype": "",
            "otype_txt": "",
            "sep_arcsec": np.nan,
        }

    rad_deg = float(radius_arcsec) / 3600.0
    adql = (
        f"SELECT main_id, otype, otype_txt, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_deg:.6f}, {dec_deg:.6f}))*3600.0 AS sep_arcsec "
        f"FROM basic "
        f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.6f}, {dec_deg:.6f}, {rad_deg:.8f})) = 1 "
        f"ORDER BY sep_arcsec ASC"
    )

    try:
        resp = request_with_retry(
            sess,
            "POST",
            SIMBAD_TAP_URL,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            timeout=20.0,
        )
        text = (resp.text or "").lstrip()
        if not text or text.startswith("<"):
            raise ValueError("SIMBAD TAP returned HTML/XML or empty response instead of CSV")
        df = pd.read_csv(StringIO(resp.text))
        if "main_id" not in df.columns:
            raise ValueError(f"SIMBAD TAP CSV missing required 'main_id' column (cols={list(df.columns)})")
        if df.empty:
            return {
                "status": "OK",
                "simbad_status": "OK",
                "main_id": "NOT_IN_SIMBAD",
                "otype": "",
                "otype_txt": "",
                "sep_arcsec": np.nan,
            }
        row = df.iloc[0]
        main_id = str(row.get("main_id", "")).strip()
        otype_raw = row.get("otype", "")
        otype = "" if pd.isna(otype_raw) else str(otype_raw).strip()
        otype_txt_raw = row.get("otype_txt", "")
        otype_txt = "" if pd.isna(otype_txt_raw) else str(otype_txt_raw).strip()
        sep_val = pd.to_numeric(row.get("sep_arcsec", np.nan), errors="coerce")
        return {
            "status": "OK",
            "simbad_status": "OK",
            "main_id": main_id,
            "otype": otype,
            "otype_txt": otype_txt,
            "sep_arcsec": float(sep_val) if np.isfinite(sep_val) else np.nan,
        }
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        LOGGER.warning("SIMBAD query failed at (%.5f, %.5f): %s", ra_deg, dec_deg, exc)
        return {
            "status": "ERROR",
            "simbad_status": "ERROR",
            "main_id": "",
            "otype": "",
            "otype_txt": "",
            "sep_arcsec": np.nan,
        }


def propagate_j2000_to_epoch(
    ra_deg: float,
    dec_deg: float,
    pmra_mas_yr: float | None = None,
    pmdec_mas_yr: float | None = None,
    epoch_jyear: float = 2016.0,
) -> tuple[float, float]:
    """Propagate ICRS coordinates from J2000.0 to epoch_jyear using proper motion."""
    if not (np.isfinite(ra_deg) and np.isfinite(dec_deg)):
        return float(ra_deg), float(dec_deg)
    if (
        pmra_mas_yr is None
        or pmdec_mas_yr is None
        or not (np.isfinite(pmra_mas_yr) and np.isfinite(pmdec_mas_yr))
    ):
        return float(ra_deg), float(dec_deg)

    coord = SkyCoord(
        ra=float(ra_deg) * u.deg,
        dec=float(dec_deg) * u.deg,
        pm_ra_cosdec=float(pmra_mas_yr) * u.mas / u.yr,
        pm_dec=float(pmdec_mas_yr) * u.mas / u.yr,
        obstime=Time(2000.0, format="jyear"),
        frame="icrs",
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        prop = coord.apply_space_motion(new_obstime=Time(float(epoch_jyear), format="jyear"))
    return float(prop.ra.deg), float(prop.dec.deg)


def _build_gaia_adql(endpoint_url: str, ra_j2016: float, dec_j2016: float, radius_arcsec: float) -> str:
    rad_deg = float(radius_arcsec) / 3600.0
    low = endpoint_url.lower()
    if "datalab.noirlab.edu" in low:
        return (
            f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, "
            f"q3c_dist(ra, dec, {ra_j2016:.6f}, {dec_j2016:.6f})*3600.0 AS sep_arcsec "
            f"FROM gaia_dr3.gaia_source "
            f"WHERE q3c_radial_query(ra, dec, {ra_j2016:.6f}, {dec_j2016:.6f}, {rad_deg:.8f}) "
            f"ORDER BY sep_arcsec ASC"
        )
    if "tapvizier" in low:
        return (
            f'SELECT Source AS source_id, RA_ICRS AS ra, DE_ICRS AS dec, '
            f'Gmag AS phot_g_mean_mag, "BP-RP" AS bp_rp, Plx AS parallax, RUWE AS ruwe, '
            f"DISTANCE(POINT('ICRS', RA_ICRS, DE_ICRS), POINT('ICRS', {ra_j2016:.6f}, {dec_j2016:.6f}))*3600.0 AS sep_arcsec "
            f'FROM "I/355/gaiadr3" '
            f"WHERE 1=CONTAINS(POINT('ICRS', RA_ICRS, DE_ICRS), CIRCLE('ICRS', {ra_j2016:.6f}, {dec_j2016:.6f}, {rad_deg:.8f})) "
            f"ORDER BY sep_arcsec ASC"
        )
    # Default: ESA Gaia TAP
    return (
        f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_j2016:.6f}, {dec_j2016:.6f}))*3600.0 AS sep_arcsec "
        f"FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_j2016:.6f}, {dec_j2016:.6f}, {rad_deg:.8f})) "
        f"ORDER BY sep_arcsec ASC"
    )


def _parse_gaia_csv(csv_text: str) -> pd.DataFrame:
    text = (csv_text or "").lstrip()
    if not text or text.startswith("<"):
        raise ValueError("Gaia TAP returned HTML/XML or empty response instead of CSV")
    df = pd.read_csv(StringIO(csv_text), dtype={"source_id": str})
    if "source_id" not in df.columns:
        raise ValueError(f"Gaia TAP CSV missing required 'source_id' column (cols={list(df.columns)})")
    df["source_id"] = df["source_id"].map(_clean_gaia_id)
    for col in ("ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "ruwe", "sep_arcsec"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        else:
            df[col] = np.nan
    if not df.empty and "sep_arcsec" in df.columns:
        df = df.sort_values("sep_arcsec", ascending=True, na_position="last").reset_index(drop=True)
    return df


def query_gaia_dr3(
    sess: requests.Session,
    ra_deg: float,
    dec_deg: float,
    radius_arcsec: float = 42.0,
    *,
    pmra_mas_yr: float | None = None,
    pmdec_mas_yr: float | None = None,
    tic_gaia_id: str | int | None = None,
) -> tuple[dict[str, Any], pd.DataFrame]:
    """Query Gaia DR3 across ESA/NOIRLab/VizieR mirrors with J2000->J2016.0 PM propagation."""
    unavailable_summary: dict[str, Any] = {
        "gaia_status": "UNAVAILABLE",
        "gaia_source_id": "",
        "gaia_ruwe": np.nan,
        "gaia_gmag": np.nan,
        "gaia_mg": np.nan,
        "gaia_bprp": np.nan,
        "gaia_bright_nb_21arcsec": -1,
        "gaia_bright_nb_42arcsec": -1,
        "gaia_worst_nb": "UNAVAILABLE",
    }

    if not (np.isfinite(ra_deg) and np.isfinite(dec_deg)):
        return unavailable_summary, pd.DataFrame()

    ra_j2016, dec_j2016 = propagate_j2000_to_epoch(
        ra_deg, dec_deg, pmra_mas_yr=pmra_mas_yr, pmdec_mas_yr=pmdec_mas_yr, epoch_jyear=2016.0
    )

    df: pd.DataFrame | None = None
    for endpoint in GAIA_ENDPOINTS:
        adql = _build_gaia_adql(endpoint, ra_j2016, dec_j2016, radius_arcsec)
        try:
            resp = request_with_retry(
                sess,
                "POST",
                endpoint,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
                max_attempts=2,
                timeout=25.0,
            )
            df = _parse_gaia_csv(resp.text)
            break
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            LOGGER.warning("Gaia mirror %s failed: %s", endpoint, exc)
            df = None

    if df is None:
        return unavailable_summary, pd.DataFrame()

    if df.empty:
        return {
            "gaia_status": "OK",
            "gaia_source_id": "",
            "gaia_ruwe": np.nan,
            "gaia_gmag": np.nan,
            "gaia_mg": np.nan,
            "gaia_bprp": np.nan,
            "gaia_bright_nb_21arcsec": 0,
            "gaia_bright_nb_42arcsec": 0,
            "gaia_worst_nb": "NONE",
        }, df

    # Primary match: prefer exact source_id == tic_gaia_id; else closest within 3.0", else closest row.
    target_gid = _clean_gaia_id(tic_gaia_id)
    prim_idx = None
    if target_gid:
        matches = df.index[df["source_id"] == target_gid].tolist()
        if matches:
            prim_idx = matches[0]

    if prim_idx is None:
        within_3 = df.index[df["sep_arcsec"] <= 3.0].tolist()
        prim_idx = within_3[0] if within_3 else df.index[0]

    prim = df.loc[prim_idx]
    g_prim = float(prim["phot_g_mean_mag"]) if np.isfinite(prim["phot_g_mean_mag"]) else np.nan
    ruwe = float(prim["ruwe"]) if np.isfinite(prim["ruwe"]) else np.nan
    plx = float(prim["parallax"]) if np.isfinite(prim["parallax"]) else np.nan
    bprp = float(prim["bp_rp"]) if np.isfinite(prim["bp_rp"]) else np.nan
    mg = (
        float(g_prim + 5.0 * np.log10(plx / 1000.0) + 5.0)
        if (np.isfinite(g_prim) and np.isfinite(plx) and plx > 0)
        else np.nan
    )
    prim_sid = str(prim["source_id"])

    df = df.copy()
    df["dG"] = df["phot_g_mean_mag"] - g_prim if np.isfinite(g_prim) else np.nan
    df["is_primary"] = df.index == prim_idx

    neighbors = df.loc[df.index != prim_idx].copy()
    if neighbors.empty:
        return {
            "gaia_status": "OK",
            "gaia_source_id": prim_sid,
            "gaia_ruwe": ruwe,
            "gaia_gmag": g_prim,
            "gaia_mg": mg,
            "gaia_bprp": bprp,
            "gaia_bright_nb_21arcsec": 0,
            "gaia_bright_nb_42arcsec": 0,
            "gaia_worst_nb": "NONE",
        }, df

    bright_21 = neighbors[(neighbors["sep_arcsec"] <= 21.0) & (neighbors["dG"] < 2.5)]
    bright_42 = neighbors[(neighbors["sep_arcsec"] <= 42.0) & (neighbors["dG"] < 4.0)]

    finite_dg = neighbors[np.isfinite(neighbors["dG"])]
    if not bright_42.empty:
        worst = bright_42.sort_values("dG", ascending=True).iloc[0]
        worst_nb = f'sep={worst["sep_arcsec"]:.1f}", dG={worst["dG"]:+.2f}'
    elif not finite_dg.empty:
        closest = finite_dg.sort_values("sep_arcsec", ascending=True).iloc[0]
        worst_nb = f'faintest/closest sep={closest["sep_arcsec"]:.1f}", dG={closest["dG"]:+.2f}'
    else:
        closest = neighbors.iloc[0]
        worst_nb = f'sep={closest["sep_arcsec"]:.1f}", dG=N/A'

    summary = {
        "gaia_status": "OK",
        "gaia_source_id": prim_sid,
        "gaia_ruwe": ruwe,
        "gaia_gmag": g_prim,
        "gaia_mg": mg,
        "gaia_bprp": bprp,
        "gaia_bright_nb_21arcsec": int(len(bright_21)),
        "gaia_bright_nb_42arcsec": int(len(bright_42)),
        "gaia_worst_nb": worst_nb,
    }
    return summary, df


def query_exofop_target_page(sess: requests.Session, tic_id: int) -> str:
    """Query the live ExoFOP-TESS target page for TOI/cTOI presence."""
    url = EXOFOP_TARGET_URL.format(tic_id=int(tic_id))
    try:
        resp = request_with_retry(sess, "GET", url, timeout=20.0, raise_for_status=False)
        if resp.status_code != 200:
            return "ERROR"
        txt = resp.text or ""
        has_toi = bool(re.search(r"\bTOI-\d+|\bTOI\s*\(\s*[1-9]", txt))
        has_ctoi = bool(re.search(r"\bCTOI\s*\(\s*[1-9]|\bcTOI-\d+", txt, re.IGNORECASE))
        return f"TOI={int(has_toi)},cTOI={int(has_ctoi)}"
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        LOGGER.warning("ExoFOP target page check failed for TIC %s: %s", tic_id, exc)
        return "ERROR"
