"""TESSCut FFI target-pixel difference imaging and centroid offset analysis."""

from __future__ import annotations

import os
import time
import warnings
from pathlib import Path
from typing import Any

from .config import QUALITY_BITMASK, TESSCUT_DIR, configure_environment

configure_environment()

import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS


def _to_float(val: Any) -> float:
    try:
        v = float(val)
        return v if np.isfinite(v) else float("nan")
    except (TypeError, ValueError):
        return float("nan")


def _parse_sectors(cand: dict[str, Any]) -> list[int]:
    raw = cand.get("sectors", "")
    if isinstance(raw, (list, tuple, set)):
        out = []
        for item in raw:
            try:
                out.append(int(item))
            except (TypeError, ValueError):
                pass
        return out
    if isinstance(raw, str):
        out = []
        for tok in raw.replace(";", ",").split(","):
            tok = tok.strip()
            if tok:
                try:
                    out.append(int(tok))
                except ValueError:
                    pass
        return out
    try:
        return [int(raw)]
    except (TypeError, ValueError):
        return []


def _propagate_j2000_to_epoch(
    ra_deg: float,
    dec_deg: float,
    pmra_mas_yr: float,
    pmdec_mas_yr: float,
    epoch_jd_tdb: float,
) -> tuple[float, float]:
    """Propagate J2000 ICRS coordinates to observation epoch using proper motion."""
    if not (np.isfinite(ra_deg) and np.isfinite(dec_deg)):
        return float("nan"), float("nan")
    if not (np.isfinite(pmra_mas_yr) and np.isfinite(pmdec_mas_yr) and np.isfinite(epoch_jd_tdb)):
        return float(ra_deg), float(dec_deg)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        sc = SkyCoord(
            ra=ra_deg * u.deg,
            dec=dec_deg * u.deg,
            pm_ra_cosdec=pmra_mas_yr * u.mas / u.yr,
            pm_dec=pmdec_mas_yr * u.mas / u.yr,
            obstime=Time("J2000.0", scale="tdb"),
            frame="icrs",
        )
        sc_obs = sc.apply_space_motion(new_obstime=Time(epoch_jd_tdb, format="jd", scale="tdb"))
    return float(sc_obs.ra.deg), float(sc_obs.dec.deg)


