"""Live survey cutout fetchers, pixel-level artifact rubric, and verification plots."""

from __future__ import annotations

import io
import math
from pathlib import Path
import tarfile
from typing import Any, Literal

from astropy.io import fits
from astropy.stats import sigma_clipped_stats
from astropy.time import Time
import numpy as np
from PIL import Image
import requests
from scipy import ndimage

from .config import (
    DEFAULT_CUTOUT_TIMEOUT_S,
    LEGACY_SURVEY_FITS_URL,
    LEGACY_SURVEY_JPEG_URL,
    PS1_FILENAMES_URL,
    PS1_FITSCUT_URL,
    SKYVIEW_QUERY_URL,
    UNWISE_CUTOUT_FITS_URL,
    configure_matplotlib_agg,
)
from .tap_client import request_with_retry


def extract_fits_epoch(header: fits.Header | dict[str, Any], fallback_epoch: float = 1991.25) -> tuple[float, str]:
    """Extract observation Julian year epoch from FITS header DATE-OBS, MJD-OBS, or EPOCH."""
    date_obs = header.get("DATE-OBS")
    if date_obs:
        text = str(date_obs).strip()
        if text:
            # Handle legacy DD/MM/YY format if encountered in older DSS headers
            if "/" in text and len(text) == 8:
                parts = text.split("/")
                if len(parts) == 3 and all(p.isdigit() for p in parts):
                    day, month, yr2 = int(parts[0]), int(parts[1]), int(parts[2])
                    year = 1900 + yr2 if yr2 >= 50 else 2000 + yr2
                    iso_guess = f"{year:04d}-{month:02d}-{day:02d}"
                    try:
                        return float(Time(iso_guess, format="iso").jyear), f"DATE-OBS:{text}"
                    except Exception:
                        pass
            try:
                return float(Time(text).jyear), f"DATE-OBS:{text}"
            except Exception:
                pass

    mjd_obs = header.get("MJD-OBS")
    if mjd_obs is not None:
        try:
            mjd_val = float(mjd_obs)
            if math.isfinite(mjd_val) and mjd_val > 10000.0:
                return float(Time(mjd_val, format="mjd").jyear), f"MJD-OBS:{mjd_val}"
        except (TypeError, ValueError):
            pass

    epoch_val = header.get("EPOCH")
    if epoch_val is not None:
        try:
            ep = float(epoch_val)
            if math.isfinite(ep) and 1940.0 <= ep <= 2040.0:
                return ep, f"EPOCH:{ep}"
        except (TypeError, ValueError):
            pass

    return float(fallback_epoch), f"FALLBACK:{fallback_epoch}"


def fetch_legacysurvey_fits(
    ra_deg: float,
    dec_deg: float,
    *,
    layer: str = "ls-dr10",
    size: int = 96,
    pixscale: float = 0.262,
    bands: str = "grz",
    out_path: Path | str | None = None,
    session: requests.Session | None = None,
    timeout: float = DEFAULT_CUTOUT_TIMEOUT_S,
) -> dict[str, Any]:
    """Download Legacy Survey DR10 FITS cutout (`ls-dr10` or `ls-dr10-resid`)."""
    params = {
        "ra": f"{float(ra_deg):.6f}",
        "dec": f"{float(dec_deg):.6f}",
        "layer": layer,
        "pixscale": f"{float(pixscale)}",
        "size": int(size),
        "bands": bands,
    }
    resp = request_with_retry("GET", LEGACY_SURVEY_FITS_URL, params=params, session=session, timeout=timeout)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(resp.content)
        saved_path: str | None = str(p)
    else:
        saved_path = None

    with fits.open(io.BytesIO(resp.content)) as hdul:
        data = np.asarray(hdul[0].data, dtype=float)
        header = hdul[0].header.copy()

    return {
        "data": data,
        "header": header,
        "url": resp.url,
        "path": saved_path,
        "layer": layer,
        "bands": bands,
        "pixscale": float(pixscale),
    }


