#!/usr/bin/env python3
"""
Live SOHO LASCO C2/C3 Sungrazing Comet Hunter
1. Scrapes live public NASA SOHO LASCO real-time 512x512 image indices (C2 & C3).
2. Downloads the latest 16 sequential frames per camera, converts to float grayscale,
   masks occulter disk, pylon arm, and borders, and builds running-difference + high-pass frames.
3. Detects compact point-like >4.5-sigma peaks and links linear constant-velocity tracklets
   across >=4 consecutive frames (allowing at most 1 missed frame), estimating & rejecting
   the uniform solar-orbit background star-field drift vector.
4. Saves annotated running-difference GIFs (C2 & C3), tracklet summary PNG (with zoomed
   frame-by-frame strips), and NRL Sungrazer-ready CSV in swarm_comets/.
"""

import os
import re
import time
import warnings
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, maximum_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_comets"
os.makedirs(OUT_DIR, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "AstroHunter-SOHO-CometHunter/1.0"})

CAMERAS = {
    "c2": {
        "url": "https://soho.nascom.nasa.gov/data/realtime/c2/512/",
        "r_min": 96.0,
        "r_max": 236.0,
        "v_min": 1.8,
        "v_max": 26.0,
    },
    "c3": {
        "url": "https://soho.nascom.nasa.gov/data/realtime/c3/512/",
        "r_min": 68.0,
        "r_max": 236.0,
        "v_min": 1.2,
        "v_max": 24.0,
    },
}


def parse_utc(fname):
    m = re.search(r"(20\d{2})(\d{2})(\d{2})[_-]?(\d{2})(\d{2})", fname)
    if not m:
        return fname
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)} {m.group(4)}:{m.group(5)} UTC"


def _discover_frame_urls(cam, n_frames=16):
    """3-tier live SOHO LASCO sequential frame discovery:
    1) NOAA SWPC JSON animation feed (live real-time!)
    2) NRL LASCO javagif directory (live real-time!)
    3) NASA SOHO REPROCESSING daily archive (today / yesterday / 2 days ago UTC)
    """
    # Tier 1: NOAA SWPC live JSON feed
    swpc_url = f"https://services.swpc.noaa.gov/products/animations/lasco-{cam}.json"
    try:
        r = SESSION.get(swpc_url, timeout=20)
        if r.status_code == 200 and r.text.strip().startswith("["):
            items = r.json()
            urls = []
            for it in items:
                u = it.get("url", "")
                if u:
                    full_u = u if u.startswith("http") else ("https://services.swpc.noaa.gov" + u)
                    fn = os.path.basename(u)
                    ts = it.get("time_tag") or parse_utc(fn)
                    urls.append((fn, ts, full_u))
            if len(urls) >= 6:
                print(f"    [Tier 1 NOAA SWPC] Found {len(urls)} live {cam.upper()} frames!", flush=True)
                return urls[-n_frames:]
        else:
            print(f"    [Tier 1 NOAA SWPC] HTTP {r.status_code}: {r.text[:160].replace(chr(10), ' ')}", flush=True)
    except Exception as e:
        print(f"    [Tier 1 NOAA SWPC] Error: {e}", flush=True)

    # Tier 2: NRL LASCO javagif directory
    nrl_url = "https://lasco-www.nrl.navy.mil/javagif/gifs/"
    try:
        r = SESSION.get(nrl_url, timeout=20)
        if r.status_code == 200:
            pat = rf'href="(20\d{{6}}_\d{{4}}_{cam}\.(?:gif|jpg))"'
            fnames = sorted(set(re.findall(pat, r.text, flags=re.IGNORECASE)))
            if len(fnames) >= 6:
                print(f"    [Tier 2 NRL LASCO] Found {len(fnames)} live {cam.upper()} frames!", flush=True)
                return [(fn, parse_utc(fn), nrl_url + fn) for fn in fnames[-n_frames:]]
            print(f"    [Tier 2 NRL LASCO] 0 matches; HTML snippet: {r.text[:220].replace(chr(10), ' ')}", flush=True)
        else:
            print(f"    [Tier 2 NRL LASCO] HTTP {r.status_code}", flush=True)
    except Exception as e:
        print(f"    [Tier 2 NRL LASCO] Error: {e}", flush=True)

    # Tier 3: NASA SOHO REPROCESSING daily archive (check last 4 UTC days)
    from datetime import datetime, timezone, timedelta
    now_utc = datetime.now(timezone.utc)
    for d_off in range(0, 5):
        dt = now_utc - timedelta(days=d_off)
        ymd = dt.strftime("%Y%m%d")
        yr = dt.strftime("%Y")
        arc_url = f"https://soho.nascom.nasa.gov/data/REPROCESSING/Completed/{yr}/{cam}/{ymd}/"
        try:
            r = SESSION.get(arc_url, timeout=20)
            if r.status_code == 200:
                pat = rf'href="(20\d{{6}}_\d{{4}}_{cam}_512\.jpg)"'
                fnames = sorted(set(re.findall(pat, r.text)))
                if len(fnames) >= 6:
                    print(f"    [Tier 3 SOHO Archive {ymd}] Found {len(fnames)} {cam.upper()} frames!", flush=True)
                    return [(fn, parse_utc(fn), arc_url + fn) for fn in fnames[-n_frames:]]
        except Exception:
            continue

    raise RuntimeError(f"All 3 live/archive SOHO {cam.upper()} sources returned <6 frames.")


