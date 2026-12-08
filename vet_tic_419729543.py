#!/usr/bin/env python3
"""
Full False-Positive Vetting Suite for TESS Candidate TIC 419729543 (Sector 92)
Checks:
  1. Exact transit ephemeris (T0, Period, Depth, Duration) on raw PDCSAP_FLUX
  2. Odd vs. Even transit depth comparison
  3. Phase-0.5 secondary eclipse check (ruling out eclipsing binary)
  4. Pixel-level centroid shift (MOM_CENTR1, MOM_CENTR2 in-transit vs out-of-transit)
  5. Gaia DR3 RUWE, parallax/distance, and nearby contaminant stars within 42" (2 TESS pixels)
  6. VizieR check for CWISE J143327.65+092806.9 to verify it is not in any published BD catalog
"""

import os
import re
from io import BytesIO, StringIO
import numpy as np
import pandas as pd
import requests
from astropy.io import fits
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_tess")
os.makedirs(OUT_DIR, exist_ok=True)


def fetch_tic_fits(tic=419729543, sector=92):
    url_idx = f"https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_{sector}_lc.sh"
    r = requests.get(url_idx, timeout=20)
    r.raise_for_status()
    pat = rf"(https://\S+tess\d+-s\d+-0*{tic}-\d+-[a-z]_lc\.fits)"
    m = re.search(pat, r.text)
    if not m:
        raise RuntimeError(f"TIC {tic} not found in Sector {sector} index")
    furl = m.group(1)
    print(f"[1/5] Downloading {furl}...", flush=True)
    rf = requests.get(furl, timeout=30)
    rf.raise_for_status()
    return rf.content


def query_gaia_neighbors(ra, dec):
    adql = f"""
    SELECT source_id, ra, dec, parallax, phot_g_mean_mag, bp_rp, ruwe, teff_gspphot
    FROM gaia_dr3.gaia_source
    WHERE q3c_radial_query(ra, dec, {ra:.6f}, {dec:.6f}, 0.0117) = 't'
    ORDER BY phot_g_mean_mag ASC
    """
    r = requests.post(
        "https://datalab.noirlab.edu/tap/sync",
        data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
        timeout=25,
    )
    if r.status_code == 200 and r.text.strip():
        df = pd.read_csv(StringIO(r.text))
        cosd = np.cos(np.deg2rad(dec))
        df["sep_arcsec"] = np.hypot((df["ra"] - ra) * cosd, df["dec"] - dec) * 3600.0
        return df.sort_values("sep_arcsec").reset_index(drop=True)
    return pd.DataFrame()


def check_bd_vizier(ra=218.36525, dec=9.46859):
    """Check VizieR TAP for any brown dwarf / high-PM catalogs mentioning CWISE J143327.65+092806.9."""
    print("\n[BONUS] Checking VizieR for CWISE J143327.65+092806.9 (RA=218.36525, Dec=+9.46859)...", flush=True)
    # Query VizieR's standard ASU TSV endpoint for catalog list within 5 arcsec
    r = requests.get(
        "https://vizier.cds.unistra.fr/viz-bin/asu-tsv",
        params={"-c": f"{ra} +{dec}", "-c.rs": "5", "-out.max": "50", "-meta": ""},
        timeout=15,
    )
    if r.status_code == 200:
        lines = [ln for ln in r.text.splitlines() if ln.startswith("#Title:") or ln.startswith("#Table")]
        print(f"    VizieR response ({len(lines)} catalog headers):", flush=True)
        for ln in lines[:20]:
            print("     ", ln, flush=True)
    else:
        print(f"    VizieR HTTP {r.status_code} (CDS Strasbourg may still be in maintenance)", flush=True)