def fetch_legacysurvey_jpeg(
    ra_deg: float,
    dec_deg: float,
    *,
    layer: str = "ls-dr10",
    size: int = 96,
    pixscale: float = 0.262,
    out_path: Path | str | None = None,
    session: requests.Session | None = None,
    timeout: float = DEFAULT_CUTOUT_TIMEOUT_S,
) -> dict[str, Any]:
    """Download Legacy Survey DR10 RGB JPEG cutout (`ls-dr10` or `ls-dr10-resid`)."""
    params = {
        "ra": f"{float(ra_deg):.6f}",
        "dec": f"{float(dec_deg):.6f}",
        "layer": layer,
        "pixscale": f"{float(pixscale)}",
        "size": int(size),
    }
    resp = request_with_retry("GET", LEGACY_SURVEY_JPEG_URL, params=params, session=session, timeout=timeout)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(resp.content)
        saved_path: str | None = str(p)
    else:
        saved_path = None

    with Image.open(io.BytesIO(resp.content)) as img:
        rgb = np.asarray(img.convert("RGB"))

    return {
        "image": rgb,
        "url": resp.url,
        "path": saved_path,
        "layer": layer,
        "pixscale": float(pixscale),
    }


def fetch_ps1_cutout(
    ra_deg: float,
    dec_deg: float,
    *,
    filters: str = "r",
    size_px: int = 96,
    output_format: str = "fits",
    out_path: Path | str | None = None,
    session: requests.Session | None = None,
    timeout: float = DEFAULT_CUTOUT_TIMEOUT_S,
) -> dict[str, Any]:
    """Query Pan-STARRS PS1 ps1filenames.py and download a cutout via fitscut.cgi."""
    fn_resp = request_with_retry(
        "GET",
        PS1_FILENAMES_URL,
        params={
            "ra": f"{float(ra_deg):.6f}",
            "dec": f"{float(dec_deg):.6f}",
            "filters": filters,
            "type": "stack",
        },
        session=session,
        timeout=timeout,
    )
    lines = [ln.strip() for ln in (fn_resp.text or "").splitlines() if ln.strip()]
    if len(lines) < 2:
        raise RuntimeError(f"No Pan-STARRS PS1 coverage at ({ra_deg:.5f}, {dec_deg:.5f})")

    headers = lines[0].split()
    rows = [dict(zip(headers, ln.split())) for ln in lines[1:]]
    by_filter = {r.get("filter", ""): r.get("filename", "") for r in rows if r.get("filename")}
    if not by_filter:
        raise RuntimeError(f"PS1 filename table lacked valid paths at ({ra_deg:.5f}, {dec_deg:.5f})")

    fmt = output_format.lower().strip()
    cut_params: dict[str, Any] = {
        "ra": f"{float(ra_deg):.6f}",
        "dec": f"{float(dec_deg):.6f}",
        "size": int(size_px),
        "format": fmt,
    }
    if fmt == "fits" or len(filters) == 1:
        chosen_band = filters[0] if filters[0] in by_filter else next(iter(by_filter))
        cut_params["red"] = by_filter[chosen_band]
    else:
        bands = [b for b in filters if b in by_filter]
        if len(bands) >= 3:
            cut_params["red"] = by_filter[bands[2]]
            cut_params["green"] = by_filter[bands[1]]
            cut_params["blue"] = by_filter[bands[0]]
        else:
            cut_params["red"] = by_filter[bands[0]]

    cut_resp = request_with_retry("GET", PS1_FITSCUT_URL, params=cut_params, session=session, timeout=timeout)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(cut_resp.content)
        saved_path: str | None = str(p)
    else:
        saved_path = None

    result: dict[str, Any] = {
        "url": cut_resp.url,
        "path": saved_path,
        "filters": filters,
        "pixscale": 0.25,
    }
    if fmt == "fits":
        with fits.open(io.BytesIO(cut_resp.content)) as hdul:
            result["data"] = np.asarray(hdul[0].data, dtype=float)
            result["header"] = hdul[0].header.copy()
            ep, ep_src = extract_fits_epoch(result["header"], fallback_epoch=2012.0)
            result["epoch_year"] = ep
            result["epoch_source"] = ep_src
    else:
        with Image.open(io.BytesIO(cut_resp.content)) as img:
            result["image"] = np.asarray(img.convert("RGB"))
    return result


