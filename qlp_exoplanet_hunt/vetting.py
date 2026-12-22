"""Hardened 11-gate candidate vetting for TESS QLP M/K-dwarf transit candidates."""

from __future__ import annotations

import inspect
import re
from pathlib import Path
from typing import Any

from .config import configure_environment

configure_environment()

import astropy.units as u
import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
from scipy.signal import savgol_filter

from . import eb_scan as eb_guards

BAD_SIMBAD_OTYPES = {
    "EB*",
    "Algol",
    "betaLyr",
    "WUMa",
    "V*",
    "RR*",
    "Cep",
    "PulsV*",
    "Pl",
    "Planet",
    "CV*",
    "CataclyV*",
    "SB*",
    "LP*",
    "LPV*",
    "Mi*",
    "Mira",
    "AB*",
    "AGB*",
    "RG*",
    "RGB*",
    "EllipVar",
}
_BAD_SIMBAD_OTYPES_LOWER = {o.lower() for o in BAD_SIMBAD_OTYPES}


def _to_float(val: Any) -> float:
    try:
        v = float(val)
        return v if np.isfinite(v) else float("nan")
    except (TypeError, ValueError):
        return float("nan")


def _format_sectors(cand: dict[str, Any], lc_bundle: dict[str, Any]) -> str:
    raw = cand.get("sectors")
    if raw is not None and str(raw).strip():
        if isinstance(raw, (list, tuple, set)):
            return ",".join(str(int(s)) for s in sorted(set(raw)))
        return str(raw).strip()
    secs: set[int] = set()
    for seg in lc_bundle.get("segments") or []:
        if seg.get("sector") is not None:
            secs.add(int(seg["sector"]))
    if not secs and "sector_arr" in lc_bundle:
        for s in np.unique(lc_bundle["sector_arr"]):
            secs.add(int(s))
    return ",".join(str(s) for s in sorted(secs))


def _extract_lc_data(cand: dict[str, Any]) -> dict[str, Any]:
    """Build sorted stitched arrays and per-segment metadata from cand['lc_bundle']."""
    lc_bundle = cand.get("lc_bundle")
    if not isinstance(lc_bundle, dict):
        raise ValueError("cand['lc_bundle'] dict is required for vetting")

    segments = lc_bundle.get("segments") or []

    if "t" in lc_bundle and "det_flux" in lc_bundle:
        t = np.asarray(lc_bundle["t"], dtype=float)
        n = len(t)
        det_flux = np.asarray(lc_bundle["det_flux"], dtype=float)
        det_err = np.asarray(lc_bundle.get("det_err", np.full(n, np.nan)), dtype=float)
        sap_flux = np.asarray(lc_bundle.get("sap_flux", np.full(n, np.nan)), dtype=float)
        bkg = np.asarray(lc_bundle.get("bkg", np.full(n, np.nan)), dtype=float)
        sap_x = np.asarray(lc_bundle.get("sap_x", np.full(n, np.nan)), dtype=float)
        sap_y = np.asarray(lc_bundle.get("sap_y", np.full(n, np.nan)), dtype=float)
        bad = np.asarray(lc_bundle.get("bad", np.zeros(n, dtype=bool)), dtype=bool)
        sector_arr = (
            np.asarray(lc_bundle["sector_arr"], dtype=int)
            if "sector_arr" in lc_bundle
            else np.zeros(n, dtype=int)
        )
        edge_arr = (
            np.asarray(lc_bundle["edge_dist_hr"], dtype=float)
            if isinstance(lc_bundle.get("edge_dist_hr"), (np.ndarray, list, tuple))
            and len(lc_bundle["edge_dist_hr"]) == n
            else None
        )
        gap_arr = (
            np.asarray(lc_bundle["min_gap_dist_hr"], dtype=float)
            if isinstance(lc_bundle.get("min_gap_dist_hr"), (np.ndarray, list, tuple))
            and len(lc_bundle["min_gap_dist_hr"]) == n
            else None
        )
        order = np.argsort(t)
        return {
            "t": t[order],
            "det_flux": det_flux[order],
            "det_err": det_err[order],
            "sap_flux": sap_flux[order],
            "bkg": bkg[order],
            "sap_x": sap_x[order],
            "sap_y": sap_y[order],
            "bad": bad[order],
            "sector_arr": sector_arr[order],
            "edge_arr": edge_arr[order] if edge_arr is not None else None,
            "gap_arr": gap_arr[order] if gap_arr is not None else None,
            "segments": segments,
            "cadence_days": _to_float(lc_bundle.get("cadence_days")),
        }

    if not segments:
        raise ValueError("lc_bundle has neither stitched arrays nor segments")

    t_l, det_l, err_l, sap_l, bkg_l, sx_l, sy_l, bad_l, sec_l = (
        [], [], [], [], [], [], [], [], []
    )
    edge_l, gap_l = [], []
    all_have_edge = True
    all_have_gap = True

    for seg in segments:
        ts = np.asarray(seg["t"], dtype=float)
        n = len(ts)
        t_l.append(ts)
        det_l.append(np.asarray(seg["det_flux"], dtype=float))
        err_l.append(np.asarray(seg.get("det_err", np.full(n, np.nan)), dtype=float))
        sap_l.append(np.asarray(seg.get("sap_flux", np.full(n, np.nan)), dtype=float))
        bkg_l.append(np.asarray(seg.get("bkg", np.full(n, np.nan)), dtype=float))
        sx_l.append(np.asarray(seg.get("sap_x", np.full(n, np.nan)), dtype=float))
        sy_l.append(np.asarray(seg.get("sap_y", np.full(n, np.nan)), dtype=float))
        bad_l.append(np.asarray(seg.get("bad", np.zeros(n, dtype=bool)), dtype=bool))
        sec_val = int(seg.get("sector", 0))
        sec_l.append(np.full(n, sec_val, dtype=int))

        e_val = seg.get("edge_dist_hr")
        if isinstance(e_val, (np.ndarray, list, tuple)) and len(e_val) == n:
            edge_l.append(np.asarray(e_val, dtype=float))
        else:
            all_have_edge = False

        g_val = seg.get("min_gap_dist_hr")
        if isinstance(g_val, (np.ndarray, list, tuple)) and len(g_val) == n:
            gap_l.append(np.asarray(g_val, dtype=float))
        else:
            all_have_gap = False

    t = np.concatenate(t_l)
    order = np.argsort(t)
    return {
        "t": t[order],
        "det_flux": np.concatenate(det_l)[order],
        "det_err": np.concatenate(err_l)[order],
        "sap_flux": np.concatenate(sap_l)[order],
        "bkg": np.concatenate(bkg_l)[order],
        "sap_x": np.concatenate(sx_l)[order],
        "sap_y": np.concatenate(sy_l)[order],
        "bad": np.concatenate(bad_l)[order],
        "sector_arr": np.concatenate(sec_l)[order],
        "edge_arr": np.concatenate(edge_l)[order] if all_have_edge and edge_l else None,
        "gap_arr": np.concatenate(gap_l)[order] if all_have_gap and gap_l else None,
        "segments": segments,
        "cadence_days": _to_float(segments[0].get("cadence_days")),
    }