def main():
    fits_bytes = fetch_tic_fits(419729543, 92)
    with fits.open(BytesIO(fits_bytes)) as hdul:
        hdr = hdul[0].header
        data = hdul[1].data
        ra = float(hdr["RA_OBJ"])
        dec = float(hdr["DEC_OBJ"])
        tmag = hdr.get("TESSMAG")
        teff = hdr.get("TEFF")
        rad = hdr.get("RADIUS")
        t = np.array(data["TIME"], dtype=float)
        f = np.array(data["PDCSAP_FLUX"], dtype=float)
        q = np.array(data["QUALITY"], dtype=int)
        cx = np.array(data["MOM_CENTR1"], dtype=float)
        cy = np.array(data["MOM_CENTR2"], dtype=float)

    print(f"    Host TIC 419729543: RA={ra:.5f}, Dec={dec:.5f}, Tmag={tmag}, Teff={teff}, R={rad}", flush=True)

    good = np.isfinite(t) & np.isfinite(f) & (q == 0) & (f > 0)
    t, f, cx, cy = t[good], f[good], cx[good], cy[good]
    f_norm = f / np.median(f)

    # Locate the 3 transits accurately (around 3807.35, 3820.55, 3827.15)
    print("[2/5] Measuring exact transit centers, depths, and period...", flush=True)
    approx_times = [3807.35, 3820.55, 3827.15]
    centers, depths = [], []
    for t_est in approx_times:
        m = (t > t_est - 0.35) & (t < t_est + 0.35)
        oot = ((t > t_est - 0.6) & (t < t_est - 0.2)) | ((t > t_est + 0.2) & (t < t_est + 0.6))
        base = np.median(f_norm[oot])
        sub_t, sub_f = t[m], f_norm[m] / base
        # Weighted centroid of dip (points > 0.002 below 1)
        dip = np.clip(1.0 - sub_f, 0, None)
        t_c = float(np.sum(sub_t * dip**2) / np.sum(dip**2))
        # Bottom depth (median of points within +/- 0.03d of center)
        core = np.abs(sub_t - t_c) < 0.035
        d_c = float(1.0 - np.median(sub_f[core]))
        centers.append(t_c)
        depths.append(d_c)
        print(f"    Transit @ BTJD {t_c:.5f}: depth = {d_c*1e6:.0f} ppm ({d_c*100:.3f}%)", flush=True)

    # Fit exact linear ephemeris: epoch numbers 0, 2, 3
    epochs = np.array([0.0, 2.0, 3.0])
    period, t0 = np.polyfit(epochs, centers, 1)
    print(f"    Fitted Ephemeris: T0 = {t0:.5f} BTJD, Period = {period:.5f} days", flush=True)
    print(f"    Odd vs Even depths: E0={depths[0]*100:.3f}%, E2={depths[1]*100:.3f}%, E3={depths[2]*100:.3f}%", flush=True)

    # Phase fold
    phase = ((t - t0 + 0.5 * period) % period) / period - 0.5  # [-0.5, 0.5]
    in_tr = np.abs(phase * period) < 0.10
    near_oot = (np.abs(phase * period) > 0.20) & (np.abs(phase * period) < 0.60)
    sec_mask = (np.abs(phase) > 0.45)  # around phase +/- 0.5
    sec_oot = (np.abs(phase) > 0.35) & (np.abs(phase) < 0.43)

    # Secondary eclipse check
    sec_depth = float(np.median(f_norm[sec_oot]) - np.median(f_norm[sec_mask])) if np.any(sec_mask) else np.nan
    sec_err = float(1.4826 * np.median(np.abs(f_norm[sec_oot] - np.median(f_norm[sec_oot]))) / np.sqrt(max(np.sum(sec_mask), 1)))
    sec_snr = sec_depth / sec_err if sec_err > 0 else 0.0
    print(f"[3/5] Phase-0.5 Secondary Eclipse check: depth = {sec_depth*1e6:+.0f} +/- {sec_err*1e6:.0f} ppm (SNR = {sec_snr:.1f})", flush=True)

    # Centroid shift check (MOM_CENTR1, MOM_CENTR2)
    valid_c = np.isfinite(cx) & np.isfinite(cy)
    dx = float(np.median(cx[in_tr & valid_c]) - np.median(cx[near_oot & valid_c]))
    dy = float(np.median(cy[in_tr & valid_c]) - np.median(cy[near_oot & valid_c]))
    dx_err = float(np.std(cx[near_oot & valid_c]) / np.sqrt(max(np.sum(in_tr & valid_c), 1)))
    dy_err = float(np.std(cy[near_oot & valid_c]) / np.sqrt(max(np.sum(in_tr & valid_c), 1)))
    d_tot = np.hypot(dx, dy)
    print(
        f"[4/5] Centroid Shift (in-transit - OOT): ΔX = {dx:+.5f} +/- {dx_err:.5f} px, "
        f"ΔY = {dy:+.5f} +/- {dy_err:.5f} px (Total = {d_tot:.5f} px = {d_tot*21.0:.3f}\")",
        flush=True,
    )

    # Gaia DR3 check
    print("[5/5] Querying Gaia DR3 for host properties (RUWE, distance) & neighbors within 42\"...", flush=True)
    gaia_df = query_gaia_neighbors(ra, dec)
    if len(gaia_df) > 0:
        print(gaia_df[["source_id", "sep_arcsec", "phot_g_mean_mag", "bp_rp", "parallax", "ruwe", "teff_gspphot"]].head(8).to_string(index=False), flush=True)
        host = gaia_df.iloc[0]
        dist_pc = 1000.0 / host["parallax"] if pd.notna(host["parallax"]) and host["parallax"] > 0 else np.nan
        print(f"    Host Gaia DR3: G={host['phot_g_mean_mag']:.2f}, RUWE={host['ruwe']:.2f}, dist={dist_pc:.1f} pc", flush=True)

    # Make 4-panel vetting plot
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))

    # Panel 1: Phase-folded primary transit (Odd vs Even colored!)
    ax = axes[0, 0]
    epoch_num = np.round((t - t0) / period).astype(int)
    m_zoom = np.abs(phase * period) < 0.35
    even_m = m_zoom & (epoch_num % 2 == 0)
    odd_m = m_zoom & (epoch_num % 2 != 0)
    ax.scatter(phase[even_m] * period * 24, f_norm[even_m], s=6, alpha=0.6, color="navy", label="Even transits (E0, E2)")
    ax.scatter(phase[odd_m] * period * 24, f_norm[odd_m], s=6, alpha=0.6, color="crimson", label="Odd transit (E3)")
    ax.set_xlabel("Time from Mid-Transit (hours)")
    ax.set_ylabel("Normalized PDCSAP Flux")
    ax.set_title(f"TIC 419729543 — Primary Transit (P = {period:.4f} d)\nOdd vs Even Overlay")
    ax.legend(fontsize=8)

    # Panel 2: Phase-0.5 Secondary Eclipse Zoom
    ax = axes[0, 1]
    ph_sec = ((t - t0) % period) / period  # [0, 1], secondary at 0.5
    m_s = np.abs(ph_sec - 0.5) < 0.08
    ax.scatter((ph_sec[m_s] - 0.5) * period * 24, f_norm[m_s], s=5, alpha=0.5, color="teal")
    ax.axvline(0, color="red", ls="--", lw=1)
    ax.set_xlabel("Hours from Phase 0.5")
    ax.set_ylabel("Normalized PDCSAP Flux")
    ax.set_title(f"Secondary Eclipse Check (Phase 0.5)\nDepth = {sec_depth*1e6:+.0f} ± {sec_err*1e6:.0f} ppm (SNR={sec_snr:.1f})")

    # Panel 3: Centroid X & Y vs Phase around transit
    ax = axes[1, 0]
    mc = m_zoom & valid_c
    ax.scatter(phase[mc] * period * 24, (cx[mc] - np.median(cx[near_oot & valid_c])) * 1000, s=5, alpha=0.5, label="ΔX (millipixels)")
    ax.scatter(phase[mc] * period * 24, (cy[mc] - np.median(cy[near_oot & valid_c])) * 1000, s=5, alpha=0.5, label="ΔY (millipixels)")
    ax.axhline(0, color="black", lw=0.8, ls="--")
    ax.set_xlabel("Time from Mid-Transit (hours)")
    ax.set_ylabel("Centroid Shift (millipixels)")
    ax.set_title(f"Centroid Shift Check\nΔX={dx*1000:+.1f} mpx, ΔY={dy*1000:+.1f} mpx ({d_tot*21:.3f}\")")
    ax.legend(fontsize=8)

    # Panel 4: Full raw PDCSAP light curve with transit markers
    ax = axes[1, 1]
    ax.scatter(t, f_norm, s=1.2, c="black", alpha=0.45)
    for tc in centers:
        ax.axvline(tc, color="crimson", ls="--", lw=1.0)
    ax.axvline(t0 + period, color="orange", ls=":", lw=1.0, label="Missed E1 (in gap)")
    ax.set_xlabel("Time (BTJD)")
    ax.set_ylabel("Normalized PDCSAP Flux")
    ax.set_title("Full Sector 92 Raw PDCSAP Light Curve")
    ax.legend(fontsize=8)

    plt.tight_layout()
    out_png = os.path.join(OUT_DIR, "tic_419729543_vetting.png")
    plt.savefig(out_png, dpi=140)
    plt.close(fig)
    print(f"\nSaved 4-panel vetting figure to {out_png}", flush=True)

    # Also check VizieR for our brown dwarf candidate
    check_bd_vizier()


if __name__ == "__main__":
    main()