def fetch_dss2_fits(
    ra_deg: float,
    dec_deg: float,
    *,
    size_arcmin: float = 1.5,
    pixels: int = 90,
    survey: str = "DSS2 Red",
    out_path: Path | str | None = None,
    session: requests.Session | None = None,
    timeout: float = DEFAULT_CUTOUT_TIMEOUT_S,
) -> dict[str, Any]:
    """Fetch DSS2 Red FITS cutout from NASA SkyView and extract observation epoch."""
    size_deg = float(size_arcmin) / 60.0
    params = {
        "Position": f"{float(ra_deg):.6f},{float(dec_deg):.6f}",
        "Survey": survey,
        "Pixels": int(pixels),
        "Size": f"{size_deg:.6f}",
        "Return": "FITS",
    }
    resp = request_with_retry("GET", SKYVIEW_QUERY_URL, params=params, session=session, timeout=timeout)
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(resp.content)
        saved_path: str | None = str(p)
    else:
        saved_path = None

    with fits.open(io.BytesIO(resp.content)) as hdul:
        data = np.asarray(hdul[0].data, dtype=float)
        header = hdul[0].header.copy()

    epoch_year, epoch_source = extract_fits_epoch(header, fallback_epoch=1991.25)
    pixscale = (float(size_arcmin) * 60.0) / max(1, int(pixels))
    return {
        "data": data,
        "header": header,
        "epoch_year": epoch_year,
        "epoch_source": epoch_source,
        "url": resp.url,
        "path": saved_path,
        "survey": survey,
        "pixscale": pixscale,
    }


def fetch_unwise_cutout(
    ra_deg: float,
    dec_deg: float,
    *,
    bands: str = "12",
    size: int = 48,
    version: str = "neo7",
    out_dir: Path | str | None = None,
    session: requests.Session | None = None,
    timeout: float = DEFAULT_CUTOUT_TIMEOUT_S,
) -> dict[str, Any]:
    """Fetch unWISE FITS cutout archive (or single FITS) for W1/W2."""
    params = {
        "version": version,
        "ra": f"{float(ra_deg):.6f}",
        "dec": f"{float(dec_deg):.6f}",
        "size": int(size),
        "bands": bands,
    }
    resp = request_with_retry("GET", UNWISE_CUTOUT_FITS_URL, params=params, session=session, timeout=timeout)

    band_images: dict[str, np.ndarray] = {}
    band_headers: dict[str, fits.Header] = {}
    saved_files: list[str] = []

    raw_bytes = resp.content
    # unWISE returns a .tar.gz containing individual band FITS files
    try:
        with tarfile.open(fileobj=io.BytesIO(raw_bytes), mode="r:*") as tf:
            for member in tf.getmembers():
                if not member.isfile() or not member.name.endswith(".fits"):
                    continue
                if "-img-" not in member.name and "img" not in member.name:
                    continue
                extracted = tf.extractfile(member)
                if extracted is None:
                    continue
                fits_bytes = extracted.read()
                band_key = "W1" if "-w1-" in member.name.lower() else ("W2" if "-w2-" in member.name.lower() else member.name)
                with fits.open(io.BytesIO(fits_bytes)) as hdul:
                    band_images[band_key] = np.asarray(hdul[0].data, dtype=float)
                    band_headers[band_key] = hdul[0].header.copy()
                if out_dir is not None:
                    out_p = Path(out_dir) / Path(member.name).name
                    out_p.parent.mkdir(parents=True, exist_ok=True)
                    out_p.write_bytes(fits_bytes)
                    saved_files.append(str(out_p))
    except tarfile.TarError:
        # Fallback if a mock or single-band service returns FITS directly
        with fits.open(io.BytesIO(raw_bytes)) as hdul:
            band_images["W1"] = np.asarray(hdul[0].data, dtype=float)
            band_headers["W1"] = hdul[0].header.copy()

    return {
        "bands": band_images,
        "headers": band_headers,
        "url": resp.url,
        "paths": saved_files,
        "version": version,
        "pixscale": 2.75,
    }