def _compute_edge_and_gap_distances(
    t: np.ndarray,
    in_tr: np.ndarray,
    dt_rel: np.ndarray,
    t0: float,
    p_d: float,
    dur_d: float,
    is_multi: bool,
    lc_data: dict[str, Any],
    cand: dict[str, Any],
) -> tuple[float, float]:
    """Compute minimum edge_dist_hr and min_gap_dist_hr across observed transit(s)."""
    edge_arr = lc_data.get("edge_arr")
    gap_arr = lc_data.get("gap_arr")

    edge_dist_hr = float("nan")
    min_gap_dist_hr = float("nan")

    if edge_arr is not None and np.any(in_tr):
        fin = in_tr & np.isfinite(edge_arr)
        if np.any(fin):
            edge_dist_hr = float(np.min(edge_arr[fin]))
    if gap_arr is not None and np.any(in_tr):
        fin = in_tr & np.isfinite(gap_arr)
        if np.any(fin):
            min_gap_dist_hr = float(np.min(gap_arr[fin]))

    if np.isfinite(edge_dist_hr) and np.isfinite(min_gap_dist_hr):
        return edge_dist_hr, min_gap_dist_hr

    # Fallback: compute from segment boundaries & >0.04d internal gaps
    segments = lc_data.get("segments") or []
    seg_time_arrays: list[np.ndarray] = []
    if segments:
        for seg in segments:
            ts = np.asarray(seg["t"], dtype=float)
            ts = ts[np.isfinite(ts)]
            if len(ts) > 0:
                seg_time_arrays.append(np.sort(ts))
    else:
        ts = t[np.isfinite(t)]
        if len(ts) > 0:
            seg_time_arrays.append(np.sort(ts))

    if is_multi and np.isfinite(t0) and np.isfinite(p_d) and p_d > 0 and np.any(in_tr):
        cycles = np.unique(np.round((t[in_tr] - t0) / p_d).astype(int))
        transit_times = [float(t0 + k * p_d) for k in cycles]
    elif np.isfinite(t0):
        transit_times = [float(t0)]
    else:
        transit_times = []

    edge_vals: list[float] = []
    gap_vals: list[float] = []
    for ts in seg_time_arrays:
        dt_s = np.diff(ts)
        gap_idx = np.where(dt_s > 0.04)[0]
        gap_times = np.concatenate([ts[gap_idx], ts[gap_idx + 1]]) if len(gap_idx) > 0 else np.array([])
        for bt in transit_times:
            if ts[0] - 0.5 * dur_d <= bt <= ts[-1] + 0.5 * dur_d:
                edge_vals.append(min(bt - float(ts[0]), float(ts[-1]) - bt) * 24.0)
                if len(gap_times) > 0:
                    gap_vals.append(float(np.min(np.abs(gap_times - bt))) * 24.0)
                else:
                    gap_vals.append(999.0)

    if not np.isfinite(edge_dist_hr):
        if edge_vals:
            edge_dist_hr = float(min(edge_vals))
        else:
            edge_dist_hr = _to_float(cand.get("edge_dist_hr"))
    if not np.isfinite(min_gap_dist_hr):
        if gap_vals:
            min_gap_dist_hr = float(min(gap_vals))
        else:
            min_gap_dist_hr = _to_float(cand.get("min_gap_dist_hr"))

    return edge_dist_hr, min_gap_dist_hr


def _call_gaia_fn(
    gaia_fn: Any,
    sess: Any,
    ra_deg: float,
    dec_deg: float,
    pmra: float,
    pmdec: float,
    gaia_id: Any,
) -> tuple[dict[str, Any], pd.DataFrame]:
    """Invoke gaia_fn adaptively to support both catalogs.query_gaia_dr3 and test mocks."""
    sig = inspect.signature(gaia_fn)
    params = sig.parameters
    accepts_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
    kwargs: dict[str, Any] = {}
    if accepts_kw or "pmra_mas_yr" in params:
        kwargs["pmra_mas_yr"] = pmra if np.isfinite(pmra) else None
    if accepts_kw or "pmdec_mas_yr" in params:
        kwargs["pmdec_mas_yr"] = pmdec if np.isfinite(pmdec) else None
    if accepts_kw or "tic_gaia_id" in params:
        kwargs["tic_gaia_id"] = gaia_id
    res = gaia_fn(sess, ra_deg, dec_deg, **kwargs)
    if isinstance(res, tuple) and len(res) == 2:
        info, df = res
        return (info if isinstance(info, dict) else {}), (df if isinstance(df, pd.DataFrame) else pd.DataFrame())
    if isinstance(res, dict):
        return res, pd.DataFrame()
    return {}, pd.DataFrame()


def _call_tpf_runner(
    tpf_runner: Any,
    cand_copy: dict[str, Any],
    gaia_df: pd.DataFrame,
    out_plot_path: Path | None,
) -> dict[str, Any]:
    """Invoke tpf_runner adaptively to support both run_tesscut_diff_image and test mocks."""
    sig = inspect.signature(tpf_runner)
    params = sig.parameters
    accepts_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
    kwargs: dict[str, Any] = {}
    if accepts_kw or "gaia_df" in params:
        kwargs["gaia_df"] = gaia_df
    if (accepts_kw or "out_plot_path" in params) and out_plot_path is not None:
        kwargs["out_plot_path"] = out_plot_path
    res = tpf_runner(cand_copy, **kwargs)
    return res if isinstance(res, dict) else {}


def _extract_gaia_neighbors(
    gaia_info: dict[str, Any],
    gaia_df: pd.DataFrame,
    gaia_source_id: str,
    gaia_gmag: float,
) -> tuple[int, int, str, bool]:
    """Extract neighbor counts (<21\", <42\"), worst neighbor string, and <21\" dG<2.5 flag."""
    nb_21 = gaia_info.get("gaia_bright_nb_21arcsec")
    nb_42 = gaia_info.get("gaia_bright_nb_42arcsec")
    worst_nb = gaia_info.get("gaia_worst_nb")
    has_bright_21_dg25 = False

    if gaia_df is not None and not gaia_df.empty and "sep_arcsec" in gaia_df.columns:
        df = gaia_df.copy()
        if gaia_source_id and "source_id" in df.columns:
            df = df[df["source_id"].astype(str) != str(gaia_source_id)]
        elif len(df) > 0:
            # Exclude closest star within 3" if source_id unavailable
            min_sep = float(np.nanmin(df["sep_arcsec"]))
            if np.isfinite(min_sep) and min_sep < 3.0:
                idx_prim = df["sep_arcsec"].idxmin()
                df = df.drop(index=[idx_prim])

        if not df.empty:
            if "dG" not in df.columns and "phot_g_mean_mag" in df.columns and np.isfinite(gaia_gmag):
                df["dG"] = pd.to_numeric(df["phot_g_mean_mag"], errors="coerce") - gaia_gmag
            if "dG" in df.columns:
                sep = pd.to_numeric(df["sep_arcsec"], errors="coerce")
                dg = pd.to_numeric(df["dG"], errors="coerce")
                m21 = (sep < 21.0) & (dg < 2.5)
                m42 = (sep <= 42.0) & (dg < 4.0)
                has_bright_21_dg25 = bool(np.any(m21))
                if nb_21 is None:
                    nb_21 = int(np.sum(m21))
                if nb_42 is None:
                    nb_42 = int(np.sum(m42))
                if worst_nb is None:
                    bright = df[m42 | m21]
                    if not bright.empty:
                        w = bright.sort_values("dG").iloc[0]
                        worst_nb = f"sep={float(w['sep_arcsec']):.1f}\", dG={float(w['dG']):+.2f}"
                    else:
                        closest = df.sort_values("sep_arcsec").iloc[0]
                        c_dg = _to_float(closest.get("dG"))
                        worst_nb = (
                            f"faintest sep={float(closest['sep_arcsec']):.1f}\", dG={c_dg:+.2f}"
                            if np.isfinite(c_dg)
                            else f"sep={float(closest['sep_arcsec']):.1f}\""
                        )
    if nb_21 is None:
        nb_21 = 0
    if nb_42 is None:
        nb_42 = 0
    if not has_bright_21_dg25 and int(nb_21) > 0:
        has_bright_21_dg25 = True
    if worst_nb is None:
        worst_nb = "NONE"

    return int(nb_21), int(nb_42), str(worst_nb), has_bright_21_dg25