def _in_transit_and_oot_masks(
    t: np.ndarray,
    cand: dict[str, Any],
) -> tuple[np.ndarray, np.ndarray]:
    """Compute boolean in-transit and local out-of-transit masks on time array t."""
    ttype = str(cand.get("transit_type", "SINGLE-TRANSIT"))
    p_d = _to_float(cand.get("period_d"))
    t0 = _to_float(cand.get("epoch_btjd"))
    dur_hr = _to_float(cand.get("duration_hr"))
    dur_d = dur_hr / 24.0 if np.isfinite(dur_hr) and dur_hr > 0 else float("nan")

    if not (np.isfinite(t0) and np.isfinite(dur_d) and dur_d > 0):
        false_arr = np.zeros(len(t), dtype=bool)
        return false_arr, false_arr

    if ttype != "SINGLE-TRANSIT" and np.isfinite(p_d) and p_d > 0:
        dt_rel = ((t - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
    else:
        dt_rel = t - t0

    in_tr = np.abs(dt_rel) <= 0.45 * dur_d
    oot = (np.abs(dt_rel) > 1.2 * dur_d) & (np.abs(dt_rel) <= max(0.8, 3.5 * dur_d))
    return in_tr, oot


def compute_diff_image_from_hdul(
    hdul: fits.HDUList,
    cand: dict[str, Any],
    *,
    sector: int | None = None,
) -> dict[str, Any]:
    """Compute Out-minus-In difference image and centroid offset from a TESSCut HDUList."""
    tpf_sector = sector
    if tpf_sector is None and len(hdul) > 0:
        raw_sec = hdul[0].header.get("SECTOR")
        if raw_sec is not None:
            try:
                tpf_sector = int(raw_sec)
            except (TypeError, ValueError):
                tpf_sector = None

    data = hdul[1].data
    t = np.asarray(data["TIME"], dtype=float)
    flux_cube = np.asarray(data["FLUX"], dtype=float)
    if flux_cube.ndim != 3:
        raise ValueError(f"Expected 3D FLUX cube (N, H, W), got shape {flux_cube.shape}")
    _, H, W = flux_cube.shape
    if H < 5 or W < 5:
        raise ValueError(f"Cutout shape {(H, W)} is smaller than minimum 5x5")

    col_names = set(data.columns.names or [])
    q = np.asarray(data["QUALITY"], dtype=int) if "QUALITY" in col_names else np.zeros(len(t), dtype=int)

    if len(hdul) > 2 and hdul[2].data is not None:
        aperture = np.asarray(hdul[2].data, dtype=int)
        wcs = WCS(hdul[2].header)
    else:
        aperture = np.ones((H, W), dtype=int)
        wcs = WCS(hdul[1].header)

    valid = np.isfinite(t) & ((q & QUALITY_BITMASK) == 0)
    t = t[valid]
    flux_cube = flux_cube[valid]

    in_tr, oot = _in_transit_and_oot_masks(t, cand)
    n_in = int(np.sum(in_tr))
    n_oot = int(np.sum(oot))

    nan_img = np.full((H, W), np.nan, dtype=float)
    if n_in < 5 or n_oot < 15:
        return {
            "oot_img": nan_img,
            "diff_img": nan_img,
            "wcs": wcs,
            "aperture": aperture,
            "tgt_col": float("nan"),
            "tgt_row": float("nan"),
            "cent_c": float("nan"),
            "cent_r": float("nan"),
            "tpf_offset_px": float("nan"),
            "tpf_offset_arcsec": float("nan"),
            "tpf_diff_snr": float("nan"),
            "tpf_ra_deg": float("nan"),
            "tpf_dec_deg": float("nan"),
            "tpf_flag": "TOO_FEW_FRAMES",
            "tpf_sector": tpf_sector,
            "n_in": n_in,
            "n_oot": n_oot,
            "bg_pedestal": float("nan"),
            "bg_sigma": float("nan"),
        }

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        oot_img = np.nanmedian(flux_cube[oot], axis=0)
        in_img = np.nanmedian(flux_cube[in_tr], axis=0)
    raw_diff = oot_img - in_img

    # Outer-ring 1-pixel perimeter robust 2D planar background model: z = a + b*(col-c0) + c*(row-r0)
    outer_mask = np.zeros((H, W), dtype=bool)
    outer_mask[0, :] = True
    outer_mask[-1, :] = True
    outer_mask[:, 0] = True
    outer_mask[:, -1] = True

    rr_all, cc_all = np.mgrid[0:H, 0:W]
    valid_outer = outer_mask & np.isfinite(raw_diff)
    n_outer = int(np.sum(valid_outer))

    if n_outer == 0:
        bg_pedestal = 0.0
        bg_sigma = float("nan")
        diff_img = raw_diff.copy()
    elif n_outer < 6:
        outer_vals = raw_diff[valid_outer]
        bg_pedestal = float(np.median(outer_vals))
        bg_sigma = float(1.4826 * np.median(np.abs(outer_vals - bg_pedestal)))
        if bg_sigma <= 0.0:
            std_outer = float(np.std(outer_vals))
            bg_sigma = std_outer if std_outer > 0.0 else 1e-6
        diff_img = raw_diff - bg_pedestal
    else:
        r_out = rr_all[valid_outer].astype(float)
        c_out = cc_all[valid_outer].astype(float)
        z_out = raw_diff[valid_outer].astype(float)
        c0_ref = 0.5 * (W - 1)
        r0_ref = 0.5 * (H - 1)

        keep = np.ones(n_outer, dtype=bool)
        coeffs: np.ndarray | None = None
        for _ in range(5):
            if int(np.sum(keep)) < 6:
                break
            X = np.column_stack([np.ones(int(np.sum(keep))), c_out[keep] - c0_ref, r_out[keep] - r0_ref])
            if np.linalg.matrix_rank(X) < 3:
                break
            fit_c, _, _, _ = np.linalg.lstsq(X, z_out[keep], rcond=None)
            coeffs = fit_c
            pred_out = fit_c[0] + fit_c[1] * (c_out - c0_ref) + fit_c[2] * (r_out - r0_ref)
            resid_out = z_out - pred_out
            med_res = float(np.median(resid_out[keep]))
            mad_res = float(1.4826 * np.median(np.abs(resid_out[keep] - med_res)))
            if mad_res <= 0.0:
                break
            new_keep = np.abs(resid_out - med_res) <= 3.0 * mad_res
            if int(np.sum(new_keep)) < 6 or np.array_equal(new_keep, keep):
                break
            keep = new_keep

        if coeffs is None:
            outer_vals = raw_diff[valid_outer]
            bg_pedestal = float(np.median(outer_vals))
            diff_img = raw_diff - bg_pedestal
        else:
            bg_plane = coeffs[0] + coeffs[1] * (cc_all - c0_ref) + coeffs[2] * (rr_all - r0_ref)
            bg_pedestal = float(coeffs[0])
            diff_img = raw_diff - bg_plane

        outer_resid = diff_img[valid_outer]
        med_outer_res = float(np.median(outer_resid))
        bg_sigma = float(1.4826 * np.median(np.abs(outer_resid - med_outer_res)))
        if bg_sigma <= 0.0:
            std_outer = float(np.std(outer_resid))
            bg_sigma = std_outer if std_outer > 0.0 else 1e-6

    # Peak & 3x3 weighted centroid + integrated 3x3 SNR
    diff_clean = np.where(np.isfinite(diff_img), diff_img, -np.inf)
    peak_r, peak_c = np.unravel_index(int(np.argmax(diff_clean)), (H, W))

    r0, r1 = max(0, peak_r - 1), min(H, peak_r + 2)
    c0, c1 = max(0, peak_c - 1), min(W, peak_c + 2)
    box = diff_img[r0:r1, c0:c1]
    sub = np.maximum(np.nan_to_num(box, nan=0.0), 0.0)
    sub_sum = float(np.sum(sub))
    if sub_sum > 0.0:
        rr, cc = np.mgrid[r0:r1, c0:c1]
        cent_r = float(np.sum(rr * sub) / sub_sum)
        cent_c = float(np.sum(cc * sub) / sub_sum)
    else:
        cent_r = float(peak_r)
        cent_c = float(peak_c)

    count_finite = int(np.sum(np.isfinite(box)))
    if count_finite > 0 and np.isfinite(bg_sigma) and bg_sigma > 0.0:
        tpf_diff_snr = float(np.nansum(box) / (bg_sigma * np.sqrt(count_finite)))
    else:
        tpf_diff_snr = float("nan")

    # Target world -> pixel projection with J2000 -> sector mid-epoch PM propagation
    ra_deg = _to_float(cand.get("ra_deg", cand.get("ra")))
    dec_deg = _to_float(cand.get("dec_deg", cand.get("dec")))
    pmra = _to_float(cand.get("pmra"))
    pmdec = _to_float(cand.get("pmdec"))
    btjd_mid = float(np.nanmedian(t))
    epoch_jd_tdb = btjd_mid + 2457000.0
    ra_prop, dec_prop = _propagate_j2000_to_epoch(ra_deg, dec_deg, pmra, pmdec, epoch_jd_tdb)

    if np.isfinite(ra_prop) and np.isfinite(dec_prop):
        pix = wcs.all_world2pix([[ra_prop, dec_prop]], 0)[0]
        tgt_col, tgt_row = float(pix[0]), float(pix[1])
        tpf_offset_px = float(np.hypot(cent_c - tgt_col, cent_r - tgt_row))
    else:
        tgt_col, tgt_row = float("nan"), float("nan")
        tpf_offset_px = float("nan")

    world_diff = wcs.all_pix2world([[cent_c, cent_r]], 0)[0]
    tpf_ra_deg, tpf_dec_deg = float(world_diff[0]), float(world_diff[1])

    if np.isfinite(ra_prop) and np.isfinite(dec_prop) and np.isfinite(tpf_ra_deg) and np.isfinite(tpf_dec_deg):
        sc_tgt = SkyCoord(ra=ra_prop * u.deg, dec=dec_prop * u.deg, frame="icrs")
        sc_diff = SkyCoord(ra=tpf_ra_deg * u.deg, dec=tpf_dec_deg * u.deg, frame="icrs")
        tpf_offset_arcsec = float(sc_tgt.separation(sc_diff).arcsec)
    else:
        tpf_offset_arcsec = float("nan")

    if not np.isfinite(tpf_offset_px) or not np.isfinite(tpf_diff_snr):
        tpf_flag = "ERROR"
    elif tpf_offset_px < 0.50 and tpf_diff_snr >= 3.0:
        tpf_flag = "ON-TARGET"
    elif tpf_offset_px >= 0.50:
        tpf_flag = "NEB"
    else:
        tpf_flag = "LOW_SNR"

    return {
        "oot_img": oot_img,
        "diff_img": diff_img,
        "wcs": wcs,
        "aperture": aperture,
        "tgt_col": tgt_col,
        "tgt_row": tgt_row,
        "cent_c": cent_c,
        "cent_r": cent_r,
        "tpf_offset_px": tpf_offset_px,
        "tpf_offset_arcsec": tpf_offset_arcsec,
        "tpf_diff_snr": tpf_diff_snr,
        "tpf_ra_deg": tpf_ra_deg,
        "tpf_dec_deg": tpf_dec_deg,
        "tpf_flag": tpf_flag,
        "tpf_sector": tpf_sector,
        "n_in": n_in,
        "n_oot": n_oot,
        "bg_pedestal": bg_pedestal,
        "bg_sigma": bg_sigma,
    }


def rank_sectors_by_in_transit_count(cand: dict[str, Any]) -> list[int]:
    """Rank observed sectors by valid in-transit cadence count descending (tie-break highest sector)."""
    lc_bundle = cand.get("lc_bundle") or {}
    counts: dict[int, int] = {}

    segments = lc_bundle.get("segments")
    if isinstance(segments, list) and len(segments) > 0:
        for seg in segments:
            sec = seg.get("sector")
            if sec is None:
                continue
            sec_i = int(sec)
            t_s = np.asarray(seg.get("t", []), dtype=float)
            bad_s = np.asarray(seg.get("bad", np.zeros(len(t_s), dtype=bool)), dtype=bool)
            if len(t_s) == 0:
                counts.setdefault(sec_i, 0)
                continue
            in_tr, _ = _in_transit_and_oot_masks(t_s, cand)
            n_valid_in = int(np.sum((~bad_s) & np.isfinite(t_s) & in_tr))
            counts[sec_i] = counts.get(sec_i, 0) + n_valid_in
    elif "t" in lc_bundle and "sector_arr" in lc_bundle:
        t_all = np.asarray(lc_bundle["t"], dtype=float)
        bad_all = np.asarray(lc_bundle.get("bad", np.zeros(len(t_all), dtype=bool)), dtype=bool)
        sec_arr = np.asarray(lc_bundle["sector_arr"], dtype=int)
        in_tr, _ = _in_transit_and_oot_masks(t_all, cand)
        for sec_i in np.unique(sec_arr):
            m = (sec_arr == sec_i) & (~bad_all) & np.isfinite(t_all) & in_tr
            counts[int(sec_i)] = int(np.sum(m))

    for sec_i in _parse_sectors(cand):
        counts.setdefault(sec_i, 0)

    ranked = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    return [sec for sec, _ in ranked]


def _fetch_tesscut_with_retry(
    coord: SkyCoord,
    sector: int,
    size: int = 11,
    max_attempts: int = 3,
) -> list[fits.HDUList]:
    """Fetch TESSCut cutouts with retry/backoff and immediate sandbox-403 detection."""
    from astroquery.mast import Tesscut

    try:
        from .catalogs import SandboxNetworkBlockedError
    except ImportError:
        class SandboxNetworkBlockedError(RuntimeError):
            pass

    last_exc: Exception | None = None
    for attempt in range(max_attempts):
        try:
            hduls = Tesscut.get_cutouts(coordinates=coord, size=size, sector=int(sector))
            return hduls
        except Exception as exc:
            msg = str(exc).lower()
            if "403" in msg and "not allowed by policy" in msg:
                raise SandboxNetworkBlockedError(f"Sandbox network policy blocked Tesscut: {exc}") from exc
            last_exc = exc
            if attempt < max_attempts - 1:
                time.sleep((1.5 ** attempt) + 0.25)
    assert last_exc is not None
    raise last_exc


def run_tesscut_diff_image(
    cand: dict[str, Any],
    *,
    gaia_df: Any = None,
    out_plot_path: str | Path | None = None,
    cache_dir: str | Path | None = TESSCUT_DIR,
) -> dict[str, Any]:
    """Run TESSCut difference imaging across ranked observed sectors with optional FITS cache & plotting."""
    tic = int(cand["tic"])
    ra_deg = _to_float(cand.get("ra_deg", cand.get("ra")))
    dec_deg = _to_float(cand.get("dec_deg", cand.get("dec")))
    sectors = rank_sectors_by_in_transit_count(cand)

    if not sectors or not (np.isfinite(ra_deg) and np.isfinite(dec_deg)):
        return {
            "oot_img": None,
            "diff_img": None,
            "wcs": None,
            "aperture": None,
            "tgt_col": float("nan"),
            "tgt_row": float("nan"),
            "cent_c": float("nan"),
            "cent_r": float("nan"),
            "tpf_offset_px": float("nan"),
            "tpf_offset_arcsec": float("nan"),
            "tpf_diff_snr": float("nan"),
            "tpf_ra_deg": float("nan"),
            "tpf_dec_deg": float("nan"),
            "tpf_flag": "TESSCUT_UNAVAILABLE",
            "tpf_sector": None,
        }

    coord = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
    cache_path_dir = Path(cache_dir) if cache_dir is not None else None
    if cache_path_dir is not None:
        cache_path_dir.mkdir(parents=True, exist_ok=True)

    last_res: dict[str, Any] | None = None
    for sec in sectors:
        cache_file = (
            cache_path_dir / f"tic_{tic}_s{int(sec):04d}_size11.fits"
            if cache_path_dir is not None
            else None
        )
        hdul: fits.HDUList | None = None
        should_close = False
        try:
            if cache_file is not None and cache_file.exists() and cache_file.stat().st_size > 0:
                hdul = fits.open(cache_file)
                should_close = True
            else:
                hduls = _fetch_tesscut_with_retry(coord, sector=int(sec), size=11)
                if not hduls:
                    continue
                hdul = hduls[0]
                should_close = True
                if cache_file is not None:
                    tmp_file = cache_file.with_suffix(".fits.tmp")
                    hdul.writeto(tmp_file, overwrite=True)
                    os.replace(tmp_file, cache_file)

            res = compute_diff_image_from_hdul(hdul, cand, sector=int(sec))
            last_res = res
            if res.get("tpf_flag") != "TOO_FEW_FRAMES":
                if out_plot_path is not None and res.get("diff_img") is not None:
                    from .plotting import make_tpf_diff_plot

                    make_tpf_diff_plot(res, cand, gaia_df, out_plot_path)
                    res["tpf_plot_path"] = str(out_plot_path)
                return res
        except Exception as exc:
            # Propagate sandbox network blocks immediately
            if exc.__class__.__name__ == "SandboxNetworkBlockedError":
                raise
            last_res = {
                "oot_img": None,
                "diff_img": None,
                "wcs": None,
                "aperture": None,
                "tgt_col": float("nan"),
                "tgt_row": float("nan"),
                "cent_c": float("nan"),
                "cent_r": float("nan"),
                "tpf_offset_px": float("nan"),
                "tpf_offset_arcsec": float("nan"),
                "tpf_diff_snr": float("nan"),
                "tpf_ra_deg": float("nan"),
                "tpf_dec_deg": float("nan"),
                "tpf_flag": "TESSCUT_UNAVAILABLE",
                "tpf_sector": int(sec),
                "error": str(exc),
            }
        finally:
            if should_close and hdul is not None:
                try:
                    hdul.close()
                except Exception:
                    pass

    return last_res or {
        "oot_img": None,
        "diff_img": None,
        "wcs": None,
        "aperture": None,
        "tgt_col": float("nan"),
        "tgt_row": float("nan"),
        "cent_c": float("nan"),
        "cent_r": float("nan"),
        "tpf_offset_px": float("nan"),
        "tpf_offset_arcsec": float("nan"),
        "tpf_diff_snr": float("nan"),
        "tpf_ra_deg": float("nan"),
        "tpf_dec_deg": float("nan"),
        "tpf_flag": "TESSCUT_UNAVAILABLE",
        "tpf_sector": sectors[0],
    }