def _to_2d_image(image_data: np.ndarray) -> np.ndarray:
    arr = np.asarray(image_data, dtype=float)
    if arr.ndim == 2:
        return arr
    if arr.ndim == 3:
        if arr.shape[0] <= 4 and arr.shape[1] > 4 and arr.shape[2] > 4:
            # (C, H, W)
            with np.errstate(invalid="ignore"):
                return np.nanmean(arr, axis=0)
        # (H, W, C)
        with np.errstate(invalid="ignore"):
            return np.nanmean(arr, axis=2)
    raise ValueError(f"Expected 2D or 3D image array, got shape {arr.shape}")


def _extract_source_mag(src: dict[str, Any]) -> float | None:
    for key in ("mag", "phot_g_mean_mag", "g_mag", "r_mag", "w1mpro"):
        val = src.get(key)
        if val is not None:
            try:
                fval = float(val)
                if math.isfinite(fval):
                    return fval
            except (TypeError, ValueError):
                continue
    return None


def _extract_source_pm(src: dict[str, Any]) -> float | None:
    if "pm" in src and src["pm"] is not None:
        try:
            val = float(src["pm"])
            if math.isfinite(val):
                return val
        except (TypeError, ValueError):
            pass
    if "pm_mas_yr" in src and src["pm_mas_yr"] is not None:
        try:
            val = float(src["pm_mas_yr"])
            if math.isfinite(val):
                return val
        except (TypeError, ValueError):
            pass
    pmra = src.get("pmra")
    pmdec = src.get("pmdec")
    if pmra is not None and pmdec is not None:
        try:
            hypot = math.hypot(float(pmra), float(pmdec))
            if math.isfinite(hypot):
                return hypot
        except (TypeError, ValueError):
            pass
    return None


