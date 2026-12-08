"""TESS QLP FFI light-curve fetching, FITS parsing, and per-sector preprocessing."""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
from typing import Any, Iterable, Mapping

import numpy as np
import pandas as pd
import requests
from astropy.io import fits

from .catalogs import SandboxNetworkBlockedError, request_with_retry
from .config import QUALITY_BITMASK, ensure_max_workers

LOGGER = logging.getLogger(__name__)

MIN_SEGMENT_CADENCES = 500
MIN_SEGMENT_SPAN_DAYS = 12.0
GAP_THRESHOLD_DAYS = 0.04
GAP_MASK_HALF_DAYS = 0.35
EDGE_MASK_DAYS = 0.50


def build_qlp_fits_url(tic_id: int, sector: int) -> str:
    """Build the direct MAST HLSP QLP FFI light-curve download URL for a TIC and sector."""
    tic_16 = f"{int(tic_id):016d}"
    sec_4 = f"{int(sector):04d}"
    p1, p2, p3, p4 = tic_16[0:4], tic_16[4:8], tic_16[8:12], tic_16[12:16]
    return (
        f"https://mast.stsci.edu/api/v0/Download/file/"
        f"?uri=mast:HLSP/qlp/s{sec_4}/{p1}/{p2}/{p3}/{p4}/"
        f"hlsp_qlp_tess_ffi_s{sec_4}-{tic_16}_tess_v01_llc.fits"
    )


def _safe_float(val: Any) -> float:
    try:
        if val is None or (isinstance(val, float) and np.isnan(val)):
            return np.nan
        f = float(val)
        return f if np.isfinite(f) else np.nan
    except (TypeError, ValueError):
        return np.nan


def _safe_int(val: Any, default: int = 0) -> int:
    try:
        if val is None or pd.isna(val):
            return default
        return int(val)
    except (TypeError, ValueError):
        return default