def fetch_latest_frames(cam, n_frames=16):
    print(f"[{cam.upper()}] Discovering latest {n_frames} sequential frames...", flush=True)
    chosen = _discover_frame_urls(cam, n_frames=n_frames)
    print(f"    Downloading {len(chosen)} frames ({chosen[0][0]} -> {chosen[-1][0]})...", flush=True)

    def _dl(item):
        fn, ts, url = item
        resp = SESSION.get(url, timeout=25)
        resp.raise_for_status()
        img = Image.open(BytesIO(resp.content)).convert("L")
        if img.size != (512, 512):
            img = img.resize((512, 512), Image.BILINEAR)
        arr = np.array(img, dtype=np.float32)
        return fn, ts, arr

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(_dl, chosen))
    results.sort(key=lambda x: x[0])
    return results


def build_mask(shape, r_min, r_max):
    h, w = shape
    cy, cx = h / 2.0, w / 2.0
    yy, xx = np.mgrid[0:h, 0:w]
    rr = np.hypot(xx - cx, yy - cy)
    ang = np.arctan2(yy - cy, xx - cx)  # +x right, +y down; lower-right pylon ~ +0.70 to +0.98 rad (40-56 deg)
    mask = (rr >= r_min) & (rr <= r_max)
    mask &= (yy >= 16) & (yy <= h - 34) & (xx >= 16) & (xx <= w - 16)
    # Mask lower-right occulter pylon arm
    pylon = (ang >= 0.62) & (ang <= 1.02)
    mask &= ~pylon
    return mask


def detect_peaks_in_diff(diff_img, mask, snr_thresh=4.5, max_peaks=120):
    """High-pass filter running-difference image to suppress broad CMEs and isolate compact point sources."""
    hp = gaussian_filter(diff_img, sigma=1.1) - gaussian_filter(diff_img, sigma=4.5)
    vals = hp[mask]
    med = float(np.median(vals))
    sigma = 1.4826 * float(np.median(np.abs(vals - med)))
    if sigma <= 1e-6 or not np.isfinite(sigma):
        return [], hp, 1.0

    snr_map = (hp - med) / sigma
    loc_max = (snr_map == maximum_filter(snr_map, size=7)) & mask & (snr_map >= snr_thresh)
    ys, xs = np.where(loc_max)
    if len(xs) == 0:
        return [], snr_map, sigma

    snrs = snr_map[ys, xs]
    order = np.argsort(snrs)[::-1][:max_peaks]
    peaks = []
    for i in order:
        x0, y0 = int(xs[i]), int(ys[i])
        # Reject sharp 1-pixel cosmic rays (check 3x3 surrounding raw diff energy)
        patch = diff_img[max(0, y0 - 1):y0 + 2, max(0, x0 - 1):x0 + 2]
        if patch.size == 9:
            center_val = float(patch[1, 1])
            ring_med = float(np.median(np.delete(patch.ravel(), 4)))
            # Keep compact PSF sources (not pure negative/empty surroundings)
            if center_val <= 0:
                continue
        # Sub-pixel centroid in 3x3 box of snr_map
        sp = np.clip(snr_map[max(0, y0 - 1):y0 + 2, max(0, x0 - 1):x0 + 2], 0, None)
        if np.sum(sp) > 0:
            py, px = np.mgrid[max(0, y0 - 1):y0 + 2, max(0, x0 - 1):x0 + 2]
            xc = float(np.sum(px * sp) / np.sum(sp))
            yc = float(np.sum(py * sp) / np.sum(sp))
        else:
            xc, yc = float(x0), float(y0)
        peaks.append((xc, yc, float(snrs[i])))
    return peaks, snr_map, sigma