def evaluate_cutout_rubric(
    image_data: np.ndarray,
    pixscale_arcsec: float,
    mode: Literal["point_source", "extended_lens"] = "point_source",
    nearby_sources: list[dict[str, Any]] | None = None,
    psf_fwhm_arcsec: float = 1.3,
) -> dict[str, Any]:
    """Run objective pixel-level and catalog-assisted artifact checks on a cutout.

    Supports:
    - mode="point_source" (Tracks 1 & 3): flags >1 peak inside 6", nearby blends inside PSF radius.
    - mode="extended_lens" (Track 2): allows multi-knot lensed arcs in 1.0"-4.5", checking only
      bright foreground stellar contamination, saturation, diffraction spikes, and bright-star halos.
    """
    if mode not in {"point_source", "extended_lens"}:
        raise ValueError(f"Unsupported rubric mode: {mode!r}")

    img = _to_2d_image(image_data)
    h, w = img.shape
    cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
    yy, xx = np.indices((h, w), dtype=float)
    dx_arcsec = (xx - cx) * float(pixscale_arcsec)
    dy_arcsec = (yy - cy) * float(pixscale_arcsec)
    r_arcsec = np.hypot(dx_arcsec, dy_arcsec)

    finite_mask = np.isfinite(img)
    if not np.any(finite_mask):
        return {
            "pass": False,
            "mode": mode,
            "checks": {
                "saturation_check": {"pass": False, "reason": "no_finite_pixels"},
                "diffraction_spike_check": {"pass": False, "reason": "no_finite_pixels"},
                "blending_crowding_check": {"pass": False, "reason": "no_finite_pixels"},
                "bright_star_halo_check": {"pass": False, "reason": "no_finite_pixels"},
            },
            "notes": "Cutout contains no finite pixels.",
        }

    # Sky background estimation from outer annulus (r >= 6.0" or outer 30% of radius)
    max_r = float(np.max(r_arcsec))
    sky_region = finite_mask & (r_arcsec >= min(6.0, 0.55 * max_r))
    if np.sum(sky_region) < 25:
        sky_region = finite_mask
    _, sky_med, sky_std = sigma_clipped_stats(img[sky_region], sigma=3.0, maxiters=5)
    if not math.isfinite(sky_std) or sky_std <= 0.0:
        mad = float(np.median(np.abs(img[sky_region] - sky_med)))
        sky_std = max(1.4826 * mad, 1e-9)

    img_sub = np.where(finite_mask, img - sky_med, np.nan)

    # 1. Saturation / NaN / flat-topped clipped peak check
    inner_sat_mask = r_arcsec <= 5.0  # 10" diameter inner region
    inner_total = int(np.sum(inner_sat_mask))
    inner_nan = int(np.sum(inner_sat_mask & (~finite_mask)))
    nan_fraction = (inner_nan / inner_total) if inner_total > 0 else 1.0

    core_nan_mask = (r_arcsec <= 2.5) & (~finite_mask)
    core_nan_pixels = int(np.sum(core_nan_mask))

    sat_zone = finite_mask & (r_arcsec <= 10.0)
    flat_peak_pixels = 0
    if np.any(sat_zone):
        peak_val = float(np.max(img_sub[sat_zone]))
        if peak_val > 10.0 * sky_std:
            tol = max(1e-5 * abs(peak_val), 1e-6)
            at_peak = sat_zone & (np.abs(img_sub - peak_val) <= tol)
            labeled, n_comp = ndimage.label(at_peak, structure=np.ones((3, 3)))
            if n_comp > 0:
                counts = np.bincount(labeled.ravel())[1:]
                flat_peak_pixels = int(np.max(counts)) if counts.size else 0

    sat_pass = (nan_fraction <= 0.05) and (core_nan_pixels < 4) and (flat_peak_pixels < 4)
    saturation_check = {
        "pass": bool(sat_pass),
        "nan_fraction_inner10": round(float(nan_fraction), 4),
        "core_nan_pixels_r2_5": int(core_nan_pixels),
        "flat_peak_contiguous_pixels": int(flat_peak_pixels),
    }

    # 2. Diffraction spike check (0, 90, 45, 135 deg rays evaluated independently beyond 4")
    r_outer_limit = min(max_r - 0.5 * pixscale_arcsec, 12.0)
    spike_annulus = finite_mask & (r_arcsec > 4.0) & (r_arcsec <= max(r_outer_limit, 4.5))
    ray_half_w = max(1.2 * float(pixscale_arcsec), 0.45 * float(psf_fwhm_arcsec))

    cardinal_ratio = 0.0
    diagonal_ratio = 0.0
    cardinal_sig_px = 0
    diagonal_sig_px = 0

    if np.sum(spike_annulus) >= 16:
        ann_vals = img_sub[spike_annulus]
        ann_med = float(np.median(ann_vals))
        baseline = max(ann_med, float(sky_std))

        horiz_mask = spike_annulus & (np.abs(dy_arcsec) <= ray_half_w)
        vert_mask = spike_annulus & (np.abs(dx_arcsec) <= ray_half_w)
        diag_d1 = np.abs(dx_arcsec - dy_arcsec) / math.sqrt(2.0)
        diag_d2 = np.abs(dx_arcsec + dy_arcsec) / math.sqrt(2.0)
        diag1_mask = spike_annulus & (diag_d1 <= ray_half_w)
        diag2_mask = spike_annulus & (diag_d2 <= ray_half_w)

        def _ray_stats(mask: np.ndarray) -> tuple[float, int]:
            if not np.any(mask):
                return 0.0, 0
            vals = img_sub[mask]
            return float(np.percentile(vals, 80)) / baseline, int(np.sum(vals > 3.0 * sky_std))

        h_ratio, h_sig = _ray_stats(horiz_mask)
        v_ratio, v_sig = _ray_stats(vert_mask)
        d1_ratio, d1_sig = _ray_stats(diag1_mask)
        d2_ratio, d2_sig = _ray_stats(diag2_mask)

        if h_ratio >= v_ratio:
            cardinal_ratio, cardinal_sig_px = h_ratio, h_sig
        else:
            cardinal_ratio, cardinal_sig_px = v_ratio, v_sig

        if d1_ratio >= d2_ratio:
            diagonal_ratio, diagonal_sig_px = d1_ratio, d1_sig
        else:
            diagonal_ratio, diagonal_sig_px = d2_ratio, d2_sig

    spike_detected = (cardinal_ratio > 3.5 and cardinal_sig_px >= 4) or (
        diagonal_ratio > 3.5 and diagonal_sig_px >= 4
    )
    diffraction_spike_check = {
        "pass": bool(not spike_detected),
        "cardinal_ratio": round(float(cardinal_ratio), 3),
        "diagonal_ratio": round(float(diagonal_ratio), 3),
        "cardinal_sig_pixels": cardinal_sig_px,
        "diagonal_sig_pixels": diagonal_sig_px,
    }

    # 3. Blending / crowding check
    sources = list(nearby_sources or [])
    blend_reasons: list[str] = []
    n_pixel_peaks = 0

    if mode == "point_source":
        psf_radius = 6.0 if psf_fwhm_arcsec >= 3.0 else 2.5
        for src in sources:
            sep = src.get("sep_arcsec")
            if sep is None:
                continue
            sep_f = float(sep)
            limit = 6.0 if str(src.get("band", "")).upper().startswith("W") else psf_radius
            if sep_f <= limit:
                blend_reasons.append(f"catalog_neighbor_within_{limit:.1f}arcsec(sep={sep_f:.2f})")

        # Pixel-level local maxima above 5 * sigma_sky inside 6"
        filled = np.where(finite_mask, img_sub, 0.0)
        nbr_size = max(3, int(round(2.0 * float(psf_fwhm_arcsec) / float(pixscale_arcsec))))
        if nbr_size % 2 == 0:
            nbr_size += 1
        local_max = ndimage.maximum_filter(filled, size=nbr_size)
        peak_mask = finite_mask & (r_arcsec <= 6.0) & (filled == local_max) & (filled > 5.0 * sky_std)
        _, n_pixel_peaks = ndimage.label(peak_mask, structure=np.ones((3, 3)))
        if n_pixel_peaks > 1:
            blend_reasons.append(f"multiple_pixel_peaks_in_6arcsec(n={n_pixel_peaks})")
    else:
        # extended_lens: allow multi-knot lensed arcs in 1.0"-4.5", reject bright/high-PM foreground stars
        for src in sources:
            sep = src.get("sep_arcsec")
            if sep is None:
                continue
            sep_f = float(sep)
            mag = _extract_source_mag(src)
            pm = _extract_source_pm(src)
            if mag is not None and mag < 14.0 and sep_f <= 15.0:
                blend_reasons.append(f"bright_foreground_star(mag={mag:.2f},sep={sep_f:.2f})")
            if pm is not None and pm > 5.0 and sep_f <= 1.5:
                blend_reasons.append(f"foreground_high_pm_star(pm={pm:.2f},sep={sep_f:.2f})")

    blending_crowding_check = {
        "pass": len(blend_reasons) == 0,
        "pixel_peaks_within_6arcsec": int(n_pixel_peaks),
        "reasons": blend_reasons,
    }

    # 4. Bright-star halo check
    halo_reasons: list[str] = []
    for src in sources:
        sep = src.get("sep_arcsec")
        mag = _extract_source_mag(src)
        if sep is None or mag is None:
            continue
        sep_f = float(sep)
        if mag < 8.0 and sep_f <= 90.0:
            halo_reasons.append(f"very_bright_star(mag={mag:.2f},sep={sep_f:.1f})")
        elif mag < 11.0 and sep_f <= 30.0:
            halo_reasons.append(f"bright_star(mag={mag:.2f},sep={sep_f:.1f})")

    bright_star_halo_check = {
        "pass": len(halo_reasons) == 0,
        "reasons": halo_reasons,
    }

    checks = {
        "saturation_check": saturation_check,
        "diffraction_spike_check": diffraction_spike_check,
        "blending_crowding_check": blending_crowding_check,
        "bright_star_halo_check": bright_star_halo_check,
    }
    overall_pass = all(c["pass"] for c in checks.values())
    failed_names = [name for name, res in checks.items() if not res["pass"]]
    notes = "PASS" if overall_pass else f"FAIL: {', '.join(failed_names)}"

    return {
        "pass": bool(overall_pass),
        "mode": mode,
        "checks": checks,
        "notes": notes,
    }


