"""Headless diagnostic plotting for QLP light curves and TESSCut difference images."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import configure_environment

configure_environment()

import matplotlib

matplotlib.use("Agg", force=True)

import matplotlib.pyplot as plt
import numpy as np


def _to_float(val: Any) -> float:
    try:
        v = float(val)
        return v if np.isfinite(v) else float("nan")
    except (TypeError, ValueError):
        return float("nan")


def _extract_lc_arrays(lc_bundle: dict[str, Any]) -> dict[str, np.ndarray]:
    """Extract sorted stitched arrays from lc_bundle (either direct arrays or segments list)."""
    if lc_bundle is None:
        raise ValueError("lc_bundle is required for plotting")

    if "t" in lc_bundle and "det_flux" in lc_bundle:
        t = np.asarray(lc_bundle["t"], dtype=float)
        det_flux = np.asarray(lc_bundle["det_flux"], dtype=float)
        n = len(t)
        sap_flux = np.asarray(lc_bundle.get("sap_flux", np.full(n, np.nan)), dtype=float)
        bkg = np.asarray(lc_bundle.get("bkg", np.full(n, np.nan)), dtype=float)
        sap_x = np.asarray(lc_bundle.get("sap_x", np.full(n, np.nan)), dtype=float)
        sap_y = np.asarray(lc_bundle.get("sap_y", np.full(n, np.nan)), dtype=float)
        bad = np.asarray(lc_bundle.get("bad", np.zeros(n, dtype=bool)), dtype=bool)
        order = np.argsort(t)
        return {
            "t": t[order],
            "det_flux": det_flux[order],
            "sap_flux": sap_flux[order],
            "bkg": bkg[order],
            "sap_x": sap_x[order],
            "sap_y": sap_y[order],
            "bad": bad[order],
        }

    segments = lc_bundle.get("segments") or []
    if not segments:
        raise ValueError("lc_bundle contains neither stitched arrays nor segments")

    t_parts, det_parts, sap_parts, bkg_parts, sx_parts, sy_parts, bad_parts = (
        [], [], [], [], [], [], []
    )
    for seg in segments:
        ts = np.asarray(seg["t"], dtype=float)
        n = len(ts)
        t_parts.append(ts)
        det_parts.append(np.asarray(seg["det_flux"], dtype=float))
        sap_parts.append(np.asarray(seg.get("sap_flux", np.full(n, np.nan)), dtype=float))
        bkg_parts.append(np.asarray(seg.get("bkg", np.full(n, np.nan)), dtype=float))
        sx_parts.append(np.asarray(seg.get("sap_x", np.full(n, np.nan)), dtype=float))
        sy_parts.append(np.asarray(seg.get("sap_y", np.full(n, np.nan)), dtype=float))
        bad_parts.append(np.asarray(seg.get("bad", np.zeros(n, dtype=bool)), dtype=bool))

    t = np.concatenate(t_parts)
    order = np.argsort(t)
    return {
        "t": t[order],
        "det_flux": np.concatenate(det_parts)[order],
        "sap_flux": np.concatenate(sap_parts)[order],
        "bkg": np.concatenate(bkg_parts)[order],
        "sap_x": np.concatenate(sx_parts)[order],
        "sap_y": np.concatenate(sy_parts)[order],
        "bad": np.concatenate(bad_parts)[order],
    }


def _bin_profile(x: np.ndarray, y: np.ndarray, bin_edges: np.ndarray) -> tuple[list[float], list[float]]:
    bx: list[float] = []
    by: list[float] = []
    finite = np.isfinite(x) & np.isfinite(y)
    if not np.any(finite):
        return bx, by
    xf, yf = x[finite], y[finite]
    for b0, b1 in zip(bin_edges[:-1], bin_edges[1:]):
        m = (xf >= b0) & (xf < b1)
        if np.sum(m) >= 1:
            bx.append(0.5 * float(b0 + b1))
            by.append(float(np.median(yf[m])))
    return bx, by


def make_4panel_lc_plot(
    cand: dict[str, Any],
    lc_bundle: dict[str, Any],
    out_path: str | Path,
) -> Path:
    """Render a 4-panel QLP diagnostic transit light-curve PNG."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    arr = _extract_lc_arrays(lc_bundle)
    t = arr["t"]
    det = arr["det_flux"]
    sap = arr["sap_flux"]
    bkg = arr["bkg"]
    sap_x = arr["sap_x"]
    sap_y = arr["sap_y"]
    bad = arr["bad"]

    good = (~bad) & np.isfinite(t) & np.isfinite(det)
    t_c = t[good]
    det_c = det[good]
    sap_c = sap[good]
    bkg_c = bkg[good]
    sx_c = sap_x[good]
    sy_c = sap_y[good]

    tic = cand.get("tic", "UNKNOWN")
    sectors = cand.get("sectors", "")
    ttype = str(cand.get("transit_type", "SINGLE-TRANSIT"))
    p_d = _to_float(cand.get("period_d"))
    t0 = _to_float(cand.get("epoch_btjd"))
    dur_hr = _to_float(cand.get("duration_hr"))
    if not np.isfinite(dur_hr) or dur_hr <= 0:
        dur_hr = 2.0
    depth_ppm = _to_float(cand.get("depth_ppm"))
    snr = _to_float(cand.get("snr"))
    rp_rearth = _to_float(cand.get("rp_rearth"))
    ra_deg = _to_float(cand.get("ra_deg", cand.get("ra")))
    dec_deg = _to_float(cand.get("dec_deg", cand.get("dec")))
    tmag = _to_float(cand.get("tmag"))
    teff = _to_float(cand.get("teff"))
    rstar = _to_float(cand.get("radius_rsun"))

    is_multi = (ttype != "SINGLE-TRANSIT") and np.isfinite(p_d) and p_d > 0 and np.isfinite(t0)
    win_hr = max(6.0, 4.0 * dur_hr)

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.0))
    p_label = f"P={p_d:.5f}d" if is_multi else "SINGLE-TRANSIT"
    rp_str = f"{rp_rearth:.1f} Re" if np.isfinite(rp_rearth) else "Rp=N/A"
    tpf_str = f"{cand.get('tpf_flag', 'N/A')} ({_to_float(cand.get('tpf_offset_px')):.2f}px, SNR={_to_float(cand.get('tpf_diff_snr')):.1f})"
    fig.suptitle(
        f"TIC {tic} [S{sectors}, {p_label}] | RA={ra_deg:.4f}, Dec={dec_deg:.4f} | "
        f"T={tmag:.2f}, Teff={teff:.0f}K, R*={rstar:.2f} Rsun, Rp={rp_str}\n"
        f"Status={cand.get('vet_status', 'N/A')} (score={_to_float(cand.get('clean_score')):.1f}) | "
        f"TPF={tpf_str} | SIMBAD={str(cand.get('simbad_otype', '')) or cand.get('simbad_status', 'N/A')}",
        fontsize=9.5,
        fontweight="bold",
    )

    # Panel 1: Full detrended & SAP light curve with transit markers
    ax = axes[0, 0]
    if len(t_c) > 0:
        ax.scatter(t_c, det_c, s=1.5, c="black", alpha=0.45, label="DET_FLUX")
        sap_fin = np.isfinite(sap_c)
        if np.any(sap_fin):
            sap_med = float(np.nanmedian(sap_c[sap_fin]))
            offset = 0.015
            ax.scatter(
                t_c[sap_fin],
                sap_c[sap_fin] - sap_med + 1.0 - offset,
                s=1.2,
                c="darkorange",
                alpha=0.25,
                label=f"SAP_FLUX (-{offset:.3f})",
            )
        if np.isfinite(t0):
            if is_multi:
                n_lo = int(np.floor((t_c.min() - t0) / p_d))
                n_hi = int(np.ceil((t_c.max() - t0) / p_d))
                for k in range(n_lo, n_hi + 1):
                    tk = t0 + k * p_d
                    if t_c.min() <= tk <= t_c.max():
                        ax.axvline(tk, color="crimson", lw=0.9, ls="--", alpha=0.75)
            else:
                ax.axvline(t0, color="crimson", lw=1.2, ls="--", alpha=0.85)
    ax.set_title(
        f"Full Detrended & SAP LC | Depth={depth_ppm:.0f} ppm, SNR={snr:.1f}, N_tr={cand.get('n_transits', 1)}",
        fontsize=9.0,
    )
    ax.set_xlabel("Time (BTJD)", fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Phase / time offset coordinate for Panels 2-4
    if len(t_c) > 0 and np.isfinite(t0):
        if is_multi:
            x_hr = (((t_c - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
            xlabel = "Hours from Mid-Transit (Phase-Folded)"
            cycle = np.round((t_c - t0) / p_d).astype(int)
        else:
            x_hr = (t_c - t0) * 24.0
            xlabel = "Hours from Mid-Transit (Single Event)"
            cycle = np.zeros(len(t_c), dtype=int)
        zm = np.abs(x_hr) <= win_hr
    else:
        x_hr = np.array([])
        xlabel = "Hours from Mid-Transit"
        cycle = np.array([], dtype=int)
        zm = np.array([], dtype=bool)

    dt_pos = np.diff(t_c)
    dt_pos = dt_pos[(dt_pos > 0) & (dt_pos < 0.04)] if len(dt_c := t_c) > 1 else np.array([0.002315])
    cadence_hr = float(np.median(dt_pos)) * 24.0 if len(dt_pos) > 0 else 0.0556
    bin_w_hr = max(0.25, 2.0 * cadence_hr)
    bins = np.arange(-win_hr, win_hr + bin_w_hr, bin_w_hr)

    # Panel 2: Phase-folded / zoomed transit with DET vs SAP binned overlay
    ax = axes[0, 1]
    if np.any(zm):
        ax.scatter(x_hr[zm], det_c[zm], s=4, c="steelblue", alpha=0.35, label="DET cadences")
        bx, by = _bin_profile(x_hr[zm], det_c[zm], bins)
        if bx:
            ax.plot(bx, by, c="crimson", lw=2.0, label="DET binned")
        if np.any(np.isfinite(sap_c[zm])):
            bx_s, by_s = _bin_profile(x_hr[zm], sap_c[zm], bins)
            if bx_s:
                ax.plot(bx_s, by_s, c="darkorange", lw=1.6, ls="--", label="SAP binned")
        if is_multi:
            odd_m = zm & ((cycle % 2) != 0)
            even_m = zm & ((cycle % 2) == 0)
            bx_o, by_o = _bin_profile(x_hr[odd_m], det_c[odd_m], bins)
            bx_e, by_e = _bin_profile(x_hr[even_m], det_c[even_m], bins)
            if bx_o:
                ax.plot(bx_o, by_o, c="navy", lw=1.1, ls=":", alpha=0.85, label="Odd binned")
            if bx_e:
                ax.plot(bx_e, by_e, c="teal", lw=1.1, ls="-.", alpha=0.85, label="Even binned")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    if np.isfinite(depth_ppm):
        ax.axhline(1.0 - depth_ppm / 1e6, color="darkgreen", lw=0.9, ls="--", alpha=0.75)
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(
        f"Transit Profile | SAP={_to_float(cand.get('sap_depth_ppm')):.0f}ppm ({_to_float(cand.get('sap_depth_sig')):.1f}sig, "
        f"ratio={_to_float(cand.get('sap_det_ratio')):.2f}) | V={_to_float(cand.get('v_ratio')):.2f}, Sym={_to_float(cand.get('sym_ratio')):.2f}",
        fontsize=8.6,
    )
    ax.set_xlabel(xlabel, fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.2, loc="lower right")

    # Panel 3: Background & QLP centroid diagnostics
    ax = axes[1, 0]
    has_bkg = np.any(zm) and np.any(np.isfinite(bkg_c[zm]))
    has_cen = np.any(zm) and np.any(np.isfinite(sx_c[zm])) and np.any(np.isfinite(sy_c[zm]))
    if has_cen:
        ax.scatter(x_hr[zm], sx_c[zm], s=4, c="teal", alpha=0.45, label="SAP_X (px)")
        ax.scatter(x_hr[zm], sy_c[zm], s=4, c="purple", alpha=0.45, label="SAP_Y (px)")
        ax.axhline(0.0, color="gray", lw=0.8, ls=":")
        ax.set_ylabel("Centroid Offset (px)", fontsize=8.5)
    else:
        ax.set_ylabel("Centroid (N/A)", fontsize=8.5)

    if has_bkg:
        ax_bkg = ax.twinx() if has_cen else ax
        bx_b, by_b = _bin_profile(x_hr[zm], bkg_c[zm], bins)
        ax_bkg.scatter(x_hr[zm], bkg_c[zm], s=3, c="forestgreen", alpha=0.25, label="SAP_BKG")
        if bx_b:
            ax_bkg.plot(bx_b, by_b, c="darkgreen", lw=1.4, label="BKG binned")
        ax_bkg.set_ylabel("SAP_BKG (e-/s)", fontsize=8.5, color="darkgreen")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(
        f"BKG & Centroid | bkg_sig={_to_float(cand.get('bkg_sig')):+.2f} (peak={_to_float(cand.get('bkg_peak_sig')):.2f}) | "
        f"dR={_to_float(cand.get('sap_centroid_px')):.3f}px ({_to_float(cand.get('sap_centroid_sig')):.1f}sig)",
        fontsize=8.5,
    )
    ax.set_xlabel(xlabel, fontsize=8.5)
    if has_cen:
        ax.legend(fontsize=7.2, loc="upper left")

    # Panel 4: Local context / Odd-Even + Vetting Summary
    ax = axes[1, 1]
    if is_multi and np.any(zm):
        odd_m = zm & ((cycle % 2) != 0)
        even_m = zm & ((cycle % 2) == 0)
        bx_o, by_o = _bin_profile(x_hr[odd_m], det_c[odd_m], bins)
        bx_e, by_e = _bin_profile(x_hr[even_m], det_c[even_m], bins)
        if bx_o:
            ax.plot(bx_o, by_o, marker="o", ms=3, lw=1.5, c="navy", label="Odd transits")
        if bx_e:
            ax.plot(bx_e, by_e, marker="s", ms=3, lw=1.5, c="darkorange", label="Even transits")
        ax.axhline(1.0, color="gray", lw=0.8, ls=":")
        ax.legend(fontsize=7.5, loc="lower left")
        ax.set_xlabel(xlabel, fontsize=8.5)
        ax.set_ylabel("Normalized Flux", fontsize=8.5)
        ax.set_title(
            f"Odd/Even & Secondary | OE_diff={_to_float(cand.get('odd_even_diff_frac')):.2f} "
            f"({_to_float(cand.get('odd_even_sig')):.1f}sig) | Sec@0.5={_to_float(cand.get('sec_snr')):.1f}sig",
            fontsize=8.5,
        )
    else:
        if len(t_c) > 0 and np.isfinite(t0):
            ctx = np.abs(t_c - t0) <= 2.5
            if np.any(ctx):
                ax.scatter(t_c[ctx], det_c[ctx], s=4, c="black", alpha=0.45)
            ax.axvline(t0, color="crimson", lw=1.0, ls="--")
            ax.axhline(1.0, color="gray", lw=0.8, ls=":")
        ax.set_xlabel("Time (BTJD)", fontsize=8.5)
        ax.set_ylabel("Normalized Flux", fontsize=8.5)
        ax.set_title(
            f"Local +/-2.5d Context | OOT_sig={_to_float(cand.get('oot_sigma_ppm')):.0f}ppm | "
            f"Edge={_to_float(cand.get('edge_dist_hr')):.1f}h, Gap={_to_float(cand.get('min_gap_dist_hr')):.1f}h",
            fontsize=8.5,
        )

    summary_lines = [
        f"VET: {cand.get('vet_status', 'N/A')} | Score: {_to_float(cand.get('clean_score')):.1f}",
        f"Gaia: RUWE={_to_float(cand.get('gaia_ruwe')):.2f}, MG={_to_float(cand.get('gaia_mg')):.2f}, NB21={cand.get('gaia_bright_nb_21arcsec', 'N/A')}",
        f"ExoFOP: {cand.get('exofop_status', 'N/A')}",
        f"Rejects: {cand.get('reject_reasons', '') or 'NONE'}",
    ]
    ax.text(
        0.02,
        0.03,
        "\n".join(summary_lines),
        transform=ax.transAxes,
        fontsize=7.3,
        verticalalignment="bottom",
        bbox={"boxstyle": "round,pad=0.35", "facecolor": "ivory", "alpha": 0.88, "edgecolor": "gray"},
    )

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def make_tpf_diff_plot(
    diff_result: dict[str, Any],
    cand: dict[str, Any],
    gaia_df: Any,
    out_path: str | Path,
) -> Path:
    """Render Out-of-Transit and Out-minus-In TPF difference-image diagnostic PNG."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    oot_img = np.asarray(diff_result["oot_img"], dtype=float)
    diff_img = np.asarray(diff_result["diff_img"], dtype=float)
    wcs = diff_result["wcs"]
    H, W = diff_img.shape
    aperture = diff_result.get("aperture")
    if aperture is None:
        aperture = np.ones((H, W), dtype=int)
    else:
        aperture = np.asarray(aperture, dtype=int)

    tgt_col = _to_float(diff_result.get("tgt_col"))
    tgt_row = _to_float(diff_result.get("tgt_row"))
    cent_c = _to_float(diff_result.get("cent_c"))
    cent_r = _to_float(diff_result.get("cent_r"))
    offset_px = _to_float(diff_result.get("tpf_offset_px"))
    offset_arcsec = _to_float(diff_result.get("tpf_offset_arcsec"))
    diff_snr = _to_float(diff_result.get("tpf_diff_snr"))
    tpf_flag = str(diff_result.get("tpf_flag", "N/A"))
    tpf_sec = diff_result.get("tpf_sector", cand.get("tpf_sector", ""))
    tic = cand.get("tic", "UNKNOWN")

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2))
    fig.suptitle(
        f"TIC {tic} (S{tpf_sec}) TESSCut Difference-Image | "
        f"Offset = {offset_px:.2f} px ({offset_arcsec:.1f}\") | SNR = {diff_snr:.1f} => {tpf_flag}",
        fontsize=10.5,
        fontweight="bold",
        color="darkgreen" if tpf_flag == "ON-TARGET" else "crimson",
    )

    ap_mask = (aperture & 2) > 0
    has_spoc_ap = bool(np.any(ap_mask))

    for ax, img, title, cmap in [
        (axes[0], oot_img, "Out-of-Transit Median Image (e-/s)", "viridis"),
        (axes[1], diff_img, "Out - In Transit Difference Image (e-/s)", "inferno"),
    ]:
        im = ax.imshow(img, origin="lower", cmap=cmap, aspect="equal")
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

        if has_spoc_ap:
            for r_i in range(ap_mask.shape[0]):
                for c_i in range(ap_mask.shape[1]):
                    if ap_mask[r_i, c_i]:
                        rect = plt.Rectangle(
                            (c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.1, alpha=0.85
                        )
                        ax.add_patch(rect)
        elif np.isfinite(tgt_col) and np.isfinite(tgt_row):
            circ = plt.Circle(
                (tgt_col, tgt_row),
                radius=2.5,
                fill=False,
                ec="cyan",
                lw=1.5,
                ls="--",
                label="QLP r=2.5px aperture",
            )
            ax.add_patch(circ)

        if gaia_df is not None and hasattr(gaia_df, "empty") and not gaia_df.empty:
            if "ra" in gaia_df.columns and "dec" in gaia_df.columns and wcs is not None:
                g_sub = gaia_df
                if "phot_g_mean_mag" in g_sub.columns:
                    g_sub = g_sub[np.isfinite(g_sub["phot_g_mean_mag"]) & (g_sub["phot_g_mean_mag"] < 18.0)]
                if not g_sub.empty:
                    coords = np.column_stack([
                        np.asarray(g_sub["ra"], dtype=float),
                        np.asarray(g_sub["dec"], dtype=float),
                    ])
                    finite_c = np.all(np.isfinite(coords), axis=1)
                    if np.any(finite_c):
                        g_pix = wcs.all_world2pix(coords[finite_c], 0)
                        in_box = (
                            (g_pix[:, 0] >= -0.5)
                            & (g_pix[:, 0] <= W - 0.5)
                            & (g_pix[:, 1] >= -0.5)
                            & (g_pix[:, 1] <= H - 0.5)
                        )
                        if np.any(in_box):
                            ax.scatter(
                                g_pix[in_box, 0],
                                g_pix[in_box, 1],
                                s=32,
                                facecolors="none",
                                edgecolors="white",
                                lw=1.1,
                                label="Gaia DR3 (G<18)",
                            )

        if np.isfinite(tgt_col) and np.isfinite(tgt_row):
            ax.scatter(
                [tgt_col],
                [tgt_row],
                marker="+",
                s=160,
                c="lime",
                lw=2.2,
                label="Target TIC",
            )
        if np.isfinite(cent_c) and np.isfinite(cent_r):
            ax.scatter(
                [cent_c],
                [cent_r],
                marker="x",
                s=110,
                c="red",
                lw=2.0,
                label=f"Diff Centroid ({offset_px:.2f} px)",
            )

        ax.set_xlim(-0.5, W - 0.5)
        ax.set_ylim(-0.5, H - 0.5)
        ax.set_title(title, fontsize=9.5)
        ax.set_xlabel("Cutout Column (px)")
        ax.set_ylabel("Cutout Row (px)")
        ax.legend(fontsize=7.3, loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out
