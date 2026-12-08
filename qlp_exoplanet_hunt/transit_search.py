"""Per-segment QLP detrending, multi-sector stitching, and dual BLS + single-transit search."""

from __future__ import annotations

from typing import Any

import numpy as np
from astropy.timeseries import BoxLeastSquares
from scipy.signal import savgol_filter


def detrend_2pass_qlp(
    t: np.ndarray,
    flux: np.ndarray,
    cadence_days: float,
) -> tuple[np.ndarray, float]:
    """2-pass Savitzky-Golay detrending per sector with upward/downward outlier masking."""
    t_arr = np.asarray(t, dtype=float)
    f_arr = np.asarray(flux, dtype=float)
    f_med = float(np.nanmedian(f_arr))
    if not (np.isfinite(f_med) and f_med > 0.0):
        f_med = 1.0
    f_norm = f_arr / f_med

    cad = (
        float(cadence_days)
        if (np.isfinite(cadence_days) and cadence_days > 0.0)
        else float(np.nanmedian(np.diff(t_arr)))
    )
    if not (np.isfinite(cad) and cad > 0.0):
        cad = 200.0 / 86400.0

    n_pts = len(f_norm)
    if n_pts < 15:
        return f_norm, 0.0

    max_win = (n_pts // 3) | 1
    if max_win >= n_pts:
        max_win = max(5, (n_pts - 2) | 1)
    target_win = max(51, int(round(1.25 / cad)) | 1)
    win = min(max_win, target_win)
    if win < 5:
        return f_norm, 0.0

    trend1 = savgol_filter(f_norm, window_length=win, polyorder=2)
    res1 = np.where(trend1 > 0.0, f_norm / trend1, 1.0)
    med1 = float(np.median(res1))
    sigma1 = 1.4826 * float(np.median(np.abs(res1 - med1)))

    if np.isfinite(sigma1) and sigma1 > 0.0:
        outlier_mask = (res1 > (1.0 + 3.5 * sigma1)) | (res1 < (1.0 - 3.5 * sigma1))
        if np.any(outlier_mask) and int(np.sum(~outlier_mask)) > win:
            f_interp = np.interp(t_arr, t_arr[~outlier_mask], f_norm[~outlier_mask])
            trend = savgol_filter(f_interp, window_length=win, polyorder=2)
        else:
            trend = trend1
    else:
        trend = trend1

    safe_trend = np.where(np.isfinite(trend) & (trend > 0.0), trend, 1.0)
    detrended = f_norm / safe_trend
    trend_ptp = float(np.nanmax(safe_trend) - np.nanmin(safe_trend))
    return detrended, trend_ptp


def find_dip_peaks(
    t: np.ndarray,
    depth_series: np.ndarray,
    bad: np.ndarray,
    min_depth: float,
    min_sep_days: float = 0.45,
) -> list[tuple[int, float, float]]:
    """Greedy peak finder for well-separated transit dips."""
    t_arr = np.asarray(t, dtype=float)
    ds = np.asarray(depth_series, dtype=float).copy()
    bad_mask = np.asarray(bad, dtype=bool)
    ds[bad_mask | ~np.isfinite(ds)] = -np.inf

    peaks: list[tuple[int, float, float]] = []
    while True:
        idx = int(np.argmax(ds))
        val = float(ds[idx])
        if not np.isfinite(val) or val < min_depth:
            break
        t_peak = float(t_arr[idx])
        peaks.append((idx, t_peak, val))
        ds[np.abs(t_arr - t_peak) < min_sep_days] = -np.inf
        if len(peaks) >= 60:
            break

    peaks.sort(key=lambda x: x[1])
    return peaks


def _refine_transit_duration_hr(
    t_clean: np.ndarray,
    f_clean: np.ndarray,
    t0: float,
    dur_init_hr: float,
    cadence_days: float,
    period_d: float | None = None,
) -> float:
    """Measure full ingress-to-egress (T14) duration from the folded/local transit profile."""
    if not (np.isfinite(t0) and np.isfinite(dur_init_hr) and dur_init_hr > 0.0):
        return float(dur_init_hr)

    is_periodic = period_d is not None and np.isfinite(period_d) and period_d > 0.0
    if is_periodic:
        p_d = float(period_d)
        dt_hr = (((t_clean - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
        max_scan_hr = min(8.0, 0.25 * p_d * 24.0)
    else:
        dt_hr = (t_clean - t0) * 24.0
        max_scan_hr = 8.0

    if max_scan_hr < 0.8:
        return float(dur_init_hr)

    oot_lo = max(dur_init_hr * 2.5, 4.0)
    if is_periodic:
        oot_lo = min(oot_lo, 0.30 * float(period_d) * 24.0)
    oot_m = (np.abs(dt_hr) > oot_lo) & (np.abs(dt_hr) <= max(12.0, max_scan_hr + 4.0))
    if int(np.sum(oot_m)) < 20:
        oot_m = np.abs(dt_hr) > max(dur_init_hr * 1.5, 2.0)
    if int(np.sum(oot_m)) < 10:
        return float(dur_init_hr)

    oot_med = float(np.median(f_clean[oot_m]))
    oot_sig = 1.4826 * float(np.median(np.abs(f_clean[oot_m] - oot_med)))
    if not np.isfinite(oot_sig) or oot_sig <= 0.0:
        return float(dur_init_hr)

    cad_hr = (
        float(cadence_days) * 24.0
        if (np.isfinite(cadence_days) and cadence_days > 0.0)
        else 0.10
    )
    hw_hr = max(0.08, min(0.35, 0.65 * cad_hr))
    step_hr = max(0.04, 0.5 * hw_hr)
    centers = np.arange(-max_scan_hr, max_scan_hr + 0.5 * step_hr, step_hr)
    if len(centers) < 5:
        return float(dur_init_hr)

    prof_d = np.full(len(centers), np.nan, dtype=float)
    prof_e = np.full(len(centers), np.nan, dtype=float)
    for i, c in enumerate(centers):
        m = np.abs(dt_hr - c) <= hw_hr
        cnt = int(np.sum(m))
        if cnt >= 1:
            prof_d[i] = oot_med - float(np.median(f_clean[m]))
            prof_e[i] = oot_sig / np.sqrt(float(cnt))

    center_mask = np.abs(centers) <= max(0.35, 0.45 * dur_init_hr)
    valid_center = center_mask & np.isfinite(prof_d)
    if not np.any(valid_center):
        return float(dur_init_hr)

    cand_indices = np.where(valid_center)[0]
    peak_i = int(cand_indices[int(np.argmax(prof_d[cand_indices]))])
    peak_depth = float(prof_d[peak_i])
    if not np.isfinite(peak_depth) or peak_depth <= 0.0:
        return float(dur_init_hr)
    if np.isfinite(prof_e[peak_i]) and peak_depth < 3.0 * prof_e[peak_i]:
        return float(dur_init_hr)

    def _trace_edge(direction: int) -> float:
        last_idx = peak_i
        idx = peak_i + direction
        while 0 <= idx < len(centers):
            d_val = prof_d[idx]
            e_val = prof_e[idx]
            if not np.isfinite(d_val) or not np.isfinite(e_val):
                break
            thresh = max(0.06 * peak_depth, 2.0 * e_val)
            if d_val < thresh:
                # Linearly interpolate threshold crossing between last_idx and idx
                d_prev = prof_d[last_idx]
                if np.isfinite(d_prev) and d_prev > d_val:
                    frac = float(np.clip((d_prev - thresh) / (d_prev - d_val), 0.0, 1.0))
                    return float(centers[last_idx] + frac * (centers[idx] - centers[last_idx]))
                return float(centers[last_idx])
            last_idx = idx
            idx += direction
        return float(centers[last_idx])

    t_left = _trace_edge(-1)
    t_right = _trace_edge(+1)
    dur_refined = float(t_right - t_left)
    if not np.isfinite(dur_refined) or dur_refined <= 0.0:
        return float(dur_init_hr)

    max_allowed = min(10.0, 0.45 * float(period_d) * 24.0) if is_periodic else 10.0
    dur_refined = float(np.clip(dur_refined, 0.60, max(0.60, max_allowed)))
    dur_d = dur_refined / 24.0
    if int(np.sum(np.abs(dt_hr) <= 0.45 * dur_refined)) < 5:
        return float(dur_init_hr)
    return dur_refined


def _evaluate_bls_period(
    t_clean: np.ndarray,
    f_clean: np.ndarray,
    bls: BoxLeastSquares,
    period: float,
    dur_grid: np.ndarray,
) -> dict[str, Any]:
    """Evaluate folded transit metrics, unique transit count, and odd/even divergence at a period."""
    valid_durs = dur_grid[dur_grid < 0.5 * period]
    if len(valid_durs) == 0:
        valid_durs = np.array([min(0.05, 0.25 * period)])
    res = bls.power(np.array([float(period)]), valid_durs, objective="snr")
    t0 = float(res.transit_time[0])
    dur_d = float(res.duration[0])

    phase = ((t_clean - t0 + 0.5 * period) % period) - 0.5 * period
    cycle = np.round((t_clean - t0) / period).astype(int)

    in_tr = np.abs(phase) <= 0.45 * dur_d
    oot_tr = (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.8, 3.5 * dur_d))
    if int(np.sum(oot_tr)) < 30:
        oot_tr = np.abs(phase) > 1.2 * dur_d

    n_in = int(np.sum(in_tr))
    if n_in < 3 or int(np.sum(oot_tr)) < 20:
        return {
            "period_d": float(period),
            "epoch_btjd": t0,
            "dur_d": dur_d,
            "depth": 0.0,
            "depth_err": np.nan,
            "snr": 0.0,
            "n_transits": 0,
            "n_odd": 0,
            "n_even": 0,
            "odd_even_sig": np.nan,
            "odd_even_diff_frac": np.nan,
        }

    oot_med = float(np.median(f_clean[oot_tr]))
    oot_sig = 1.4826 * float(np.median(np.abs(f_clean[oot_tr] - oot_med)))
    depth = float(oot_med - np.mean(f_clean[in_tr]))
    depth_err = float(oot_sig / np.sqrt(n_in)) if oot_sig > 0.0 else np.nan
    snr = float(depth / depth_err) if (np.isfinite(depth_err) and depth_err > 0.0) else 0.0

    # Count unique observed transit cycles with at least 2 in-transit cadences
    cycles_in, counts_in = np.unique(cycle[in_tr], return_counts=True)
    n_transits = int(np.sum(counts_in >= 2))

    odd_m = in_tr & ((cycle % 2) != 0)
    even_m = in_tr & ((cycle % 2) == 0)
    n_odd = int(np.sum(odd_m))
    n_even = int(np.sum(even_m))

    odd_even_sig = np.nan
    odd_even_diff_frac = np.nan
    if n_odd >= 5 and n_even >= 5 and oot_sig > 0.0:
        d_odd = float(oot_med - np.mean(f_clean[odd_m]))
        d_even = float(oot_med - np.mean(f_clean[even_m]))
        e_odd = oot_sig / np.sqrt(n_odd)
        e_even = oot_sig / np.sqrt(n_even)
        denom_sig = float(np.hypot(e_odd, e_even))
        if denom_sig > 0.0:
            odd_even_sig = float(abs(d_odd - d_even) / denom_sig)
        denom_frac = max(abs(d_odd), abs(d_even), 1e-9)
        odd_even_diff_frac = float(abs(d_odd - d_even) / denom_frac)

    return {
        "period_d": float(period),
        "epoch_btjd": t0,
        "dur_d": dur_d,
        "depth": depth,
        "depth_err": depth_err,
        "snr": snr,
        "n_transits": n_transits,
        "n_odd": n_odd,
        "n_even": n_even,
        "odd_even_sig": odd_even_sig,
        "odd_even_diff_frac": odd_even_diff_frac,
    }


def _stitch_and_detrend_segments(lc_bundle: dict[str, Any]) -> dict[str, Any] | None:
    """Detrend both det_flux and sap_flux per segment before stitching sectors together."""
    raw_segments = lc_bundle.get("segments")
    if not raw_segments:
        return None

    clean_segments: list[dict[str, Any]] = []
    for seg in raw_segments:
        t_s = np.asarray(seg["t"], dtype=float)
        det_raw = np.asarray(seg["det_flux"], dtype=float)
        det_err_s = np.asarray(seg["det_err"], dtype=float)
        sap_raw = np.asarray(seg["sap_flux"], dtype=float)
        bkg_s = np.asarray(seg["bkg"], dtype=float)
        sx_s = np.asarray(seg["sap_x"], dtype=float)
        sy_s = np.asarray(seg["sap_y"], dtype=float)
        bad_s = np.asarray(seg["bad"], dtype=bool)
        edge_s = np.asarray(seg["edge_dist_hr"], dtype=float)
        gap_s = np.asarray(seg["min_gap_dist_hr"], dtype=float)
        cad_s = float(seg.get("cadence_days", np.nan))
        sec_num = int(seg["sector"])

        det_clean, trend_ptp = detrend_2pass_qlp(t_s, det_raw, cad_s)
        sap_clean, _ = detrend_2pass_qlp(t_s, sap_raw, cad_s)

        valid_s = (~bad_s) & np.isfinite(det_clean)
        if int(np.sum(valid_s)) < 100:
            continue

        med_s = float(np.median(det_clean[valid_s]))
        oot_sigma_s = 1.4826 * float(np.median(np.abs(det_clean[valid_s] - med_s)))
        if not np.isfinite(oot_sigma_s) or oot_sigma_s <= 0.0 or oot_sigma_s > 0.0050:
            continue
        if not np.isfinite(trend_ptp) or trend_ptp > 0.030:
            continue

        clean_segments.append(
            {
                "sector": sec_num,
                "t": t_s,
                "det_flux": det_clean,
                "det_err": det_err_s,
                "sap_flux": sap_clean,
                "bkg": bkg_s,
                "sap_x": sx_s,
                "sap_y": sy_s,
                "bad": bad_s,
                "edge_dist_hr": edge_s,
                "min_gap_dist_hr": gap_s,
                "sector_arr": np.full(len(t_s), sec_num, dtype=int),
                "cadence_days": cad_s,
                "oot_sigma": oot_sigma_s,
                "meta": seg.get("meta", {}),
            }
        )

    if not clean_segments:
        return None

    clean_segments.sort(key=lambda s: (int(s["sector"]), float(s["t"][0])))

    t = np.concatenate([s["t"] for s in clean_segments])
    det_flux = np.concatenate([s["det_flux"] for s in clean_segments])
    det_err = np.concatenate([s["det_err"] for s in clean_segments])
    sap_flux = np.concatenate([s["sap_flux"] for s in clean_segments])
    bkg = np.concatenate([s["bkg"] for s in clean_segments])
    sap_x = np.concatenate([s["sap_x"] for s in clean_segments])
    sap_y = np.concatenate([s["sap_y"] for s in clean_segments])
    bad = np.concatenate([s["bad"] for s in clean_segments])
    edge_dist_hr = np.concatenate([s["edge_dist_hr"] for s in clean_segments])
    min_gap_dist_hr = np.concatenate([s["min_gap_dist_hr"] for s in clean_segments])
    sector_arr = np.concatenate([s["sector_arr"] for s in clean_segments])

    if np.any(np.diff(t) < 0):
        order = np.argsort(t)
        t = t[order]
        det_flux = det_flux[order]
        det_err = det_err[order]
        sap_flux = sap_flux[order]
        bkg = bkg[order]
        sap_x = sap_x[order]
        sap_y = sap_y[order]
        bad = bad[order]
        edge_dist_hr = edge_dist_hr[order]
        min_gap_dist_hr = min_gap_dist_hr[order]
        sector_arr = sector_arr[order]

    t_clean = t[~bad]
    f_clean = det_flux[~bad]
    if len(t_clean) < 300:
        return None

    oot_med = float(np.median(f_clean))
    oot_sigma = 1.4826 * float(np.median(np.abs(f_clean - oot_med)))
    if not np.isfinite(oot_sigma) or oot_sigma <= 0.0:
        return None

    dt_pos = np.diff(t_clean)
    dt_pos = dt_pos[(dt_pos > 0.0) & (dt_pos < 0.04)]
    cadence_days = (
        float(np.nanmedian(dt_pos))
        if len(dt_pos) > 0
        else float(np.nanmedian([s["cadence_days"] for s in clean_segments]))
    )

    stitched = dict(lc_bundle)
    stitched.update(
        {
            "sectors": [int(s["sector"]) for s in clean_segments],
            "segments": clean_segments,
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
            "sector_arr": sector_arr,
            "oot_sigma_ppm": float(oot_sigma * 1e6),
            "cadence_days": cadence_days,
        }
    )
    return stitched


def _dip_edge_gap_stats(
    t: np.ndarray,
    edge_dist_hr: np.ndarray,
    min_gap_dist_hr: np.ndarray,
    bad: np.ndarray,
    epoch_btjd: float,
    dur_d: float,
    period_d: float | None = None,
) -> tuple[float, float]:
    if period_d is not None and np.isfinite(period_d) and period_d > 0.0:
        phase = ((t - epoch_btjd + 0.5 * period_d) % period_d) - 0.5 * period_d
        m = (~bad) & (np.abs(phase) <= 0.45 * dur_d)
    else:
        m = (~bad) & (np.abs(t - epoch_btjd) <= 0.45 * dur_d)

    if not np.any(m):
        idx = int(np.argmin(np.abs(t - epoch_btjd)))
        return float(edge_dist_hr[idx]), float(min_gap_dist_hr[idx])

    return float(np.nanmin(edge_dist_hr[m])), float(np.nanmin(min_gap_dist_hr[m]))


def _build_candidate_dict(
    stitched: dict[str, Any],
    *,
    transit_type: str,
    n_transits: int,
    period_d: float,
    epoch_btjd: float,
    duration_hr: float,
    depth: float,
    depth_err: float,
    snr: float,
    bls_sde: float,
    edge_dist_hr_val: float,
    min_gap_dist_hr_val: float,
) -> dict[str, Any]:
    rad = stitched.get("radius_rsun", np.nan)
    rp_rearth = (
        float(rad * np.sqrt(max(depth, 0.0)) * 109.076)
        if (rad is not None and np.isfinite(rad) and rad > 0.0)
        else np.nan
    )
    return {
        "tic": int(stitched["tic"]),
        "sectors": list(stitched["sectors"]),
        "ra_deg": float(stitched.get("ra_deg", np.nan)),
        "dec_deg": float(stitched.get("dec_deg", np.nan)),
        "tmag": float(stitched.get("tmag", np.nan)),
        "teff": float(stitched.get("teff", np.nan)),
        "radius_rsun": float(rad) if rad is not None else np.nan,
        "gaia_id": str(stitched.get("gaia_id", "")),
        "pmra": float(stitched.get("pmra", np.nan)),
        "pmdec": float(stitched.get("pmdec", np.nan)),
        "dist_pc": float(stitched.get("dist_pc", np.nan)),
        "transit_type": transit_type,
        "n_transits": int(n_transits),
        "period_d": float(period_d) if np.isfinite(period_d) else np.nan,
        "epoch_btjd": float(epoch_btjd),
        "duration_hr": float(duration_hr),
        "depth_ppm": float(depth * 1e6),
        "depth_err_ppm": float(depth_err * 1e6) if np.isfinite(depth_err) else np.nan,
        "rp_rearth": rp_rearth,
        "snr": float(snr),
        "bls_sde": float(bls_sde) if np.isfinite(bls_sde) else np.nan,
        "oot_sigma_ppm": float(stitched["oot_sigma_ppm"]),
        "edge_dist_hr": float(edge_dist_hr_val),
        "min_gap_dist_hr": float(min_gap_dist_hr_val),
        "lc_bundle": stitched,
    }


def search_transits(lc_bundle: dict[str, Any]) -> dict[str, Any] | None:
    """Detrend per segment, stitch sectors, and run BLS + single-transit search."""
    stitched = _stitch_and_detrend_segments(lc_bundle)
    if stitched is None:
        return None

    t = stitched["t"]
    det_flux = stitched["det_flux"]
    bad = stitched["bad"]
    edge_dist_hr = stitched["edge_dist_hr"]
    min_gap_dist_hr = stitched["min_gap_dist_hr"]
    oot_sigma = stitched["oot_sigma_ppm"] / 1e6
    cadence_days = stitched["cadence_days"]

    t_clean = t[~bad]
    f_clean = det_flux[~bad]
    span_days = float(t_clean[-1] - t_clean[0])

    # 1. Periodic Multi-Transit Search via BoxLeastSquares
    bls_cand: dict[str, Any] | None = None
    p_min = 0.50
    p_max = min(25.0, 0.85 * span_days)
    bls = BoxLeastSquares(t_clean, f_clean)
    durs_all = np.array([0.8, 1.25, 2.0, 3.0, 4.5, 6.5]) / 24.0
    durs = durs_all[durs_all < 0.5 * p_min]

    if p_max > p_min and len(durs) > 0:
        periods = bls.autoperiod(
            durs,
            minimum_period=p_min,
            maximum_period=p_max,
            frequency_factor=1.0,
        )
        if len(periods) > 40000:
            periods = 1.0 / np.linspace(1.0 / p_max, 1.0 / p_min, 25000)

        res_bls = bls.power(periods, durs, objective="snr")
        power_arr = np.asarray(res_bls.power, dtype=float)
        finite_pow = power_arr[np.isfinite(power_arr)]
        if len(finite_pow) > 0:
            max_pow = float(np.nanmax(power_arr))
            med_pow = float(np.nanmedian(finite_pow))
            std_pow = float(np.nanstd(finite_pow))
            bls_sde = float((max_pow - med_pow) / max(std_pow, 1e-9))

            best_i = int(np.nanargmax(power_arr))
            p0 = float(res_bls.period[best_i])
            best_eval = _evaluate_bls_period(t_clean, f_clean, bls, p0, durs)

            # Harmonic check: reject 0.5*P0 if half-cycle has < 3 cadences; consider 2*P0
            if 0.5 * p0 >= p_min:
                eval_half = _evaluate_bls_period(t_clean, f_clean, bls, 0.5 * p0, durs)
                if (
                    eval_half["n_odd"] >= 3
                    and eval_half["n_even"] >= 3
                    and eval_half["n_transits"] >= 2
                    and eval_half["snr"] > best_eval["snr"] * 1.05
                    and (
                        not np.isfinite(eval_half["odd_even_sig"])
                        or eval_half["odd_even_sig"] <= 2.5
                    )
                ):
                    best_eval = eval_half

            if 2.0 * p0 <= p_max:
                eval_2x = _evaluate_bls_period(t_clean, f_clean, bls, 2.0 * p0, durs)
                p0_half_empty = (best_eval["n_odd"] < 3) or (best_eval["n_even"] < 3)
                p0_odd_even_div = (
                    np.isfinite(best_eval["odd_even_sig"])
                    and best_eval["odd_even_sig"] > 2.5
                    and np.isfinite(best_eval["odd_even_diff_frac"])
                    and best_eval["odd_even_diff_frac"] > 0.20
                )
                better_snr_2x = (
                    eval_2x["n_transits"] >= 2
                    and eval_2x["snr"] > best_eval["snr"]
                )
                if eval_2x["n_transits"] >= 2 and (p0_half_empty or p0_odd_even_div or better_snr_2x):
                    best_eval = eval_2x

            # Fine local period refinement around the chosen harmonic
            p_center = best_eval["period_d"]
            p_lo = max(p_min, p_center * 0.995)
            p_hi = min(p_max, p_center * 1.005)
            if p_hi > p_lo:
                fine_periods = np.linspace(p_lo, p_hi, 41)
                valid_durs_fine = durs[durs < 0.5 * p_lo]
                if len(valid_durs_fine) > 0:
                    res_fine = bls.power(fine_periods, valid_durs_fine, objective="snr")
                    fi = int(np.nanargmax(res_fine.power))
                    p_fine = float(res_fine.period[fi])
                    eval_fine = _evaluate_bls_period(t_clean, f_clean, bls, p_fine, valid_durs_fine)
                    if eval_fine["n_transits"] >= best_eval["n_transits"] and eval_fine["snr"] >= best_eval["snr"]:
                        best_eval = eval_fine

            # Refine duration from folded transit profile to capture true T14 (catches V-shaped EBs)
            refined_dur_hr = _refine_transit_duration_hr(
                t_clean,
                f_clean,
                best_eval["epoch_btjd"],
                best_eval["dur_d"] * 24.0,
                cadence_days,
                period_d=best_eval["period_d"],
            )
            refined_dur_d = refined_dur_hr / 24.0
            if abs(refined_dur_d - best_eval["dur_d"]) > 1e-4:
                p_ref = best_eval["period_d"]
                t0_ref = best_eval["epoch_btjd"]
                ph_ref = ((t_clean - t0_ref + 0.5 * p_ref) % p_ref) - 0.5 * p_ref
                cy_ref = np.round((t_clean - t0_ref) / p_ref).astype(int)
                in_ref = np.abs(ph_ref) <= 0.45 * refined_dur_d
                oot_ref = (np.abs(ph_ref) > 1.2 * refined_dur_d) & (
                    np.abs(ph_ref) <= max(0.8, 3.5 * refined_dur_d)
                )
                if int(np.sum(oot_ref)) < 30:
                    oot_ref = np.abs(ph_ref) > 1.2 * refined_dur_d
                n_in_ref = int(np.sum(in_ref))
                if n_in_ref >= 5 and int(np.sum(oot_ref)) >= 20:
                    oot_med_ref = float(np.median(f_clean[oot_ref]))
                    oot_sig_ref = 1.4826 * float(np.median(np.abs(f_clean[oot_ref] - oot_med_ref)))
                    depth_ref = float(oot_med_ref - np.mean(f_clean[in_ref]))
                    depth_err_ref = float(oot_sig_ref / np.sqrt(n_in_ref)) if oot_sig_ref > 0.0 else np.nan
                    snr_ref = (
                        float(depth_ref / depth_err_ref)
                        if (np.isfinite(depth_err_ref) and depth_err_ref > 0.0)
                        else best_eval["snr"]
                    )
                    _, cnts_ref = np.unique(cy_ref[in_ref], return_counts=True)
                    n_tr_ref = int(np.sum(cnts_ref >= 2))
                    if n_tr_ref >= 2 and snr_ref >= 8.0 and 0.0005 <= depth_ref <= 0.030:
                        best_eval["dur_d"] = refined_dur_d
                        best_eval["depth"] = depth_ref
                        best_eval["depth_err"] = depth_err_ref
                        best_eval["snr"] = snr_ref
                        best_eval["n_transits"] = n_tr_ref
                        best_eval["n_odd"] = int(np.sum(in_ref & ((cy_ref % 2) != 0)))
                        best_eval["n_even"] = int(np.sum(in_ref & ((cy_ref % 2) == 0)))

            depth_ppm = best_eval["depth"] * 1e6
            bls_half_empty = (best_eval["n_odd"] < 3) or (best_eval["n_even"] < 3)
            if (
                best_eval["n_transits"] >= 2
                and bls_sde >= 7.0
                and best_eval["snr"] >= 8.0
                and 500.0 <= depth_ppm <= 30000.0
            ):
                ed_hr, gp_hr = _dip_edge_gap_stats(
                    t,
                    edge_dist_hr,
                    min_gap_dist_hr,
                    bad,
                    best_eval["epoch_btjd"],
                    best_eval["dur_d"],
                    period_d=best_eval["period_d"],
                )
                bls_cand = _build_candidate_dict(
                    stitched,
                    transit_type="MULTI-TRANSIT",
                    n_transits=best_eval["n_transits"],
                    period_d=best_eval["period_d"],
                    epoch_btjd=best_eval["epoch_btjd"],
                    duration_hr=best_eval["dur_d"] * 24.0,
                    depth=best_eval["depth"],
                    depth_err=best_eval["depth_err"],
                    snr=best_eval["snr"],
                    bls_sde=bls_sde,
                    edge_dist_hr_val=ed_hr,
                    min_gap_dist_hr_val=gp_hr,
                )
                bls_cand["_half_empty"] = bls_half_empty

    # 2. Per-Segment Single-Transit Box-Matched Search (and 2+ dip promotion to MULTI-TRANSIT)
    box_cand: dict[str, Any] | None = None
    clean_segments = stitched["segments"]
    for dur_hr in (1.5, 2.5, 4.0, 6.0, 8.0):
        dur_days = dur_hr / 24.0
        min_sep_days = max(0.45, 2.5 * dur_days)
        seg_scans: list[dict[str, Any]] = []
        best_seg_hit: dict[str, Any] | None = None

        for seg in clean_segments:
            t_s = seg["t"]
            det_s = seg["det_flux"]
            bad_s = seg["bad"]
            cad_s = float(seg["cadence_days"])
            oot_sig_s = float(seg.get("oot_sigma", oot_sigma))
            if not (np.isfinite(cad_s) and cad_s > 0.0):
                cad_s = cadence_days
            if not (np.isfinite(oot_sig_s) and oot_sig_s > 0.0):
                oot_sig_s = oot_sigma

            n_pts_s = max(5, int(round(dur_days / cad_s)))
            if len(det_s) <= n_pts_s * 2:
                continue

            kernel_s = np.ones(n_pts_s, dtype=float) / float(n_pts_s)
            depth_s = np.convolve(1.0 - det_s, kernel_s, mode="same")
            snr_s = depth_s / (oot_sig_s / np.sqrt(n_pts_s))
            snr_s[bad_s] = -999.0

            half_s = n_pts_s // 2
            lo_s = np.clip(np.arange(len(t_s)) - half_s, 0, len(t_s) - 1)
            hi_s = np.clip(np.arange(len(t_s)) + half_s, 0, len(t_s) - 1)
            win_span_s = t_s[hi_s] - t_s[lo_s]
            snr_s[win_span_s > (1.40 * dur_days)] = -999.0

            idx_s = int(np.argmax(snr_s))
            loc_snr_s = float(snr_s[idx_s])
            loc_depth_s = float(depth_s[idx_s])
            seg_scans.append(
                {
                    "seg": seg,
                    "depth_series": depth_s,
                    "snr_series": snr_s,
                }
            )
            if (
                np.isfinite(loc_snr_s)
                and loc_snr_s >= 9.0
                and 0.0005 <= loc_depth_s <= 0.030
            ):
                if best_seg_hit is None or loc_snr_s > best_seg_hit["local_snr"]:
                    best_seg_hit = {
                        "seg": seg,
                        "idx": idx_s,
                        "local_snr": loc_snr_s,
                        "peak_depth": loc_depth_s,
                    }

        if best_seg_hit is None:
            continue

        peak_depth = best_seg_hit["peak_depth"]
        all_peaks: list[tuple[float, float, dict[str, Any], int]] = []
        for sc in seg_scans:
            seg = sc["seg"]
            seg_peaks = find_dip_peaks(
                seg["t"],
                sc["depth_series"],
                seg["bad"],
                min_depth=0.55 * peak_depth,
                min_sep_days=min_sep_days,
            )
            for l_idx, t_pk, d_pk in seg_peaks:
                all_peaks.append((t_pk, d_pk, seg, l_idx))

        if not all_peaks:
            continue

        # Sort by time and deduplicate any peaks within min_sep_days across adjacent segments
        all_peaks.sort(key=lambda item: item[0])
        merged_peaks: list[tuple[float, float, dict[str, Any], int]] = []
        for pk in all_peaks:
            if merged_peaks and abs(pk[0] - merged_peaks[-1][0]) < min_sep_days:
                if pk[1] > merged_peaks[-1][1]:
                    merged_peaks[-1] = pk
            else:
                merged_peaks.append(pk)

        if len(merged_peaks) >= 2:
            # Promote multi-dip event to MULTI-TRANSIT evaluation
            dip_times = [p[0] for p in merged_peaks]
            diffs = np.diff(dip_times)
            cand_periods = []
            for d_val in (float(np.median(diffs)), float(np.min(diffs))):
                for div in (1, 2, 3):
                    p_try = d_val / div
                    if 0.50 <= p_try <= 0.98 * span_days:
                        cand_periods.append(p_try)

            best_promoted = None
            for p_try in cand_periods:
                ev = _evaluate_bls_period(t_clean, f_clean, bls, p_try, durs_all)
                if (
                    ev["n_transits"] >= 2
                    and ev["snr"] >= 8.0
                    and 0.0005 <= ev["depth"] <= 0.030
                ):
                    if best_promoted is None or ev["snr"] > best_promoted["snr"]:
                        best_promoted = ev

            if best_promoted is not None:
                ref_hr = _refine_transit_duration_hr(
                    t_clean,
                    f_clean,
                    best_promoted["epoch_btjd"],
                    best_promoted["dur_d"] * 24.0,
                    cadence_days,
                    period_d=best_promoted["period_d"],
                )
                best_promoted["dur_d"] = ref_hr / 24.0
                ed_hr, gp_hr = _dip_edge_gap_stats(
                    t,
                    edge_dist_hr,
                    min_gap_dist_hr,
                    bad,
                    best_promoted["epoch_btjd"],
                    best_promoted["dur_d"],
                    period_d=best_promoted["period_d"],
                )
                cand_obj = _build_candidate_dict(
                    stitched,
                    transit_type="MULTI-TRANSIT",
                    n_transits=best_promoted["n_transits"],
                    period_d=best_promoted["period_d"],
                    epoch_btjd=best_promoted["epoch_btjd"],
                    duration_hr=best_promoted["dur_d"] * 24.0,
                    depth=best_promoted["depth"],
                    depth_err=best_promoted["depth_err"],
                    snr=best_promoted["snr"],
                    bls_sde=np.nan,
                    edge_dist_hr_val=ed_hr,
                    min_gap_dist_hr_val=gp_hr,
                )
                cand_obj["_half_empty"] = (best_promoted["n_odd"] < 3) or (best_promoted["n_even"] < 3)
                if box_cand is None or cand_obj["snr"] > box_cand["snr"]:
                    box_cand = cand_obj
        else:
            t0, _, seg_pk, idx_pk = merged_peaks[0]
            ed_val = float(seg_pk["edge_dist_hr"][idx_pk])
            gp_val = float(seg_pk["min_gap_dist_hr"][idx_pk])
            if ed_val < 18.0 or gp_val < 12.0:
                continue

            t_seg_clean = seg_pk["t"][~seg_pk["bad"]]
            f_seg_clean = seg_pk["det_flux"][~seg_pk["bad"]]
            cad_seg = float(seg_pk["cadence_days"])
            ref_dur_hr = _refine_transit_duration_hr(
                t_seg_clean,
                f_seg_clean,
                t0,
                dur_hr,
                cad_seg,
                period_d=None,
            )
            ref_dur_days = ref_dur_hr / 24.0

            in_tr = np.abs(t_seg_clean - t0) <= 0.45 * ref_dur_days
            oot_tr = (np.abs(t_seg_clean - t0) > 1.2 * ref_dur_days) & (
                np.abs(t_seg_clean - t0) <= max(1.0, 3.5 * ref_dur_days)
            )
            if int(np.sum(in_tr)) < 5 or int(np.sum(oot_tr)) < 20:
                continue

            oot_med_loc = float(np.median(f_seg_clean[oot_tr]))
            oot_sig_loc = 1.4826 * float(np.median(np.abs(f_seg_clean[oot_tr] - oot_med_loc)))
            depth_loc = float(oot_med_loc - np.mean(f_seg_clean[in_tr]))
            depth_err_loc = float(oot_sig_loc / np.sqrt(np.sum(in_tr))) if oot_sig_loc > 0.0 else np.nan
            snr_loc = (
                float(depth_loc / depth_err_loc)
                if (np.isfinite(depth_err_loc) and depth_err_loc > 0.0)
                else best_seg_hit["local_snr"]
            )
            if not (0.0005 <= depth_loc <= 0.030) or snr_loc < 9.0:
                continue

            cand_obj = _build_candidate_dict(
                stitched,
                transit_type="SINGLE-TRANSIT",
                n_transits=1,
                period_d=np.nan,
                epoch_btjd=t0,
                duration_hr=ref_dur_hr,
                depth=depth_loc,
                depth_err=depth_err_loc,
                snr=snr_loc,
                bls_sde=np.nan,
                edge_dist_hr_val=ed_val,
                min_gap_dist_hr_val=gp_val,
            )
            if box_cand is None or cand_obj["snr"] > box_cand["snr"]:
                box_cand = cand_obj

    if bls_cand is not None and box_cand is not None:
        bls_half_empty = bool(bls_cand.pop("_half_empty", False))
        box_half_empty = bool(box_cand.pop("_half_empty", False))
        if (
            box_cand["transit_type"] == "MULTI-TRANSIT"
            and bls_half_empty
            and not box_half_empty
        ):
            return box_cand
        return bls_cand
    if bls_cand is not None:
        bls_cand.pop("_half_empty", None)
        return bls_cand
    if box_cand is not None:
        box_cand.pop("_half_empty", None)
        return box_cand
    return None