def _stretch_image(arr: np.ndarray, stretch: str = "asinh") -> np.ndarray:
    finite = np.isfinite(arr)
    if not np.any(finite):
        return np.zeros_like(arr, dtype=float)
    vals = arr[finite]
    lo, hi = np.percentile(vals, [1.0, 99.5])
    if hi <= lo:
        hi = lo + 1e-6
    norm = np.clip((np.where(finite, arr, lo) - lo) / (hi - lo), 0.0, 1.0)
    if stretch == "asinh":
        return np.arcsinh(10.0 * norm) / np.arcsinh(10.0)
    if stretch == "log":
        return np.log1p(100.0 * norm) / np.log1p(100.0)
    return norm


def plot_multipanel_cutout(
    panels: list[dict[str, Any]],
    output_path: Path | str,
    *,
    title: str | None = None,
    figsize: tuple[float, float] | None = None,
    dpi: int = 150,
) -> Path:
    """Render a multi-panel cutout verification PNG with angular overlays."""
    configure_matplotlib_agg()
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle

    n_panels = max(1, len(panels))
    fig_w, fig_h = figsize or (4.0 * n_panels, 4.3)
    fig, axes = plt.subplots(1, n_panels, figsize=(fig_w, fig_h), squeeze=False)
    ax_row = axes[0]

    for ax, panel in zip(ax_row, panels):
        data = np.asarray(panel["data"])
        pixscale = float(panel.get("pixscale_arcsec", 0.262))
        if data.ndim == 3 and data.shape[2] in (3, 4):
            h, w, _ = data.shape
            half_w = 0.5 * w * pixscale
            half_h = 0.5 * h * pixscale
            extent = (-half_w, half_w, -half_h, half_h)
            ax.imshow(data, origin="lower", extent=extent)
        else:
            arr2d = _to_2d_image(data)
            h, w = arr2d.shape
            half_w = 0.5 * w * pixscale
            half_h = 0.5 * h * pixscale
            extent = (-half_w, half_w, -half_h, half_h)
            stretched = _stretch_image(arr2d, stretch=str(panel.get("stretch", "asinh")))
            ax.imshow(stretched, origin="lower", cmap=panel.get("cmap", "magma"), extent=extent)

        if panel.get("contours") is not None:
            c_data = np.asarray(panel["contours"], dtype=float)
            ch, cw = c_data.shape
            c_extent = (-0.5 * cw * pixscale, 0.5 * cw * pixscale, -0.5 * ch * pixscale, 0.5 * ch * pixscale)
            finite_c = c_data[np.isfinite(c_data)]
            if finite_c.size > 0:
                levels = np.percentile(finite_c, [85.0, 93.0, 98.0])
                if np.all(np.diff(levels) > 0):
                    ax.contour(c_data, levels=levels, extent=c_extent, colors="cyan", linewidths=0.8, alpha=0.85)

        for ch_mark in panel.get("crosshairs", [{"dx_arcsec": 0.0, "dy_arcsec": 0.0, "color": "lime"}]):
            ax.plot(
                float(ch_mark.get("dx_arcsec", 0.0)),
                float(ch_mark.get("dy_arcsec", 0.0)),
                marker=ch_mark.get("marker", "+"),
                markersize=float(ch_mark.get("size", 11)),
                markeredgewidth=1.4,
                color=ch_mark.get("color", "lime"),
                label=ch_mark.get("label"),
            )

        for circ in panel.get("circles", []):
            patch = Circle(
                (float(circ.get("dx_arcsec", 0.0)), float(circ.get("dy_arcsec", 0.0))),
                float(circ["radius_arcsec"]),
                fill=False,
                edgecolor=circ.get("color", "cyan"),
                linestyle=circ.get("linestyle", "--"),
                linewidth=1.1,
                label=circ.get("label"),
            )
            ax.add_patch(patch)

        for arr in panel.get("arrows", []):
            ax.annotate(
                "",
                xy=(
                    float(arr.get("dx_arcsec", 0.0)) + float(arr.get("vx_arcsec", 0.0)),
                    float(arr.get("dy_arcsec", 0.0)) + float(arr.get("vy_arcsec", 0.0)),
                ),
                xytext=(float(arr.get("dx_arcsec", 0.0)), float(arr.get("dy_arcsec", 0.0))),
                arrowprops={"arrowstyle": "->", "color": arr.get("color", "yellow"), "lw": 1.6},
            )

        if panel.get("metrics_box"):
            ax.text(
                0.03,
                0.03,
                str(panel["metrics_box"]),
                transform=ax.transAxes,
                fontsize=7.5,
                color="white",
                va="bottom",
                ha="left",
                bbox={"boxstyle": "round,pad=0.3", "facecolor": "black", "alpha": 0.7},
            )

        ax.set_title(str(panel.get("title", "")), fontsize=9.5)
        ax.set_xlabel("Delta RA (arcsec)", fontsize=8)
        ax.set_ylabel("Delta Dec (arcsec)", fontsize=8)
        if any(ch.get("label") for ch in panel.get("crosshairs", [])) or any(
            c.get("label") for c in panel.get("circles", [])
        ):
            ax.legend(loc="upper right", fontsize=7, framealpha=0.6)

    if title:
        fig.suptitle(title, fontsize=11, fontweight="bold")
    fig.tight_layout()
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    return out