def _is_exofop_clean(status_str: str) -> bool:
    if not status_str:
        return False
    has_toi0 = bool(re.search(r"\bTOI=0\b", status_str))
    has_ctoi0 = bool(re.search(r"\bcTOI=0\b", status_str))
    has_toi1 = bool(re.search(r"\bTOI=[1-9]", status_str))
    has_ctoi1 = bool(re.search(r"\bcTOI=[1-9]", status_str))
    return has_toi0 and has_ctoi0 and (not has_toi1) and (not has_ctoi1)


def _append_reason(reasons: list[str], code: str) -> None:
    if code not in reasons:
        reasons.append(code)


def vet_candidate(
    cand: dict[str, Any],
    *,
    sess: Any = None,
    tpf_runner: Any = None,
    simbad_fn: Any = None,
    gaia_fn: Any = None,
    exofop_page_fn: Any = None,
    known_exofop_tics: set[int] | None = None,
    tpf_plot_dir: str | Path | None = None,
    force_all_checks: bool = False,
) -> dict[str, Any]:
    """Compute Gates 1-8 metrics from lc_bundle and evaluate all 11 fail-closed vetting gates."""
    from . import catalogs, tpf_diff

    if simbad_fn is None:
        simbad_fn = catalogs.query_simbad_harvard
    if gaia_fn is None:
        gaia_fn = catalogs.query_gaia_dr3
    if exofop_page_fn is None:
        exofop_page_fn = catalogs.query_exofop_target_page
    if tpf_runner is None:
        tpf_runner = tpf_diff.run_tesscut_diff_image

    lc_data = _extract_lc_data(cand)
    lc_bundle = cand["lc_bundle"]

    tic = int(cand.get("tic", lc_bundle.get("tic")))
    ra_deg = _to_float(cand.get("ra_deg", cand.get("ra", lc_bundle.get("ra_deg", lc_bundle.get("ra")))))
    dec_deg = _to_float(cand.get("dec_deg", cand.get("dec", lc_bundle.get("dec_deg", lc_bundle.get("dec")))))
    tmag = _to_float(cand.get("tmag", lc_bundle.get("tmag")))
    teff = _to_float(cand.get("teff", lc_bundle.get("teff")))
    radius_rsun = _to_float(cand.get("radius_rsun", lc_bundle.get("radius_rsun")))
    pmra = _to_float(cand.get("pmra", lc_bundle.get("pmra")))
    pmdec = _to_float(cand.get("pmdec", lc_bundle.get("pmdec")))
    tic_gaia_id = cand.get("gaia_id", lc_bundle.get("gaia_id"))

    sectors_str = _format_sectors(cand, lc_bundle)
    n_sectors = len([s for s in sectors_str.split(",") if s.strip()])

    ttype = str(cand.get("transit_type", "SINGLE-TRANSIT"))
    p_d = _to_float(cand.get("period_d"))
    t0 = _to_float(cand.get("epoch_btjd"))
    dur_hr = _to_float(cand.get("duration_hr"))
    dur_d = dur_hr / 24.0 if np.isfinite(dur_hr) and dur_hr > 0 else float("nan")
    bls_sde = _to_float(cand.get("bls_sde"))
    if ttype == "SINGLE-TRANSIT":
        p_d = float("nan")
        bls_sde = float("nan")

    is_multi = (ttype != "SINGLE-TRANSIT") and np.isfinite(p_d) and p_d > 0

    t = lc_data["t"]
    det_flux = lc_data["det_flux"]
    sap_flux = lc_data["sap_flux"]
    bkg = lc_data["bkg"]
    sap_x = lc_data["sap_x"]
    sap_y = lc_data["sap_y"]
    bad = lc_data["bad"]

    if np.isfinite(t0) and np.isfinite(dur_d) and dur_d > 0:
        if is_multi:
            dt_rel = ((t - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
            cycle = np.round((t - t0) / p_d).astype(int)
        else:
            dt_rel = t - t0
            cycle = np.zeros(len(t), dtype=int)
        in_tr = (~bad) & np.isfinite(det_flux) & (np.abs(dt_rel) <= 0.45 * dur_d)
        oot = (~bad) & np.isfinite(det_flux) & (np.abs(dt_rel) > 1.2 * dur_d) & (np.abs(dt_rel) <= max(0.8, 3.5 * dur_d))
        if int(np.sum(oot)) < 20:
            oot = (~bad) & np.isfinite(det_flux) & (np.abs(dt_rel) > 1.2 * dur_d)
    else:
        dt_rel = np.full(len(t), np.nan)
        cycle = np.zeros(len(t), dtype=int)
        in_tr = np.zeros(len(t), dtype=bool)
        oot = np.zeros(len(t), dtype=bool)

    n_in = int(np.sum(in_tr))
    n_oot = int(np.sum(oot))
    if is_multi:
        n_transits = int(len(np.unique(cycle[in_tr]))) if n_in > 0 else 0
    else:
        n_transits = 1 if n_in > 0 else 0

    # Global OOT scatter
    valid_global = (~bad) & np.isfinite(det_flux)
    if np.sum(valid_global) >= 5:
        g_med = float(np.median(det_flux[valid_global]))
        oot_sigma_global = float(1.4826 * np.median(np.abs(det_flux[valid_global] - g_med)))
    else:
        oot_sigma_global = float("nan")

    # Depth, error, SNR, Rp
    if n_in >= 3 and n_oot >= 10:
        oot_med = float(np.median(det_flux[oot]))
        oot_sigma = float(1.4826 * np.median(np.abs(det_flux[oot] - oot_med)))
        if not (np.isfinite(oot_sigma) and oot_sigma > 0):
            oot_sigma = oot_sigma_global
        depth = float(oot_med - np.mean(det_flux[in_tr]))
        depth_ppm = depth * 1e6
        depth_err = float(oot_sigma / np.sqrt(n_in)) if (np.isfinite(oot_sigma) and oot_sigma > 0) else float("nan")
        depth_err_ppm = depth_err * 1e6 if np.isfinite(depth_err) else float("nan")
        snr = float(depth / depth_err) if (np.isfinite(depth_err) and depth_err > 0) else float("nan")
        rp_rearth = (
            float(radius_rsun * np.sqrt(max(depth, 0.0)) * 109.076)
            if (np.isfinite(radius_rsun) and depth >= 0)
            else float("nan")
        )
    else:
        oot_med = 1.0
        oot_sigma = oot_sigma_global
        depth = float("nan")
        depth_ppm = float("nan")
        depth_err_ppm = float("nan")
        snr = float("nan")
        rp_rearth = float("nan")

    oot_sigma_ppm = (oot_sigma_global * 1e6) if np.isfinite(oot_sigma_global) else float("nan")

    # Gate 3: SAP confirmation
    in_sap = (~bad) & np.isfinite(sap_flux) & (np.abs(dt_rel) <= 0.45 * dur_d) if np.isfinite(dur_d) else np.zeros(len(t), dtype=bool)
    oot_sap = (~bad) & np.isfinite(sap_flux) & (np.abs(dt_rel) > 1.2 * dur_d) & (np.abs(dt_rel) <= max(0.8, 3.5 * dur_d)) if np.isfinite(dur_d) else np.zeros(len(t), dtype=bool)
    if int(np.sum(oot_sap)) < 20 and np.isfinite(dur_d):
        oot_sap = (~bad) & np.isfinite(sap_flux) & (np.abs(dt_rel) > 1.2 * dur_d)
    if int(np.sum(in_sap)) >= 3 and int(np.sum(oot_sap)) >= 10 and np.isfinite(depth) and depth > 0:
        sap_med = float(np.median(sap_flux[oot_sap]))
        sap_sig = float(1.4826 * np.median(np.abs(sap_flux[oot_sap] - sap_med)))
        sap_depth = float(sap_med - np.mean(sap_flux[in_sap]))
        sap_depth_ppm = sap_depth * 1e6
        sap_err = sap_sig / np.sqrt(int(np.sum(in_sap))) if sap_sig > 0 else float("nan")
        sap_depth_sig = float(sap_depth / sap_err) if (np.isfinite(sap_err) and sap_err > 0) else float("nan")
        sap_det_ratio = float(sap_depth / depth)
    else:
        sap_depth_ppm = float("nan")
        sap_depth_sig = float("nan")
        sap_det_ratio = float("nan")

    # Gate 4: Background (smooth ~2.0d orbital Earthshine trend removed per segment), OOT step, upward spikes / pulsator
    def _compute_bkg_residuals() -> np.ndarray:
        segments = lc_data.get("segments") or []
        if segments:
            groups = []
            for seg in segments:
                ts = np.asarray(seg["t"], dtype=float)
                bkgs = np.asarray(seg.get("bkg", np.full(len(ts), np.nan)), dtype=float)
                bs = np.asarray(seg.get("bad", np.zeros(len(ts), dtype=bool)), dtype=bool)
                cad_s = _to_float(seg.get("cadence_days"))
                groups.append((ts, bkgs, bs, cad_s))
        else:
            sec_arr = lc_data.get("sector_arr")
            unique_secs = np.unique(sec_arr) if sec_arr is not None and len(sec_arr) == len(t) else np.array([0])
            if len(unique_secs) > 1:
                groups = [
                    (t[sec_arr == sv], bkg[sec_arr == sv], bad[sec_arr == sv], _to_float(lc_data.get("cadence_days")))
                    for sv in unique_secs
                ]
            else:
                groups = [(t, bkg, bad, _to_float(lc_data.get("cadence_days")))]

        resid_parts: list[tuple[np.ndarray, np.ndarray]] = []
        for ts, bkgs, bs, cad_s in groups:
            if len(ts) == 0:
                continue
            if np.any(np.diff(ts) < 0):
                ord_s = np.argsort(ts)
                ts, bkgs, bs = ts[ord_s], bkgs[ord_s], bs[ord_s]

            bkg_res = np.full(len(ts), np.nan, dtype=float)
            fin = np.isfinite(ts) & np.isfinite(bkgs)
            in_span = fin & (~bs)
            if np.any(in_span):
                if np.isfinite(t0) and np.isfinite(dur_d) and dur_d > 0:
                    dt_rel_s = ((ts - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d if is_multi else (ts - t0)
                    in_tr_seg = np.abs(dt_rel_s) <= 0.65 * dur_d
                else:
                    in_tr_seg = np.zeros(len(ts), dtype=bool)

                oot_fit = in_span & (~in_tr_seg)
                n_oot_fit = int(np.sum(oot_fit))
                t_sub = ts[in_span]
                b_sub = bkgs[in_span]
                n_sub = len(t_sub)
                span_s = float(t_sub[-1] - t_sub[0]) if n_sub >= 2 else 0.0

                if not (np.isfinite(cad_s) and cad_s > 0):
                    dt_pos = np.diff(t_sub)
                    dt_pos = dt_pos[(dt_pos > 0.0) & (dt_pos < 0.04)]
                    cad_s = float(np.median(dt_pos)) if len(dt_pos) > 0 else 0.002315

                max_win = (n_sub - 1) | 1
                if max_win >= n_sub:
                    max_win = max(5, (n_sub - 2) | 1)
                win = min(max_win, max(21, int(round(2.0 / cad_s)) | 1))

                if n_oot_fit >= 20 and span_s >= 3.0 and win >= 7 and n_sub > win:
                    oot_in_sub = ~in_tr_seg[in_span]
                    interp1 = np.interp(t_sub, t_sub[oot_in_sub], b_sub[oot_in_sub])
                    trend1 = savgol_filter(interp1, window_length=win, polyorder=2)
                    res1 = b_sub[oot_in_sub] - trend1[oot_in_sub]
                    med1 = float(np.median(res1))
                    mad1 = float(1.4826 * np.median(np.abs(res1 - med1)))
                    if mad1 > 0.0:
                        clean_in_oot = np.abs(res1 - med1) <= 3.5 * mad1
                        if int(np.sum(clean_in_oot)) >= 15:
                            t_clean_oot = t_sub[oot_in_sub][clean_in_oot]
                            b_clean_oot = b_sub[oot_in_sub][clean_in_oot]
                            interp2 = np.interp(t_sub, t_clean_oot, b_clean_oot)
                            trend2 = savgol_filter(interp2, window_length=win, polyorder=2)
                        else:
                            trend2 = trend1
                    else:
                        trend2 = trend1
                    bkg_res[in_span] = b_sub - trend2
                elif n_oot_fit >= 1:
                    bkg_res[in_span] = b_sub - float(np.median(bkgs[oot_fit]))
                else:
                    bkg_res[in_span] = b_sub - float(np.median(b_sub))

            resid_parts.append((ts, bkg_res))

        if not resid_parts:
            return np.full(len(t), np.nan, dtype=float)
        ts_all = np.concatenate([p[0] for p in resid_parts])
        res_all = np.concatenate([p[1] for p in resid_parts])
        if len(ts_all) == len(t):
            ord_all = np.argsort(ts_all)
            return res_all[ord_all]
        return np.interp(t, ts_all[np.argsort(ts_all)], res_all[np.argsort(ts_all)])

    bkg_resid = _compute_bkg_residuals()
    in_bkg = (~bad) & np.isfinite(bkg_resid) & (np.abs(dt_rel) <= 0.45 * dur_d) if np.isfinite(dur_d) else np.zeros(len(t), dtype=bool)
    oot_bkg = (~bad) & np.isfinite(bkg_resid) & (np.abs(dt_rel) > 1.2 * dur_d) & (np.abs(dt_rel) <= max(0.8, 3.5 * dur_d)) if np.isfinite(dur_d) else np.zeros(len(t), dtype=bool)
    if int(np.sum(oot_bkg)) < 20 and np.isfinite(dur_d):
        oot_bkg = (~bad) & np.isfinite(bkg_resid) & (np.abs(dt_rel) > 1.2 * dur_d)
    if int(np.sum(in_bkg)) >= 3 and int(np.sum(oot_bkg)) >= 10:
        bkg_med = float(np.median(bkg_resid[oot_bkg]))
        bkg_mad = float(1.4826 * np.median(np.abs(bkg_resid[oot_bkg] - bkg_med)))
        bkg_shift = float(np.mean(bkg_resid[in_bkg]) - bkg_med)
        peak_dev = float(np.max(np.abs(bkg_resid[in_bkg] - bkg_med)))
        if bkg_mad > 0:
            bkg_sig = float(bkg_shift / (bkg_mad / np.sqrt(int(np.sum(in_bkg)))))
            bkg_peak_sig = float(peak_dev / bkg_mad)
        elif bkg_shift == 0.0 and peak_dev == 0.0:
            bkg_sig = 0.0
            bkg_peak_sig = 0.0
        else:
            bkg_sig = float("nan")
            bkg_peak_sig = float("nan")
    else:
        bkg_shift = float("nan")
        bkg_sig = float("nan")
        bkg_peak_sig = float("nan")

    oot_left = oot & (dt_rel < -1.2 * dur_d) if np.isfinite(dur_d) else np.zeros(len(t), dtype=bool)
    oot_right = oot & (dt_rel > 1.2 * dur_d) if np.isfinite(dur_d) else np.zeros(len(t), dtype=bool)
    if int(np.sum(oot_left)) >= 3 and int(np.sum(oot_right)) >= 3:
        oot_step = float(np.median(det_flux[oot_right]) - np.median(det_flux[oot_left]))
        oot_step_ppm = oot_step * 1e6
        oot_step_ratio = float(abs(oot_step) / depth) if (np.isfinite(depth) and depth > 0) else float("nan")
    else:
        oot_step_ppm = float("nan")
        oot_step_ratio = float("nan")

    # Box-convolved depth series per segment (gap-split, brief-flare suppressed, per-segment cadence_days)
    def _compute_upward_metrics() -> tuple[float, float, float, float]:
        if not (np.isfinite(dur_d) and dur_d > 0 and np.isfinite(t0)):
            return float("nan"), float("nan"), float("nan"), float("nan")

        seg_groups: list[tuple[np.ndarray, np.ndarray, np.ndarray, float]] = []
        segments = lc_data.get("segments") or []
        if segments:
            for seg in segments:
                ts = np.asarray(seg["t"], dtype=float)
                fs = np.asarray(seg["det_flux"], dtype=float)
                bs = np.asarray(seg.get("bad", np.zeros(len(ts), dtype=bool)), dtype=bool)
                cad_s = _to_float(seg.get("cadence_days"))
                seg_groups.append((ts, fs, bs, cad_s))
        else:
            sec_arr = lc_data.get("sector_arr")
            unique_secs = np.unique(sec_arr) if sec_arr is not None and len(sec_arr) == len(t) else np.array([0])
            if len(unique_secs) > 1:
                for sec_val in unique_secs:
                    m = sec_arr == sec_val
                    seg_groups.append((t[m], det_flux[m], bad[m], _to_float(lc_data.get("cadence_days"))))
            else:
                seg_groups.append((t, det_flux, bad, _to_float(lc_data.get("cadence_days"))))

        near_win = min(0.65, 0.5 * p_d) if is_multi else 0.65
        near_up_vals: list[np.ndarray] = []
        near_bin_sigmas: list[tuple[int, float]] = []
        all_up_per_seg: list[tuple[bool, np.ndarray, float]] = []

        # Collect flare-suppressed phase points for multi-transit phase-folded evaluation
        phase_t_rel_list: list[np.ndarray] = []
        phase_f_list: list[np.ndarray] = []
        phase_sig_weights: list[tuple[int, float]] = []

        for ts, fs, bs, cad_s in seg_groups:
            if len(ts) < 5:
                continue
            if np.any(np.diff(ts) < 0):
                ord_s = np.argsort(ts)
                ts, fs, bs = ts[ord_s], fs[ord_s], bs[ord_s]
            valid_s = (~bs) & np.isfinite(ts) & np.isfinite(fs)
            n_val = int(np.sum(valid_s))
            if n_val < 5:
                continue

            t_ok = ts[valid_s]
            f_ok = fs[valid_s].copy()
            if not (np.isfinite(cad_s) and cad_s > 0):
                dt_pos = np.diff(t_ok)
                dt_pos = dt_pos[(dt_pos > 0.0) & (dt_pos < 0.04)]
                cad_s = float(np.median(dt_pos)) if len(dt_pos) > 0 else 0.002315

            n_pts_s = max(5, min(n_val, int(round(dur_d / cad_s))))
            med_s = float(np.median(f_ok))
            sig_s = float(1.4826 * np.median(np.abs(f_ok - med_s)))

            dt_ok = np.diff(t_ok)
            cont_diff = np.diff(f_ok)[dt_ok < 0.04]
            if len(cont_diff) >= 10:
                sig_diff = float(1.4826 * np.median(np.abs(cont_diff - np.median(cont_diff))) / np.sqrt(2.0))
                sig_white_s = min(sig_s, sig_diff) if sig_diff > 0.0 else sig_s
            else:
                sig_white_s = sig_s
            bin_sigma_s = float(sig_white_s / np.sqrt(n_pts_s)) if sig_white_s > 0.0 else 0.0

            # Split at data gaps (> 0.04 d) so convolution never bridges across masked gaps
            gap_splits = np.where(dt_ok > 0.04)[0] + 1
            t_chunks = np.split(t_ok, gap_splits)
            f_chunks = np.split(f_ok, gap_splits)

            seg_up_chunks: list[np.ndarray] = []
            seg_has_in_tr = False
            min_flare_run = max(4, int(0.45 * n_pts_s))

            for t_ch, f_ch in zip(t_chunks, f_chunks):
                if len(t_ch) < 5:
                    continue
                f_ch_clean = f_ch.copy()
                # Suppress isolated brief flares / single-cadence CR spikes (< 0.45 * dur_d)
                if sig_s > 0.0:
                    flare_m = f_ch_clean > (med_s + 4.0 * sig_s)
                    if np.any(flare_m):
                        padded = np.concatenate([[False], flare_m, [False]])
                        starts = np.where(padded[1:] & ~padded[:-1])[0]
                        ends = np.where(~padded[1:] & padded[:-1])[0]
                        for st, en in zip(starts, ends):
                            if (en - st) < min_flare_run:
                                f_ch_clean[st:en] = med_s

                n_eff = min(len(f_ch_clean), n_pts_s)
                ds_ch = np.convolve(1.0 - f_ch_clean, np.ones(n_eff, dtype=float) / float(n_eff), mode="same")
                up_ch = -ds_ch
                seg_up_chunks.append(up_ch)

                dt_rel_ch = ((t_ch - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d if is_multi else (t_ch - t0)
                if np.any(np.abs(dt_rel_ch) <= 0.45 * dur_d):
                    seg_has_in_tr = True
                near_ch = np.abs(dt_rel_ch) <= near_win
                if np.any(near_ch):
                    near_up_vals.append(up_ch[near_ch])
                    near_bin_sigmas.append((int(np.sum(near_ch)), bin_sigma_s))
                    if is_multi and n_transits >= 2:
                        phase_t_rel_list.append(dt_rel_ch[near_ch])
                        phase_f_list.append(f_ch_clean[near_ch])
                        phase_sig_weights.append((int(np.sum(near_ch)), sig_white_s))

            if seg_up_chunks:
                all_up_per_seg.append((seg_has_in_tr, np.concatenate(seg_up_chunks), bin_sigma_s))

        if not all_up_per_seg:
            return float("nan"), float("nan"), float("nan"), float("nan")

        if not is_multi:
            in_tr_segs = [(up_s, bs) for has_tr, up_s, bs in all_up_per_seg if has_tr]
            pool = in_tr_segs if in_tr_segs else [(up_s, bs) for _, up_s, bs in all_up_per_seg]
        else:
            pool = [(up_s, bs) for _, up_s, bs in all_up_per_seg]

        p995_up = float(np.percentile(np.concatenate([u for u, _ in pool]), 99.5))
        seg_weights = [len(u) for u, _ in pool]
        seg_bin_sigma = float(np.sqrt(np.average([bs ** 2 for _, bs in pool], weights=seg_weights)))

        if is_multi and n_transits >= 2 and phase_t_rel_list:
            ph_dt = np.concatenate(phase_t_rel_list)
            ph_f = np.concatenate(phase_f_list)
            ord_ph = np.argsort(ph_dt)
            ph_dt = ph_dt[ord_ph]
            ph_f = ph_f[ord_ph]

            lo_idx = np.searchsorted(ph_dt, ph_dt - 0.5 * dur_d, side="left")
            hi_idx = np.searchsorted(ph_dt, ph_dt + 0.5 * dur_d, side="right")
            cnts = hi_idx - lo_idx
            min_cnt = max(5 if len(ph_dt) >= 10 else 3, int(round(0.5 * n_transits)))
            interior = np.abs(ph_dt) <= max(0.15 * dur_d, near_win - 0.45 * dur_d)
            valid_box = interior & (cnts >= min_cnt)
            if not np.any(valid_box):
                valid_box = cnts >= min_cnt
            if not np.any(valid_box):
                valid_box = cnts >= max(3, int(round(0.5 * n_transits)))
            if np.any(valid_box):
                pref = np.concatenate([[0.0], np.cumsum(1.0 - ph_f)])
                box_up = np.full(len(ph_dt), -np.inf, dtype=float)
                box_up[valid_box] = -(pref[hi_idx[valid_box]] - pref[lo_idx[valid_box]]) / cnts[valid_box]
                sig_w_eff = float(
                    np.sqrt(np.average([sw ** 2 for _, sw in phase_sig_weights], weights=[w for w, _ in phase_sig_weights]))
                )
                if np.isfinite(sig_w_eff) and sig_w_eff > 0.0:
                    box_snr = np.full(len(ph_dt), -np.inf, dtype=float)
                    box_snr[valid_box] = box_up[valid_box] / (sig_w_eff / np.sqrt(cnts[valid_box]))
                    best_i = int(np.argmax(box_snr))
                else:
                    best_i = int(np.argmax(box_up))
                max_up = float(box_up[best_i])
                near_bin_sigma = float(sig_w_eff / np.sqrt(max(int(cnts[best_i]), 1)))
            else:
                max_up = float(np.max(np.concatenate(near_up_vals))) if near_up_vals else float("nan")
                near_bin_sigma = (
                    float(np.sqrt(np.average([b ** 2 for _, b in near_bin_sigmas], weights=[n for n, _ in near_bin_sigmas])))
                    if near_bin_sigmas
                    else seg_bin_sigma
                )
        else:
            max_up = float(np.max(np.concatenate(near_up_vals))) if near_up_vals else float("nan")
            near_bin_sigma = (
                float(np.sqrt(np.average([b ** 2 for _, b in near_bin_sigmas], weights=[n for n, _ in near_bin_sigmas])))
                if near_bin_sigmas
                else seg_bin_sigma
            )

        return max_up, p995_up, near_bin_sigma, seg_bin_sigma

    max_up_binned, p995_up_binned, near_bin_sigma, seg_bin_sigma = _compute_upward_metrics()

    # Edge and gap distances
    edge_dist_hr, min_gap_dist_hr = _compute_edge_and_gap_distances(
        t, in_tr, dt_rel, t0, p_d, dur_d if np.isfinite(dur_d) else 0.1, is_multi, lc_data, cand
    )

    # Gate 5: Morphology (v_ratio & sym_ratio)
    if n_in >= 3 and np.isfinite(depth) and depth > 0 and np.isfinite(dur_d):
        in_center = (~bad) & np.isfinite(det_flux) & (np.abs(dt_rel) <= 0.15 * dur_d)
        d_center = float(oot_med - np.mean(det_flux[in_center])) if int(np.sum(in_center)) >= 2 else depth
        v_ratio = float(d_center / depth)

        in_left = (~bad) & np.isfinite(det_flux) & (dt_rel >= -0.45 * dur_d) & (dt_rel < 0.0)
        in_right = (~bad) & np.isfinite(det_flux) & (dt_rel > 0.0) & (dt_rel <= 0.45 * dur_d)
        if int(np.sum(in_left)) >= 2 and int(np.sum(in_right)) >= 2:
            d_left = float(oot_med - np.mean(det_flux[in_left]))
            d_right = float(oot_med - np.mean(det_flux[in_right]))
            if d_left > 0 and d_right > 0:
                sym_ratio = float(max(d_left, d_right) / min(d_left, d_right))
            else:
                sym_ratio = 9.9
        else:
            sym_ratio = float("nan")
    else:
        v_ratio = float("nan")
        sym_ratio = float("nan")

    # Gate 6: Odd/Even depth match
    odd_depth_ppm = float("nan")
    even_depth_ppm = float("nan")
    odd_even_diff_frac = float("nan")
    odd_even_sig = float("nan")
    if is_multi and n_transits >= 2 and np.isfinite(oot_sigma):
        odd_m = in_tr & ((cycle % 2) != 0)
        even_m = in_tr & ((cycle % 2) == 0)
        if int(np.sum(odd_m)) >= 5 and int(np.sum(even_m)) >= 5:
            d_odd = float(oot_med - np.mean(det_flux[odd_m]))
            d_even = float(oot_med - np.mean(det_flux[even_m]))
            odd_depth_ppm = d_odd * 1e6
            even_depth_ppm = d_even * 1e6
            odd_even_diff_frac = float(abs(d_odd - d_even) / max(abs(d_odd), abs(d_even), 1e-9))
            err_odd = oot_sigma / np.sqrt(int(np.sum(odd_m)))
            err_even = oot_sigma / np.sqrt(int(np.sum(even_m)))
            denom_err = float(np.hypot(err_odd, err_even))
            odd_even_sig = float(abs(d_odd - d_even) / denom_err) if denom_err > 0 else float("nan")

    # Gate 7: Phase-0.5 secondary eclipse
    sec_depth_ppm = float("nan")
    sec_snr = float("nan")
    sec_depth_ratio = float("nan")
    if is_multi and np.isfinite(dur_d) and p_d > 4.0 * dur_d and np.isfinite(oot_sigma):
        phase_sec = ((t - (t0 + 0.5 * p_d) + 0.5 * p_d) % p_d) - 0.5 * p_d
        in_sec = (~bad) & np.isfinite(det_flux) & (np.abs(phase_sec) <= 0.45 * dur_d)
        if int(np.sum(in_sec)) >= 5:
            d_sec = float(oot_med - np.mean(det_flux[in_sec]))
            sec_depth_ppm = d_sec * 1e6
            sec_err = oot_sigma / np.sqrt(int(np.sum(in_sec)))
            sec_snr = float(d_sec / sec_err) if sec_err > 0 else float("nan")
            sec_depth_ratio = float(d_sec / depth) if (np.isfinite(depth) and depth > 0) else float("nan")

    # Gate 7b: whole-orbit secondary search (eccentric EBs, e.g. TIC 365356389 at phase 0.40)
    sec_any = eb_guards.SecondaryScan()
    if is_multi and np.isfinite(dur_d) and p_d > 4.0 * dur_d and np.isfinite(depth) and depth > 0:
        sec_any = eb_guards.scan_secondary_eclipse(t, det_flux, p_d, t0, dur_d, depth, good=~bad, min_points=5)

    # Gate 8: QLP Centroid (SAP_X, SAP_Y)
    sap_centroid_px = float("nan")
    sap_centroid_sig = float("nan")
    if np.isfinite(dur_d):
        valid_xy = (~bad) & np.isfinite(sap_x) & np.isfinite(sap_y)
        in_c = valid_xy & (np.abs(dt_rel) <= 0.45 * dur_d)
        oot_c = valid_xy & (np.abs(dt_rel) > 1.2 * dur_d) & (np.abs(dt_rel) <= max(0.8, 3.5 * dur_d))
        if int(np.sum(oot_c)) < 15:
            oot_c = valid_xy & (np.abs(dt_rel) > 1.2 * dur_d)
        if int(np.sum(in_c)) >= 5 and int(np.sum(oot_c)) >= 15:
            mx_oot = float(np.median(sap_x[oot_c]))
            my_oot = float(np.median(sap_y[oot_c]))
            dx = float(np.median(sap_x[in_c]) - mx_oot)
            dy = float(np.median(sap_y[in_c]) - my_oot)
            n_in_c = int(np.sum(in_c))
            sx = float(1.4826 * np.median(np.abs(sap_x[oot_c] - mx_oot)) / np.sqrt(n_in_c))
            sy = float(1.4826 * np.median(np.abs(sap_y[oot_c] - my_oot)) / np.sqrt(n_in_c))
            sap_centroid_px = float(np.hypot(dx, dy))
            if sx > 0 and sy > 0:
                sap_centroid_sig = float(np.hypot(dx / sx, dy / sy))
            elif sap_centroid_px == 0.0:
                sap_centroid_sig = 0.0

    # --- Evaluate Gates 1-8 ---
    reject_reasons: list[str] = []

    # Gate 1: Host Cuts
    if not (
        np.isfinite(tmag)
        and np.isfinite(teff)
        and np.isfinite(radius_rsun)
        and (9.0 <= tmag <= 13.5)
        and (teff < 4800.0)
        and (0.08 <= radius_rsun < 0.80)
    ):
        _append_reason(reject_reasons, "HOST_OUT_OF_RANGE")

    # Gate 2: Depth & Radius
    if not (np.isfinite(depth_ppm) and 500.0 <= depth_ppm <= 30000.0):
        _append_reason(reject_reasons, "DEPTH_RANGE")
    if not (np.isfinite(rp_rearth) and rp_rearth <= 22.0):
        _append_reason(reject_reasons, "LARGE_RP")

    # Gate 3: SAP Confirmation
    if not (
        np.isfinite(sap_depth_sig)
        and np.isfinite(sap_det_ratio)
        and sap_depth_sig >= 4.5
        and (0.45 <= sap_det_ratio <= 1.85)
    ):
        _append_reason(reject_reasons, "SAP_MISMATCH")

    # Gate 4: Background Flux, OOT step, Pulsator
    if not (np.isfinite(bkg_sig) and np.isfinite(bkg_peak_sig) and abs(bkg_sig) < 3.0 and bkg_peak_sig < 4.5):
        _append_reason(reject_reasons, "BKG_SPIKE")
    if not (np.isfinite(oot_step_ratio) and oot_step_ratio < 0.35):
        _append_reason(reject_reasons, "OOT_STEP")
    puls_near_lim = max(0.45 * depth, 3.5 * near_bin_sigma) if (np.isfinite(depth) and np.isfinite(near_bin_sigma)) else (0.45 * depth if np.isfinite(depth) else float("nan"))
    puls_p995_lim = max(0.50 * depth, 4.0 * seg_bin_sigma) if (np.isfinite(depth) and np.isfinite(seg_bin_sigma)) else (0.50 * depth if np.isfinite(depth) else float("nan"))
    if not (
        np.isfinite(depth)
        and depth > 0
        and np.isfinite(max_up_binned)
        and np.isfinite(p995_up_binned)
        and np.isfinite(puls_near_lim)
        and np.isfinite(puls_p995_lim)
        and max_up_binned <= puls_near_lim
        and p995_up_binned <= puls_p995_lim
    ):
        _append_reason(reject_reasons, "PULSATOR")

    # Gate 5: Morphology
    if not (np.isfinite(v_ratio) and v_ratio <= 1.50):
        _append_reason(reject_reasons, "V_SHAPE")
    if not (np.isfinite(sym_ratio) and sym_ratio <= 1.75):
        _append_reason(reject_reasons, "ASYMMETRIC")

    # Gate 6: Odd/Even Match
    if (
        is_multi
        and n_transits >= 2
        and np.isfinite(odd_even_sig)
        and np.isfinite(odd_even_diff_frac)
        and odd_even_sig > 3.0
        and odd_even_diff_frac > 0.25
    ):
        _append_reason(reject_reasons, "ODD_EVEN")

    # Gate 7: Phase-0.5 Secondary Eclipse
    if (
        is_multi
        and np.isfinite(dur_d)
        and p_d > 4.0 * dur_d
        and np.isfinite(sec_snr)
        and np.isfinite(sec_depth_ratio)
        and sec_snr > 3.5
        and sec_depth_ratio > 0.25
    ):
        _append_reason(reject_reasons, "SEC_ECLIPSE")
    if eb_guards.secondary_reject_reason(sec_any):
        _append_reason(reject_reasons, "SEC_ECLIPSE_ANY_PHASE")

    # Gate 8: QLP Centroid
    if (
        np.isfinite(sap_centroid_sig)
        and np.isfinite(sap_centroid_px)
        and sap_centroid_sig >= 4.0
        and sap_centroid_px >= 0.05
    ):
        _append_reason(reject_reasons, "QLP_CENTROID")

    # --- Gates 9-11: External Catalogs & TESSCut Difference Imaging ---
    exofop_status = "SKIPPED"
    simbad_status = "SKIPPED"
    simbad_main_id = ""
    simbad_otype = ""
    simbad_sep_arcsec = float("nan")

    gaia_status = "SKIPPED"
    gaia_source_id = ""
    gaia_ruwe = float("nan")
    gaia_gmag = float("nan")
    gaia_mg = float("nan")
    gaia_bprp = float("nan")
    gaia_bright_nb_21arcsec = 0
    gaia_bright_nb_42arcsec = 0
    gaia_worst_nb = "NONE"
    gaia_df = pd.DataFrame()

    tpf_sector = None
    tpf_offset_px = float("nan")
    tpf_offset_arcsec = float("nan")
    tpf_diff_snr = float("nan")
    tpf_ra_deg = float("nan")
    tpf_dec_deg = float("nan")
    tpf_flag = "SKIPPED"
    tpf_res: dict[str, Any] | None = None

    gates_1_to_8_passed = len(reject_reasons) == 0

    if gates_1_to_8_passed or force_all_checks:
        if sess is None:
            try:
                sess = catalogs.create_session()
            except Exception:
                sess = None

        # Gate 9: ExoFOP Novelty
        in_csv = bool(cand.get("in_exofop_csv", False)) or (known_exofop_tics is not None and tic in known_exofop_tics)
        try:
            exofop_status = str(exofop_page_fn(sess, tic) or "")
        except Exception as exc:
            if exc.__class__.__name__ == "SandboxNetworkBlockedError":
                raise
            exofop_status = f"ERR:{exc}"

        if in_csv or (not _is_exofop_clean(exofop_status)):
            _append_reason(reject_reasons, "KNOWN_EXOFOP")

        # Gate 10: SIMBAD Harvard TAP (15")
        try:
            sim_res = simbad_fn(sess, ra_deg, dec_deg) or {}
        except Exception as exc:
            if exc.__class__.__name__ == "SandboxNetworkBlockedError":
                raise
            sim_res = {"status": "ERROR", "simbad_status": f"ERR:{exc}"}

        raw_sim_status = str(sim_res.get("status", sim_res.get("simbad_status", "ERROR")))
        sim_sub_status = str(sim_res.get("simbad_status", raw_sim_status))
        simbad_ok = (raw_sim_status == "OK") or (sim_sub_status in {"OK", "NOT_IN_SIMBAD"})
        simbad_status = "OK" if simbad_ok else sim_sub_status
        simbad_main_id = str(sim_res.get("main_id") or "")
        simbad_otype = str(sim_res.get("otype") or "")
        simbad_sep_arcsec = _to_float(sim_res.get("sep_arcsec"))

        if not simbad_ok:
            _append_reason(reject_reasons, "SIMBAD_ERR")
        elif simbad_otype:
            ot_low = simbad_otype.strip().lower()
            if (ot_low in _BAD_SIMBAD_OTYPES_LOWER) or ("EB" in simbad_otype.upper()):
                _append_reason(reject_reasons, "SIMBAD_KNOWN")

    gates_1_to_10_passed = len(reject_reasons) == 0

    if gates_1_to_10_passed or force_all_checks:
        # Gate 11a: Gaia DR3
        try:
            gaia_info, gaia_df = _call_gaia_fn(gaia_fn, sess, ra_deg, dec_deg, pmra, pmdec, tic_gaia_id)
        except Exception as exc:
            if exc.__class__.__name__ == "SandboxNetworkBlockedError":
                raise
            gaia_info, gaia_df = {"gaia_status": "UNAVAILABLE"}, pd.DataFrame()

        gaia_status = str(gaia_info.get("gaia_status") or gaia_info.get("status") or "UNAVAILABLE")
        gaia_source_id = str(gaia_info.get("gaia_source_id") or gaia_info.get("source_id") or "")
        gaia_ruwe = _to_float(gaia_info.get("gaia_ruwe", gaia_info.get("ruwe")))
        gaia_gmag = _to_float(gaia_info.get("gaia_gmag", gaia_info.get("phot_g_mean_mag", gaia_info.get("gmag"))))
        gaia_mg = _to_float(gaia_info.get("gaia_mg", gaia_info.get("mg")))
        gaia_bprp = _to_float(gaia_info.get("gaia_bprp", gaia_info.get("bp_rp")))

        gaia_bright_nb_21arcsec, gaia_bright_nb_42arcsec, gaia_worst_nb, has_bright_21_dg25 = _extract_gaia_neighbors(
            gaia_info, gaia_df, gaia_source_id, gaia_gmag
        )

        if gaia_status != "OK":
            _append_reason(reject_reasons, "GAIA_ERR")
        if np.isfinite(gaia_ruwe) and gaia_ruwe > 2.5:
            _append_reason(reject_reasons, "GAIA_RUWE")
        if np.isfinite(gaia_mg) and gaia_mg < 4.0:
            _append_reason(reject_reasons, "GAIA_GIANT")

        # Gate 11b: TESSCut Difference Image
        cand_for_tpf = {
            **cand,
            "tic": tic,
            "sectors": sectors_str,
            "ra_deg": ra_deg,
            "dec_deg": dec_deg,
            "pmra": pmra,
            "pmdec": pmdec,
            "transit_type": ttype,
            "period_d": p_d,
            "epoch_btjd": t0,
            "duration_hr": dur_hr,
        }
        out_tpf_plot = None
        if tpf_plot_dir is not None:
            # Temporary plot path; final path can be generated after PASS or directly if sector known
            out_tpf_plot = None

        try:
            tpf_res = _call_tpf_runner(tpf_runner, cand_for_tpf, gaia_df, out_tpf_plot)
        except Exception as exc:
            if exc.__class__.__name__ == "SandboxNetworkBlockedError":
                raise
            tpf_res = {"tpf_flag": "ERROR", "error": str(exc)}

        tpf_sector = tpf_res.get("tpf_sector")
        tpf_offset_px = _to_float(tpf_res.get("tpf_offset_px"))
        tpf_offset_arcsec = _to_float(tpf_res.get("tpf_offset_arcsec"))
        tpf_diff_snr = _to_float(tpf_res.get("tpf_diff_snr"))
        tpf_ra_deg = _to_float(tpf_res.get("tpf_ra_deg"))
        tpf_dec_deg = _to_float(tpf_res.get("tpf_dec_deg"))
        tpf_flag = str(tpf_res.get("tpf_flag") or "ERROR")

        if not np.isfinite(tpf_offset_px) or tpf_offset_px >= 0.50:
            _append_reason(reject_reasons, "TPF_OFFSET")
        if not np.isfinite(tpf_diff_snr) or tpf_diff_snr < 3.0:
            _append_reason(reject_reasons, "TPF_LOW_SNR")
        if tpf_flag != "ON-TARGET" and "TPF_OFFSET" not in reject_reasons and "TPF_LOW_SNR" not in reject_reasons:
            _append_reason(reject_reasons, "TPF_OFFSET")

        if has_bright_21_dg25 and not (np.isfinite(tpf_offset_px) and tpf_offset_px <= 0.35):
            _append_reason(reject_reasons, "GAIA_NEB")

    vet_status = "PASS" if not reject_reasons else "REJECT"
    reject_reasons_str = ";".join(reject_reasons)

    # Cleanliness score
    score = min(snr if np.isfinite(snr) else 0.0, 40.0)
    if np.isfinite(v_ratio):
        if v_ratio <= 1.25:
            score += 12.0
        elif v_ratio <= 1.40:
            score += 6.0
    if np.isfinite(rp_rearth):
        if 1.0 <= rp_rearth <= 14.0:
            score += 12.0
        elif rp_rearth <= 20.0:
            score += 5.0
    if np.isfinite(gaia_ruwe) and gaia_ruwe < 1.4:
        score += 6.0
    if gaia_status == "OK" and gaia_bright_nb_21arcsec == 0:
        score += 8.0
    if n_sectors >= 2:
        score += 8.0
    if ttype == "MULTI-TRANSIT" and n_transits >= 3:
        score += 6.0
    if np.isfinite(tpf_offset_px):
        if tpf_offset_px < 0.25:
            score += 8.0
        elif tpf_offset_px < 0.50:
            score += 4.0
    if reject_reasons:
        score -= 100.0

    # Coordinates in HMS / DMS and Epoch in BJD_TDB
    if np.isfinite(ra_deg) and np.isfinite(dec_deg):
        sc = SkyCoord(ra=ra_deg * u.deg, dec=dec_deg * u.deg, frame="icrs")
        ra_hms = sc.ra.to_string(unit=u.hourangle, sep=":", precision=2, pad=True)
        dec_dms = sc.dec.to_string(unit=u.deg, sep=":", precision=2, pad=True, alwayssign=True)
    else:
        ra_hms = ""
        dec_dms = ""

    epoch_bjd_tdb = (t0 + 2457000.0) if np.isfinite(t0) else float("nan")

    return {
        "tic": tic,
        "sectors": sectors_str,
        "ra_deg": ra_deg,
        "dec_deg": dec_deg,
        "ra_hms": ra_hms,
        "dec_dms": dec_dms,
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": radius_rsun,
        "transit_type": ttype,
        "n_transits": n_transits,
        "period_d": p_d,
        "epoch_btjd": t0,
        "epoch_bjd_tdb": epoch_bjd_tdb,
        "duration_hr": dur_hr,
        "depth_ppm": depth_ppm,
        "depth_err_ppm": depth_err_ppm,
        "rp_rearth": rp_rearth,
        "snr": snr,
        "bls_sde": bls_sde,
        "oot_sigma_ppm": oot_sigma_ppm,
        "v_ratio": v_ratio,
        "sym_ratio": sym_ratio,
        "sap_depth_ppm": sap_depth_ppm,
        "sap_depth_sig": sap_depth_sig,
        "sap_det_ratio": sap_det_ratio,
        "bkg_shift": bkg_shift,
        "bkg_sig": bkg_sig,
        "bkg_peak_sig": bkg_peak_sig,
        "oot_step_ppm": oot_step_ppm,
        "edge_dist_hr": edge_dist_hr,
        "min_gap_dist_hr": min_gap_dist_hr,
        "odd_depth_ppm": odd_depth_ppm,
        "even_depth_ppm": even_depth_ppm,
        "odd_even_diff_frac": odd_even_diff_frac,
        "odd_even_sig": odd_even_sig,
        "sec_depth_ppm": sec_depth_ppm,
        "sec_snr": sec_snr,
        "sec_any_phase": sec_any.phase,
        "sec_any_snr": sec_any.snr,
        "sec_any_ratio": sec_any.ratio,
        "sap_centroid_px": sap_centroid_px,
        "sap_centroid_sig": sap_centroid_sig,
        "tpf_sector": tpf_sector,
        "tpf_offset_px": tpf_offset_px,
        "tpf_offset_arcsec": tpf_offset_arcsec,
        "tpf_diff_snr": tpf_diff_snr,
        "tpf_ra_deg": tpf_ra_deg,
        "tpf_dec_deg": tpf_dec_deg,
        "tpf_flag": tpf_flag,
        "simbad_status": simbad_status,
        "simbad_main_id": simbad_main_id,
        "simbad_otype": simbad_otype,
        "simbad_sep_arcsec": simbad_sep_arcsec,
        "gaia_status": gaia_status,
        "gaia_source_id": gaia_source_id,
        "gaia_ruwe": gaia_ruwe,
        "gaia_gmag": gaia_gmag,
        "gaia_mg": gaia_mg,
        "gaia_bprp": gaia_bprp,
        "gaia_bright_nb_21arcsec": gaia_bright_nb_21arcsec,
        "gaia_bright_nb_42arcsec": gaia_bright_nb_42arcsec,
        "gaia_worst_nb": gaia_worst_nb,
        "exofop_status": exofop_status,
        "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}",
        "vet_status": vet_status,
        "reject_reasons": reject_reasons_str,
        "clean_score": float(score),
        "lc_plot_path": str(cand.get("lc_plot_path") or ""),
        "tpf_plot_path": str(cand.get("tpf_plot_path") or ""),
        "dossier_md_path": str(cand.get("dossier_md_path") or ""),
        "ctoi_payload_path": str(cand.get("ctoi_payload_path") or ""),
        "_tpf_result": tpf_res,
        "_gaia_df": gaia_df,
    }
