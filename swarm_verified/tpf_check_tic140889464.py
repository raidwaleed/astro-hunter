#!/usr/bin/env python3
"""
TESS Target Pixel File (TPF) Difference-Image Localization & Gaia DR3 Check
for Warm Neptune Candidate TIC 140889464 (HD 313350, Sector 92).
"""

import os
import re
from io import BytesIO, StringIO
import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.wcs import WCS
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified/plots"
os.makedirs(OUT_DIR, exist_ok=True)

TIC = 140889464
RA0, DEC0 = 277.199445, -19.177972
P = 1.955996
T0 = 3804.7342  # BTJD
DUR_D = 2.0 / 24.0


def fetch_tpf():
    print("[1/4] Fetching Sector 92 TPF URL for TIC 140889464...", flush=True)
    r = requests.get("https://archive.stsci.edu/missions/tess/download_scripts/sector/tesscurl_sector_92_tp.sh", timeout=25)
    r.raise_for_status()
    m = re.search(rf"(https://\S+tess\d+-s\d+-0*{TIC}-\d+-[a-z]_tp\.fits)", r.text)
    if not m:
        raise RuntimeError("TPF URL not found in S92 index")
    url = m.group(1)
    print(f"    Downloading {url}...", flush=True)
    rf = requests.get(url, timeout=45)
    rf.raise_for_status()
    return rf.content


def query_gaia(ra, dec, rad_arcsec=60.0):
    print("[2/4] Querying Gaia DR3 (ESA + NOIRLab fallback)...", flush=True)
    rad_deg = rad_arcsec / 3600.0
    adql_esa = (
        f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, "
        f"non_single_star, radial_velocity_error "
        f"FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f})) "
        f"ORDER BY phot_g_mean_mag ASC"
    )
    adql_nl = (
        f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, "
        f"non_single_star, radial_velocity_error "
        f"FROM gaia_dr3.gaia_source "
        f"WHERE q3c_radial_query(ra, dec, {ra:.6f}, {dec:.6f}, {rad_deg:.6f}) = 't' "
        f"ORDER BY phot_g_mean_mag ASC"
    )
    for name, url, q in [
        ("ESA Gaia", "https://gea.esac.esa.int/tap-server/tap/sync", adql_esa),
        ("NOIRLab Gaia", "https://datalab.noirlab.edu/tap/sync", adql_nl),
    ]:
        try:
            r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=25)
            if r.status_code == 200 and "source_id" in r.text[:200]:
                df = pd.read_csv(StringIO(r.text))
                cosd = np.cos(np.deg2rad(dec))
                df["sep_arcsec"] = np.hypot((df["ra"] - ra) * cosd, df["dec"] - dec) * 3600.0
                print(f"    {name}: returned {len(df)} stars within {rad_arcsec}\"", flush=True)
                return df.sort_values("sep_arcsec").reset_index(drop=True)
            print(f"    {name}: HTTP {r.status_code}", flush=True)
        except Exception as e:
            print(f"    {name}: {e}", flush=True)
    return pd.DataFrame()