def plot_tess_lightcurve_3panel(
    output_path: Path | str,
    time_d: np.ndarray,
    pdcsap_flux: np.ndarray,
    *,
    sap_flux: np.ndarray | None = None,
    dip_time_d: float | None = None,
    dip_duration_d: float = 0.08,
    sap_bkg: np.ndarray | None = None,
    centroid_offset_px: np.ndarray | None = None,
    title: str | None = None,
    dpi: int = 150,
) -> Path:
    """Render 3-panel TESS diagnostic light-curve verification PNG."""
    configure_matplotlib_agg()
    import matplotlib.pyplot as plt

    t = np.asarray(time_d, dtype=float)
    pdc = np.asarray(pdcsap_flux, dtype=float)

    fig, axes = plt.subplots(3, 1, figsize=(10.0, 8.5))

    # Panel 1: Full PDCSAP + dip marker
    axes[0].plot(t, pdc, ".", ms=2.5, color="#1f77b4", alpha=0.8, label="PDCSAP_FLUX (norm)")
    if dip_time_d is not None:
        axes[0].axvline(float(dip_time_d), color="crimson", linestyle="--", lw=1.2, label="Detected dip")
    axes[0].set_ylabel("Norm. Flux")
    axes[0].set_title(title or "TESS Light-Curve Verification")
    axes[0].legend(loc="lower left", fontsize=8)

    # Panel 2: Zoomed dip window PDCSAP vs SAP
    center_t = float(dip_time_d) if dip_time_d is not None else float(np.nanmedian(t))
    half_win = max(5.0 * float(dip_duration_d), 0.25)
    zoom_mask = np.isfinite(t) & (np.abs(t - center_t) <= half_win)
    if np.any(zoom_mask):
        axes[1].plot(t[zoom_mask] - center_t, pdc[zoom_mask], "o-", ms=3, lw=0.9, color="#1f77b4", label="PDCSAP")
        if sap_flux is not None:
            sap = np.asarray(sap_flux, dtype=float)
            axes[1].plot(t[zoom_mask] - center_t, sap[zoom_mask], "s--", ms=2.8, lw=0.8, color="#ff7f0e", alpha=0.85, label="SAP")
    axes[1].axvline(0.0, color="crimson", linestyle=":", lw=1.0)
    axes[1].set_ylabel("Zoomed Flux")
    axes[1].set_xlabel(f"Time - {center_t:.4f} (BTJD days)")
    axes[1].legend(loc="lower left", fontsize=8)

    # Panel 3: SAP_BKG and local centroid displacement
    ax_bkg = axes[2]
    if sap_bkg is not None and np.any(zoom_mask):
        bkg = np.asarray(sap_bkg, dtype=float)
        ax_bkg.plot(t[zoom_mask] - center_t, bkg[zoom_mask], "-", lw=1.0, color="#2ca02c", label="SAP_BKG")
    ax_bkg.set_ylabel("SAP_BKG", color="#2ca02c")
    ax_bkg.set_xlabel(f"Time - {center_t:.4f} (BTJD days)")

    if centroid_offset_px is not None and np.any(zoom_mask):
        ax_cent = ax_bkg.twinx()
        cent = np.asarray(centroid_offset_px, dtype=float)
        ax_cent.plot(t[zoom_mask] - center_t, cent[zoom_mask], ".-", lw=0.9, color="#9467bd", label="Centroid dR (px)")
        ax_cent.set_ylabel("Centroid dR (px)", color="#9467bd")

    fig.tight_layout()
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=dpi)
    plt.close(fig)
    return out