def parse_qlp_fits(fits_bytes: bytes, sector_hint: int | None = None) -> dict[str, Any] | None:
    """Parse and clean a single-sector QLP FITS light curve before multi-sector stitching."""
    if not fits_bytes:
        return None

    try:
        with fits.open(BytesIO(fits_bytes), memmap=False) as hdul:
            if len(hdul) < 2 or hdul[1].data is None:
                return None

            hdr0 = hdul[0].header
            data = hdul[1].data
            cols = {c.upper(): c for c in data.columns.names}

            if "TIME" not in cols:
                return None
            t = np.asarray(data[cols["TIME"]], dtype=float)

            # Handle S>=56 (DET_FLUX/DET_FLUX_ERR) and S1-55 (KSPSAP_FLUX/KSPSAP_FLUX_ERR)
            if "DET_FLUX" in cols:
                det_flux = np.asarray(data[cols["DET_FLUX"]], dtype=float)
                det_err = (
                    np.asarray(data[cols["DET_FLUX_ERR"]], dtype=float)
                    if "DET_FLUX_ERR" in cols
                    else np.full_like(t, np.nan)
                )
            elif "KSPSAP_FLUX" in cols:
                det_flux = np.asarray(data[cols["KSPSAP_FLUX"]], dtype=float)
                det_err = (
                    np.asarray(data[cols["KSPSAP_FLUX_ERR"]], dtype=float)
                    if "KSPSAP_FLUX_ERR" in cols
                    else np.full_like(t, np.nan)
                )
            else:
                return None

            if "SAP_FLUX" in cols:
                sap_flux = np.asarray(data[cols["SAP_FLUX"]], dtype=float)
            else:
                return None

            quality = (
                np.asarray(data[cols["QUALITY"]], dtype=np.int64)
                if "QUALITY" in cols
                else np.zeros(len(t), dtype=np.int64)
            )
            bkg = (
                np.asarray(data[cols["SAP_BKG"]], dtype=float)
                if "SAP_BKG" in cols
                else np.full_like(t, np.nan)
            )
            sap_x = (
                np.asarray(data[cols["SAP_X"]], dtype=float)
                if "SAP_X" in cols
                else np.full_like(t, np.nan)
            )
            sap_y = (
                np.asarray(data[cols["SAP_Y"]], dtype=float)
                if "SAP_Y" in cols
                else np.full_like(t, np.nan)
            )

            sector_val = _safe_int(hdr0.get("SECTOR"), default=0)
            if sector_val <= 0 and sector_hint is not None:
                sector_val = int(sector_hint)

            meta = {
                "tic": _safe_int(hdr0.get("TICID"), default=0),
                "sector": sector_val,
                "camera": _safe_int(hdr0.get("CAMERA"), default=0),
                "ccd": _safe_int(hdr0.get("CCD"), default=0),
                "ra_deg": _safe_float(hdr0.get("RA_OBJ")),
                "dec_deg": _safe_float(hdr0.get("DEC_OBJ")),
                "tmag": _safe_float(hdr0.get("TESSMAG")),
                "teff": _safe_float(hdr0.get("TEFF")),
                "radius_rsun": _safe_float(hdr0.get("RADIUS")),
                "logg": _safe_float(hdr0.get("LOGG")),
                "mh": _safe_float(hdr0.get("MH")),
            }
    except Exception as exc:
        LOGGER.debug("Failed parsing QLP FITS (sector=%s): %s", sector_hint, exc)
        return None

    good = (
        np.isfinite(t)
        & np.isfinite(det_flux)
        & np.isfinite(sap_flux)
        & ((quality & QUALITY_BITMASK) == 0)
        & (det_flux > 0.0)
        & (sap_flux > 0.0)
    )
    if int(np.sum(good)) < MIN_SEGMENT_CADENCES:
        return None

    t = t[good]
    det_flux = det_flux[good]
    det_err = det_err[good]
    sap_flux = sap_flux[good]
    bkg = bkg[good]
    sap_x = sap_x[good]
    sap_y = sap_y[good]

    if np.any(np.diff(t) < 0):
        order = np.argsort(t)
        t = t[order]
        det_flux = det_flux[order]
        det_err = det_err[order]
        sap_flux = sap_flux[order]
        bkg = bkg[order]
        sap_x = sap_x[order]
        sap_y = sap_y[order]

    span_days = float(t[-1] - t[0])
    if span_days < MIN_SEGMENT_SPAN_DAYS:
        return None

    det_med = float(np.nanmedian(det_flux))
    sap_med = float(np.nanmedian(sap_flux))
    if not (np.isfinite(det_med) and det_med > 0.0 and np.isfinite(sap_med) and sap_med > 0.0):
        return None

    det_flux = det_flux / det_med
    det_err = det_err / det_med
    sap_flux = sap_flux / sap_med

    if np.any(np.isfinite(sap_x)):
        sap_x = sap_x - float(np.nanmedian(sap_x))
    if np.any(np.isfinite(sap_y)):
        sap_y = sap_y - float(np.nanmedian(sap_y))
    if np.any(np.isfinite(bkg)):
        bkg = bkg - float(np.nanmedian(bkg))

    dt = np.diff(t)
    pos_dt = dt[dt > 0.0]
    if len(pos_dt) == 0:
        return None
    cadence_days = float(np.nanmedian(pos_dt))
    if not (np.isfinite(cadence_days) and cadence_days > 0.0):
        return None

    edge_dist_hr = np.minimum(t - t[0], t[-1] - t) * 24.0
    bad = edge_dist_hr < (EDGE_MASK_DAYS * 24.0)

    gap_idx = np.where(dt > GAP_THRESHOLD_DAYS)[0]
    if len(gap_idx) > 0:
        min_gap_dist_days = np.full(len(t), 999.0, dtype=float)
        for gi in gap_idx:
            t_left = float(t[gi])
            t_right = float(t[gi + 1])
            bad |= (t > (t_left - GAP_MASK_HALF_DAYS)) & (t < (t_right + GAP_MASK_HALF_DAYS))
            min_gap_dist_days = np.minimum(min_gap_dist_days, np.abs(t - t_left))
            min_gap_dist_days = np.minimum(min_gap_dist_days, np.abs(t - t_right))
        min_gap_dist_hr = min_gap_dist_days * 24.0
    else:
        min_gap_dist_hr = np.full(len(t), 999.0, dtype=float)

    return {
        "sector": sector_val,
        "t": t,
        "det_flux": det_flux,
        "det_err": det_err,
        "sap_flux": sap_flux,
        "bkg": bkg,
        "sap_x": sap_x,
        "sap_y": sap_y,
        "bad": bad,
        "edge_dist_hr": edge_dist_hr,
        "min_gap_dist_hr": min_gap_dist_hr,
        "cadence_days": cadence_days,
        "meta": meta,
    }