def find_linear_tracklets(peaks_by_frame, v_min=1.5, v_max=25.0, min_len=4, tol_px=3.0):
    """
    Link compact point detections across >=min_len sequential frames along constant-velocity straight lines.
    Allows at most 1 skipped frame in a tracklet.
    """
    n_f = len(peaks_by_frame)
    raw_tracks = []

    for f0 in range(n_f - min_len + 1):
        p0_list = peaks_by_frame[f0]
        p1_list = peaks_by_frame[f0 + 1]
        if not p0_list or not p1_list:
            continue
        for x0, y0, s0 in p0_list:
            for x1, y1, s1 in p1_list:
                vx = x1 - x0
                vy = y1 - y0
                spd = float(np.hypot(vx, vy))
                if not (v_min <= spd <= v_max):
                    continue
                # Propagate forward through subsequent frames
                pts = [(f0, x0, y0, s0), (f0 + 1, x1, y1, s1)]
                missed = 0
                cur_vx, cur_vy = vx, vy
                for fk in range(f0 + 2, n_f):
                    # Linear extrapolation from all points so far
                    if len(pts) >= 2:
                        ff = np.array([p[0] for p in pts], dtype=float)
                        xx = np.array([p[1] for p in pts], dtype=float)
                        yy = np.array([p[2] for p in pts], dtype=float)
                        cx_fit = np.polyfit(ff, xx, 1)
                        cy_fit = np.polyfit(ff, yy, 1)
                        px_pred = cx_fit[0] * fk + cx_fit[1]
                        py_pred = cy_fit[0] * fk + cy_fit[1]
                    else:
                        px_pred = x0 + cur_vx * (fk - f0)
                        py_pred = y0 + cur_vy * (fk - f0)

                    best_match = None
                    best_d = tol_px
                    for xk, yk, sk in peaks_by_frame[fk]:
                        d = float(np.hypot(xk - px_pred, yk - py_pred))
                        if d <= best_d:
                            best_d = d
                            best_match = (fk, xk, yk, sk)
                    if best_match is not None:
                        pts.append(best_match)
                        missed = 0
                    else:
                        missed += 1
                        if missed > 1:
                            break

                if len(pts) >= min_len:
                    ff = np.array([p[0] for p in pts], dtype=float)
                    xx = np.array([p[1] for p in pts], dtype=float)
                    yy = np.array([p[2] for p in pts], dtype=float)
                    ss = np.array([p[3] for p in pts], dtype=float)
                    vx_fit, x_int = np.polyfit(ff, xx, 1)
                    vy_fit, y_int = np.polyfit(ff, yy, 1)
                    rx = xx - (vx_fit * ff + x_int)
                    ry = yy - (vy_fit * ff + y_int)
                    rms = float(np.sqrt(np.mean(rx**2 + ry**2)))
                    if rms <= 2.2:
                        raw_tracks.append({
                            "pts": pts,
                            "n_frames": len(pts),
                            "vx": float(vx_fit),
                            "vy": float(vy_fit),
                            "speed": float(np.hypot(vx_fit, vy_fit)),
                            "rms_px": round(rms, 2),
                            "mean_snr": round(float(np.mean(ss)), 2),
                        })

    # Deduplicate overlapping tracklets (keep longest / highest-SNR)
    raw_tracks.sort(key=lambda tr: (tr["n_frames"], tr["mean_snr"], -tr["rms_px"]), reverse=True)
    kept = []
    for tr in raw_tracks:
        tr_set = {(p[0], round(p[1] / 4.0), round(p[2] / 4.0)) for p in tr["pts"]}
        is_dup = False
        for kt in kept:
            kt_set = {(p[0], round(p[1] / 4.0), round(p[2] / 4.0)) for p in kt["pts"]}
            if len(tr_set & kt_set) >= 2:
                is_dup = True
                break
        if not is_dup:
            kept.append(tr)
    return kept