def main():
    tpf_bytes = fetch_tpf()
    gaia_df = query_gaia(RA0, DEC0, rad_arcsec=65.0)

    print("[3/4] Computing Out-minus-In transit difference image & WCS centroid...", flush=True)
    with fits.open(BytesIO(tpf_bytes)) as hdul:
        data = hdul[1].data
        ap_mask = (hdul[2].data & 2) > 0  # SPOC optimal aperture
        wcs = WCS(hdul[2].header)
        t = np.array(data["TIME"], dtype=float)
        flux_cube = np.array(data["FLUX"], dtype=float)  # (N, nrow, ncol)
        q = np.array(data["QUALITY"], dtype=int)

    good = np.isfinite(t) & (q == 0) & np.all(np.isfinite(flux_cube[:, ap_mask]), axis=1)
    t = t[good]
    cube = flux_cube[good]

    phase_d = ((t - T0 + 0.5 * P) % P) - 0.5 * P  # days from mid-transit
    in_tr = np.abs(phase_d) < (0.45 * DUR_D)
    oot = (np.abs(phase_d) > (0.8 * DUR_D)) & (np.abs(phase_d) < (2.5 * DUR_D))
    print(f"    Cadences: in-transit={np.sum(in_tr)}, OOT={np.sum(oot)}, cube={cube.shape}", flush=True)

    mean_img = np.nanmedian(cube[oot], axis=0)
    in_img = np.nanmedian(cube[in_tr], axis=0)
    diff_img = mean_img - in_img  # Positive where flux DROPS during transit!
    # Per-pixel SNR of difference image
    oot_std = np.nanstd(cube[oot], axis=0)
    diff_err = oot_std * np.sqrt(1.0 / np.sum(in_tr) + 1.0 / np.sum(oot))
    snr_img = diff_img / np.where(diff_err > 0, diff_err, np.nan)

    # Target pixel position from WCS
    tx, ty = wcs.world_to_pixel_values(RA0, DEC0)

    # Peak pixel in difference image & local 3x3 flux-weighted centroid around peak
    pr, pc = np.unravel_index(np.nanargmax(diff_img), diff_img.shape)
    r0, r1 = max(0, pr - 1), min(diff_img.shape[0], pr + 2)
    c0, c1 = max(0, pc - 1), min(diff_img.shape[1], pc + 2)
    sub = np.clip(diff_img[r0:r1, c0:c1], 0, None)
    yy, xx = np.mgrid[r0:r1, c0:c1]
    cx = float(np.sum(xx * sub) / np.sum(sub))
    cy = float(np.sum(yy * sub) / np.sum(sub))
    diff_ra, diff_dec = wcs.pixel_to_world_values(cx, cy)

    cosd = np.cos(np.deg2rad(DEC0))
    offset_px = float(np.hypot(cx - tx, cy - ty))
    offset_as = float(np.hypot((diff_ra - RA0) * cosd, diff_dec - DEC0) * 3600.0)

    print(f"    Target HD 313350 WCS pixel: (col={tx:.2f}, row={ty:.2f})", flush=True)
    print(f"    Diff-image peak pixel:      (col={pc}, row={pr}), peak SNR = {snr_img[pr, pc]:.1f}σ", flush=True)
    print(f"    Diff-image 3x3 centroid:    (col={cx:.2f}, row={cy:.2f}) -> RA={diff_ra:.5f}, Dec={diff_dec:.5f}", flush=True)
    print(f"    Offset from HD 313350:      {offset_px:.2f} px = {offset_as:.1f}\"", flush=True)

    # Check Gaia primary & closest star to diff-image centroid
    if len(gaia_df) > 0:
        host = gaia_df.iloc[0]
        print(
            f"\n    Host Gaia DR3 {host['source_id']}: G={host['phot_g_mean_mag']:.2f}, "
            f"RUWE={host['ruwe']:.3f}, NSS={host['non_single_star']}, RV_err={host['radial_velocity_error']:.2f} km/s, "
            f"plx={host['parallax']:.2f} mas",
            flush=True,
        )
        gaia_df["sep_from_diff_as"] = np.hypot((gaia_df["ra"] - diff_ra) * cosd, gaia_df["dec"] - diff_dec) * 3600.0
        gaia_df["dG"] = gaia_df["phot_g_mean_mag"] - host["phot_g_mean_mag"]
        # Max possible transit depth if neighbor had a 100% eclipse: 10^(-0.4 * dG)
        gaia_df["max_depth_ppm"] = 1e6 * (10.0 ** (-0.4 * gaia_df["dG"]))
        near_diff = gaia_df.sort_values("sep_from_diff_as").head(8)
        print("\n    Closest Gaia DR3 stars to the TRANSIT DIFFERENCE-IMAGE CENTROID:", flush=True)
        print(
            near_diff[["source_id", "sep_from_diff_as", "sep_arcsec", "phot_g_mean_mag", "dG", "max_depth_ppm", "ruwe"]].to_string(index=False),
            flush=True,
        )

    # Plot 3-panel TPF verification figure
    print("[4/4] Saving 3-panel TPF difference-image plot...", flush=True)
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.5))

    # Panel 1: Mean TPF (log) with SPOC aperture & Gaia stars
    ax = axes[0]
    ax.imshow(np.log10(np.clip(mean_img, 1, None)), origin="lower", cmap="viridis")
    # Outline aperture
    for rr in range(ap_mask.shape[0]):
        for cc in range(ap_mask.shape[1]):
            if ap_mask[rr, cc]:
                rect = plt.Rectangle((cc - 0.5, rr - 0.5), 1, 1, fill=False, edgecolor="white", lw=1.2)
                ax.add_patch(rect)
    ax.plot(tx, ty, "r*", ms=12, label="HD 313350 (target)")
    ax.plot(cx, cy, "cx", ms=10, mew=2.5, label=f"Diff centroid ({offset_as:.1f}\")")
    ax.set_title("Mean TPF Image (log10 flux)\nWhite = SPOC Aperture")
    ax.legend(fontsize=8, loc="upper right")

    # Panel 2: Out-minus-In Difference Image
    ax = axes[1]
    vmax = np.nanpercentile(np.abs(diff_img), 99.5)
    im = ax.imshow(diff_img, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax)
    for rr in range(ap_mask.shape[0]):
        for cc in range(ap_mask.shape[1]):
            if ap_mask[rr, cc]:
                rect = plt.Rectangle((cc - 0.5, rr - 0.5), 1, 1, fill=False, edgecolor="black", lw=1.0, ls="--")
                ax.add_patch(rect)
    ax.plot(tx, ty, "k*", ms=12, label="HD 313350")
    ax.plot(cx, cy, "lime", marker="x", ms=11, mew=2.5, label=f"Transit peak ({offset_as:.1f}\")")
    if len(gaia_df) > 0:
        bright_nb = gaia_df[(gaia_df["sep_arcsec"] > 1.0) & (gaia_df["max_depth_ppm"] >= 500)]
        for _, nb in bright_nb.iterrows():
            nx, ny = wcs.world_to_pixel_values(nb["ra"], nb["dec"])
            if -0.5 <= nx <= diff_img.shape[1] - 0.5 and -0.5 <= ny <= diff_img.shape[0] - 0.5:
                ax.plot(nx, ny, "yo", ms=6, mec="black")
    plt.colorbar(im, ax=ax, fraction=0.046, label="OOT - In-Transit (e-/s)")
    ax.set_title(f"Transit Difference Image (Peak {snr_img[pr, pc]:.1f}σ)\nOffset = {offset_px:.2f} px ({offset_as:.1f}\")")
    ax.legend(fontsize=8, loc="upper right")

    # Panel 3: Peak pixel vs Target-center pixel phase curve
    ax = axes[2]
    tr_r, tr_c = int(round(ty)), int(round(tx))
    lc_tgt = cube[:, tr_r, tr_c] / np.nanmedian(cube[oot, tr_r, tr_c])
    lc_pk = cube[:, pr, pc] / np.nanmedian(cube[oot, pr, pc])
    zm = np.abs(phase_d) < 0.25
    ax.scatter(phase_d[zm] * 24, lc_tgt[zm], s=4, alpha=0.4, color="navy", label=f"Target px ({tr_c},{tr_r})")
    if (pr, pc) != (tr_r, tr_c):
        ax.scatter(phase_d[zm] * 24, lc_pk[zm], s=4, alpha=0.4, color="crimson", label=f"Diff peak px ({pc},{pr})")
    ax.axvline(0, color="black", ls=":", lw=0.8)
    ax.set_xlabel("Hours from Mid-Transit")
    ax.set_ylabel("Normalized Pixel Flux")
    ax.set_title("Single-Pixel Phase Curve Check")
    ax.legend(fontsize=8)

    plt.tight_layout()
    out_png = os.path.join(OUT_DIR, "tpf_diff_TIC_140889464.png")
    plt.savefig(out_png, dpi=140)
    plt.close(fig)
    print(f"    Saved {out_png}", flush=True)


if __name__ == "__main__":
    main()