def _fetch_one_sector(
    sess: requests.Session,
    tic_id: int,
    sector: int,
) -> dict[str, Any] | None:
    url = build_qlp_fits_url(tic_id, sector)
    try:
        resp = request_with_retry(
            sess,
            "GET",
            url,
            max_attempts=3,
            backoff_base=0.75,
            timeout=25.0,
            raise_for_status=False,
        )
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        LOGGER.debug("QLP fetch error for TIC %s S%s: %s", tic_id, sector, exc)
        return None

    if resp.status_code == 404:
        return None
    if resp.status_code >= 400:
        LOGGER.debug("QLP HTTP %s for TIC %s S%s", resp.status_code, tic_id, sector)
        return None

    return parse_qlp_fits(resp.content, sector_hint=sector)


def _row_get(row: Mapping[str, Any] | pd.Series, key: str, default: Any = np.nan) -> Any:
    if isinstance(row, pd.Series):
        return row[key] if key in row.index else default
    return row.get(key, default)


def fetch_and_stitch_qlp(
    sess: requests.Session,
    tic_row: Mapping[str, Any] | pd.Series,
    sectors: Iterable[int],
    *,
    max_workers: int = 8,
) -> dict[str, Any] | None:
    """Download per-sector QLP light curves for a target TIC and bundle segments with TIC metadata."""
    workers = ensure_max_workers(max_workers)
    tic_id = int(_row_get(tic_row, "tic"))
    sector_list = [int(s) for s in sectors]
    if not sector_list:
        return None

    segments: list[dict[str, Any]] = []
    pool_size = min(workers, len(sector_list))

    if pool_size == 1:
        for sec in sector_list:
            seg = _fetch_one_sector(sess, tic_id, sec)
            if seg is not None:
                segments.append(seg)
    else:
        with ThreadPoolExecutor(max_workers=pool_size) as ex:
            futs = [ex.submit(_fetch_one_sector, sess, tic_id, sec) for sec in sector_list]
            for fut in as_completed(futs):
                seg = fut.result()
                if seg is not None:
                    segments.append(seg)

    if not segments:
        return None

    segments.sort(key=lambda s: (int(s["sector"]), float(s["t"][0])))

    first_meta = segments[0]["meta"]
    ra_deg = _safe_float(_row_get(tic_row, "ra_deg", first_meta.get("ra_deg")))
    dec_deg = _safe_float(_row_get(tic_row, "dec_deg", first_meta.get("dec_deg")))
    tmag = _safe_float(_row_get(tic_row, "tmag", first_meta.get("tmag")))
    teff = _safe_float(_row_get(tic_row, "teff", first_meta.get("teff")))
    radius_rsun = _safe_float(_row_get(tic_row, "radius_rsun", np.nan))
    if not np.isfinite(radius_rsun):
        hdr_rad = _safe_float(first_meta.get("radius_rsun"))
        if np.isfinite(hdr_rad) and hdr_rad > 0.0:
            radius_rsun = hdr_rad

    gaia_raw = _row_get(tic_row, "gaia_id", "")
    gaia_id = "" if gaia_raw is None or pd.isna(gaia_raw) else str(gaia_raw).strip()
    if gaia_id.endswith(".0") and gaia_id[:-2].isdigit():
        gaia_id = gaia_id[:-2]

    return {
        "tic": tic_id,
        "ra_deg": ra_deg,
        "dec_deg": dec_deg,
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": radius_rsun,
        "gaia_id": gaia_id,
        "pmra": _safe_float(_row_get(tic_row, "pmra", np.nan)),
        "pmdec": _safe_float(_row_get(tic_row, "pmdec", np.nan)),
        "dist_pc": _safe_float(_row_get(tic_row, "dist_pc", np.nan)),
        "sectors": [int(s["sector"]) for s in segments],
        "segments": segments,
    }