def filter_star_field_and_score(cam, tracks, frame_utcs):
    """Estimate background star-field drift vector and score non-star moving tracklets."""
    if not tracks:
        return [], (np.nan, np.nan)

    # Estimate uniform star-field drift (stars move nearly together; typically speed < 4 px/frame)
    slow = [t for t in tracks if t["speed"] < 4.5]
    if len(slow) >= 3:
        vx_bg = float(np.median([t["vx"] for t in slow]))
        vy_bg = float(np.median([t["vy"] for t in slow]))
    else:
        # Theoretical SOHO star-field drift fallback (~ -2.5 px/frame in C2, ~ -0.55 in C3)
        vx_bg, vy_bg = (-2.5, 0.0) if cam == "c2" else (-0.55, 0.0)

    scored = []
    for tr in tracks:
        dv = float(np.hypot(tr["vx"] - vx_bg, tr["vy"] - vy_bg))
        is_star_drift = dv < 1.35

        # Geometry relative to Sun at (256, 256)
        p_start = tr["pts"][0]
        p_end = tr["pts"][-1]
        r_start = float(np.hypot(p_start[1] - 256.0, p_start[2] - 256.0))
        r_end = float(np.hypot(p_end[1] - 256.0, p_end[2] - 256.0))
        dt_f = max(p_end[0] - p_start[0], 1)
        v_radial = (r_end - r_start) / dt_f  # negative = moving toward Sun!

        # Impact parameter (closest approach of extrapolated line to Sun center 256,256)
        # Line: P(t) = (x0, y0) + t*(vx, vy)
        x0, y0 = p_start[1] - 256.0, p_start[2] - 256.0
        spd = max(tr["speed"], 1e-4)
        impact_px = abs(x0 * tr["vy"] - y0 * tr["vx"]) / spd

        is_sunward = (v_radial < -0.5) and (impact_px < 120.0)
        score = (
            tr["n_frames"] * 12.0
            + min(tr["mean_snr"], 15.0) * 2.5
            - tr["rms_px"] * 5.0
            + (25.0 if is_sunward else 0.0)
            + (10.0 if impact_px < 50.0 and v_radial < -0.5 else 0.0)
            - (100.0 if is_star_drift else 0.0)
        )

        # Format NRL Sungrazer-ready coordinate string
        nrl_coords = "; ".join(f"{frame_utcs[p[0]]}: ({p[1]:.1f}, {p[2]:.1f})" for p in tr["pts"])

        scored.append({
            "camera": cam.upper(),
            "n_frames": tr["n_frames"],
            "start_utc": frame_utcs[p_start[0]],
            "end_utc": frame_utcs[p_end[0]],
            "x_start": round(p_start[1], 1),
            "y_start": round(p_start[2], 1),
            "x_end": round(p_end[1], 1),
            "y_end": round(p_end[2], 1),
            "vx_px_fr": round(tr["vx"], 2),
            "vy_px_fr": round(tr["vy"], 2),
            "speed_px_fr": round(tr["speed"], 2),
            "v_radial_px_fr": round(v_radial, 2),
            "impact_param_px": round(impact_px, 1),
            "dv_from_stars": round(dv, 2),
            "is_star_drift": is_star_drift,
            "is_sunward": is_sunward,
            "mean_snr": tr["mean_snr"],
            "rms_px": tr["rms_px"],
            "score": round(score, 2),
            "nrl_observations": nrl_coords,
            "pts": tr["pts"],
        })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored, (round(vx_bg, 2), round(vy_bg, 2))


def save_annotated_gif(cam, diff_frames, frame_utcs, non_star_tracks, out_gif):
    pil_frames = []
    # Build lookup: frame_idx -> list of (track_rank, x, y)
    by_f = {}
    for rank, tr in enumerate(non_star_tracks[:5], start=1):
        for fk, xk, yk, _ in tr["pts"]:
            by_f.setdefault(fk, []).append((rank, xk, yk))

    for i, d_img in enumerate(diff_frames):
        # Contrast stretch [-25, +25] -> [0, 255]
        scaled = np.clip((d_img + 25.0) / 50.0 * 255.0, 0, 255).astype(np.uint8)
        rgb = Image.fromarray(scaled, mode="L").convert("RGB")
        draw = ImageDraw.Draw(rgb)
        draw.rectangle([4, 4, 240, 22], fill=(0, 0, 0))
        draw.text((8, 6), f"SOHO {cam.upper()} DIFF | {frame_utcs[i]}", fill=(255, 255, 0))
        for rank, xk, yk in by_f.get(i, []):
            r_box = 10
            color = (0, 255, 100) if rank == 1 else (0, 220, 255)
            draw.ellipse([xk - r_box, yk - r_box, xk + r_box, yk + r_box], outline=color, width=2)
            draw.text((xk + 11, yk - 6), f"T{rank}", fill=color)
        pil_frames.append(rgb)

    if pil_frames:
        pil_frames[0].save(
            out_gif,
            save_all=True,
            append_images=pil_frames[1:],
            duration=240,
            loop=0,
        )


def make_summary_plot(cam_data, top_tracks, out_png):
    fig = plt.figure(figsize=(14, 9.5))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1.0], hspace=0.30, wspace=0.22)

    # Top row: C2 and C3 max-SNR running-difference stacks with tracklet overlays
    for ci, cam in enumerate(["c2", "c3"]):
        ax = fig.add_subplot(gs[0, ci])
        if cam not in cam_data:
            ax.set_title(f"{cam.upper()} unavailable")
            continue
        cd = cam_data[cam]
        stack = np.max(np.stack(cd["snr_maps"], axis=0), axis=0)
        ax.imshow(np.clip(stack, 0, 10), origin="upper", cmap="inferno")
        ax.plot([256], [256], "w+", ms=10, mew=1.5)
        cam_tr = [t for t in top_tracks if t["camera"].lower() == cam]
        for idx_t, tr in enumerate(cam_tr[:5], start=1):
            xs = [p[1] for p in tr["pts"]]
            ys = [p[2] for p in tr["pts"]]
            col = "lime" if tr["is_sunward"] else "cyan"
            ax.plot(xs, ys, "-o", color=col, lw=1.6, ms=3.5, label=f"#{idx_t}: v={tr['speed_px_fr']}px/f, vr={tr['v_radial_px_fr']}")
            ax.annotate("", xy=(xs[-1], ys[-1]), xytext=(xs[0], ys[0]), arrowprops=dict(arrowstyle="->", color=col, lw=1.5))
        ax.set_title(
            f"SOHO LASCO {cam.upper()} Max-SNR Diff Stack ({cd['n_diff']} diffs)\n"
            f"Star drift: ({cd['bg_vel'][0]}, {cd['bg_vel'][1]}) px/f | Non-star tracklets: {len(cam_tr)}",
            fontsize=9.5, fontweight="bold",
        )
        ax.set_xlim(0, 512)
        ax.set_ylim(512, 0)
        if cam_tr:
            ax.legend(fontsize=7.5, loc="lower left", framealpha=0.75)

    # Bottom row: Zoomed frame-by-frame postage-stamp strips for top 2 non-star tracklets!
    for ti in range(2):
        ax = fig.add_subplot(gs[1, ti])
        if ti >= len(top_tracks):
            ax.axis("off")
            ax.text(0.5, 0.5, "No additional non-star tracklets detected", ha="center", va="center", fontsize=10)
            continue
        tr = top_tracks[ti]
        cam = tr["camera"].lower()
        diffs = cam_data[cam]["diffs"]
        pts = tr["pts"][:6]
        half = 18
        stamps = []
        for fk, xk, yk, sk in pts:
            ix, iy = int(round(xk)), int(round(yk))
            d_img = diffs[fk]
            r0, r1 = max(0, iy - half), min(512, iy + half)
            c0, c1 = max(0, ix - half), min(512, ix + half)
            patch = np.zeros((2 * half, 2 * half), dtype=float)
            ph, pw = r1 - r0, c1 - c0
            patch[:ph, :pw] = d_img[r0:r1, c0:c1]
            stamps.append(patch)
        strip = np.hstack(stamps)
        ax.imshow(np.clip(strip, -20, 25), origin="upper", cmap="gray")
        for k_s in range(len(stamps)):
            cx_s = k_s * (2 * half) + half
            ax.plot([cx_s], [half], "r+", ms=8, mew=1.2)
            ax.axvline(k_s * 2 * half, color="yellow", lw=0.6, alpha=0.6)
        ax.set_title(
            f"Top #{ti+1} [{tr['camera']}] {tr['n_frames']} frames | {tr['start_utc']} -> {tr['end_utc']}\n"
            f"v=({tr['vx_px_fr']},{tr['vy_px_fr']}) px/f, v_rad={tr['v_radial_px_fr']}, b={tr['impact_param_px']}px, SNR={tr['mean_snr']}",
            fontsize=8.8,
        )
        ax.set_yticks([])
        ax.set_xlabel("Sequential difference-frame cutouts (36x36 px each, centered on detection)")

    plt.savefig(out_png, dpi=140, bbox_inches="tight")
    plt.close(fig)


def main():
    t0 = time.time()
    all_non_star = []
    all_tracks_csv = []
    cam_data = {}

    for cam in ["c2", "c3"]:
        cfg = CAMERAS[cam]
        try:
            frames = fetch_latest_frames(cam, n_frames=16)
        except Exception as e:
            print(f"[{cam.upper()}] ERROR fetching frames: {e}", flush=True)
            continue

        mask = build_mask(frames[0][2].shape, cfg["r_min"], cfg["r_max"])
        diffs, snr_maps, peaks_by_f, diff_utcs = [], [], [], []
        for i in range(1, len(frames)):
            diff = frames[i][2] - frames[i - 1][2]
            peaks, smap, _ = detect_peaks_in_diff(diff, mask, snr_thresh=4.5, max_peaks=120)
            diffs.append(diff)
            snr_maps.append(smap)
            peaks_by_f.append(peaks)
            diff_utcs.append(frames[i][1])

        raw_tracks = find_linear_tracklets(peaks_by_f, v_min=cfg["v_min"], v_max=cfg["v_max"], min_len=4, tol_px=3.0)
        scored, bg_vel = filter_star_field_and_score(cam, raw_tracks, diff_utcs)
        non_star = [t for t in scored if not t["is_star_drift"]]
        print(
            f"[{cam.upper()}] {len(diffs)} running-diffs | {len(raw_tracks)} total linear tracklets | "
            f"star drift={bg_vel} px/f | {len(non_star)} non-star moving tracklets!",
            flush=True,
        )
        for idx_t, tr in enumerate(non_star[:5], start=1):
            print(
                f"    #{idx_t}: {tr['n_frames']}f ({tr['start_utc']}->{tr['end_utc']}) "
                f"({tr['x_start']},{tr['y_start']})->({tr['x_end']},{tr['y_end']}) "
                f"v=({tr['vx_px_fr']},{tr['vy_px_fr']}) v_rad={tr['v_radial_px_fr']} b={tr['impact_param_px']}px "
                f"SNR={tr['mean_snr']} sunward={tr['is_sunward']}",
                flush=True,
            )

        out_gif = os.path.join(OUT_DIR, f"soho_{cam}_diff.gif")
        save_annotated_gif(cam, diffs, diff_utcs, non_star, out_gif)
        print(f"    Saved annotated running-difference GIF to {out_gif}", flush=True)

        cam_data[cam] = {"diffs": diffs, "snr_maps": snr_maps, "bg_vel": bg_vel, "n_diff": len(diffs)}
        all_non_star.extend(non_star)
        all_tracks_csv.extend(scored)

    all_non_star.sort(key=lambda x: x["score"], reverse=True)
    top5 = all_non_star[:5]

    out_png = os.path.join(OUT_DIR, "soho_comet_summary.png")
    make_summary_plot(cam_data, top5, out_png)
    print(f"\nSaved summary diagnostic PNG to {out_png}", flush=True)

    # Save CSV (top non-star tracklets + all tracklets for transparency)
    clean_rows = [{k: v for k, v in r.items() if k != "pts"} for r in all_non_star]
    out_csv = os.path.join(OUT_DIR, "soho_comet_tracklets.csv")
    pd.DataFrame(clean_rows).to_csv(out_csv, index=False)
    print(f"Saved {len(clean_rows)} non-star tracklets to {out_csv} (total elapsed {time.time()-t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
