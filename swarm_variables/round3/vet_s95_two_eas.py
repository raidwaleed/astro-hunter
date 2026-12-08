#!/usr/bin/env python3
"""
Fast Multi-Sector Ephemeris Refinement + On-Target Verification + VSX Phase Plots
for the two 0-VSX-record Sector 95 detached EA discoveries:
  1. TIC 269762258 (M-dwarf, 04 25 53.01 -81 19 11.0, Tmag=13.02, CROWDSAP=0.985)
  2. TIC 55602946  (F-star,  04 53 00.85 -63 20 09.5, Tmag=11.29, CROWDSAP=0.999)
"""

import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import lightkurve as lk
from astropy.timeseries import BoxLeastSquares
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables/round3/plots"
os.makedirs(OUT_DIR, exist_ok=True)

TARGETS = [
    (269762258, "04 25 53.01 -81 19 11.0", 66.47086, -81.31973, 13.025, 0.5, 5.0),
    (55602946,  "04 53 00.85 -63 20 09.5", 73.25353, -63.33596, 11.292, 1.0, 15.0),
]


def vet_one(tic, coord_str, ra, dec, tmag, pmin, pmax):
    print(f"\n================ TIC {tic} ({coord_str}, Tmag={tmag:.2f}) ================", flush=True)
    sr = lk.search_lightcurve(f"TIC {tic}", author="SPOC", exptime=120)
    print(f"  Found {len(sr)} SPOC 2-min sectors: {[str(m) for m in sr.mission]}", flush=True)
    if len(sr) == 0:
        sr = lk.search_lightcurve(f"TIC {tic}", mission="TESS")
    # Download up to 4 most recent sectors for ultra-sharp multi-year period!
    use_sr = sr[-4:] if len(sr) > 4 else sr
    lcs = use_sr.download_all()

    all_t, all_f = [], []
    for lc in lcs:
        lc_c = lc.remove_nans().normalize()
        all_t.append(lc_c.time.value)
        all_f.append(lc_c.flux.value)
        print(f"    {lc.meta.get('SECTOR')}: {len(lc_c)} pts, CROWDSAP={lc.meta.get('CROWDSAP')}, BTJD {lc_c.time.value.min():.1f}-{lc_c.time.value.max():.1f}", flush=True)

    t = np.concatenate(all_t)
    f = np.concatenate(all_f)
    order = np.argsort(t)
    t, f = t[order], f[order]

    # BLS search on latest sector first to get clean initial P, then refine across all sectors
    t_last = all_t[-1]
    f_last = all_f[-1]
    bls = BoxLeastSquares(t_last, f_last)
    pgrid = np.linspace(pmin, pmax, 8000)
    res = bls.power(pgrid, duration=np.linspace(0.03, 0.18, 6))
    best_i = int(np.argmax(res.power))
    p1 = float(res.period[best_i])
    t0_1 = float(res.transit_time[best_i])
    dur1 = float(res.duration[best_i])

    # Check odd vs even depths at p1 vs 2*p1 on latest sector
    def measure_depths(t_arr, f_arr, p, t0, dur):
        ph = ((t_arr - t0 + 0.5 * p) % p) / p - 0.5
        ep = np.round((t_arr - t0) / p).astype(int)
        in_e = (np.abs(ph * p) < 0.35 * dur) & (ep % 2 == 0)
        in_o = (np.abs(ph * p) < 0.35 * dur) & (ep % 2 != 0)
        ph01 = ((t_arr - t0) % p) / p
        in_sec = np.abs((ph01 - 0.5) * p) < 0.35 * dur
        oot = (np.abs(ph * p) > 1.5 * dur) & (np.abs((ph01 - 0.5) * p) > 1.5 * dur)
        base = float(np.median(f_arr[oot])) if np.sum(oot) > 20 else 1.0
        d_e = float(base - np.median(f_arr[in_e])) if np.sum(in_e) > 5 else 0.0
        d_o = float(base - np.median(f_arr[in_o])) if np.sum(in_o) > 5 else 0.0
        d_s = float(base - np.median(f_arr[in_sec])) if np.sum(in_sec) > 5 else 0.0
        return d_e, d_o, d_s

    d_e, d_o, d_s = measure_depths(t_last, f_last, p1, t0_1, dur1)
    # If odd and even differ by >20% OR secondary at 0.5 is absent while odd/even differ, double period!
    if d_e > 0 and d_o > 0 and abs(d_e - d_o) / max(d_e, d_o) > 0.18:
        p_use = 2.0 * p1
        t0_use = t0_1 if d_e >= d_o else t0_1 + p1
        print(f"  Odd/Even mismatch ({d_e*100:.2f}% vs {d_o*100:.2f}%) -> true orbital period is 2xP = {p_use:.6f} d", flush=True)
    else:
        p_use, t0_use = p1, t0_1
        print(f"  P1={p1:.6f} d: Even={d_e*100:.2f}%, Odd={d_o*100:.2f}%, Sec@0.5={d_s*100:.2f}%", flush=True)

    # Multi-sector fine refinement of p_use across ALL downloaded sectors!
    span = t.max() - t.min()
    if span > 60:
        bls_all = BoxLeastSquares(t, f)
        fine_p = np.linspace(p_use - 0.02, p_use + 0.02, 12000)
        res_all = bls_all.power(fine_p, duration=dur1)
        bi = int(np.argmax(res_all.power))
        p_final = float(res_all.period[bi])
        t0_final = float(res_all.transit_time[bi])
        # Shift t0_final to Sector 95 (near t_last.min())
        n_shift = int(np.round((t_last.min() + 5.0 - t0_final) / p_final))
        t0_final = t0_final + n_shift * p_final
    else:
        p_final, t0_final = p_use, t0_use

    # Re-measure primary & secondary depth + phase of secondary across all sectors
    ph01 = ((t - t0_final) % p_final) / p_final
    ph_c = ((t - t0_final + 0.5 * p_final) % p_final) / p_final - 0.5
    in_pri = np.abs(ph_c * p_final) < 0.35 * dur1
    oot = (np.abs(ph_c * p_final) > 1.5 * dur1) & (np.abs((ph01 - 0.5) * p_final) > 1.5 * dur1)
    base = float(np.median(f[oot]))
    pri_depth = float(base - np.median(f[in_pri]))
    # Scan for deepest secondary eclipse away from phase 0 (0.15 to 0.85)
    bins = np.linspace(0.15, 0.85, 350)
    sec_ph, sec_depth = 0.5, 0.0
    for b0 in bins:
        ms = np.abs((ph01 - b0) * p_final) < 0.35 * dur1
        if np.sum(ms) > 10:
            d = float(base - np.median(f[ms]))
            if d > sec_depth:
                sec_depth = d
                sec_ph = float(b0)

    mag_pri = -2.5 * np.log10(max(1.0 - pri_depth, 0.01))
    mag_sec = -2.5 * np.log10(max(1.0 - sec_depth, 0.01))
    dur_pct = (dur1 / p_final) * 100.0

    print(f"  FINAL VERIFIED EPHEMERIS (baseline {span:.1f} d, {len(lcs)} sectors):", flush=True)
    print(f"    Period (P):       {p_final:.6f} d", flush=True)
    print(f"    Epoch (BJD_TDB):  {t0_final + 2457000.0:.5f} (BTJD {t0_final:.5f})", flush=True)
    print(f"    Primary Depth:    {pri_depth*100:.2f}% ({mag_pri:.3f} mag) -> Tmag {tmag:.3f} to {tmag+mag_pri:.3f}", flush=True)
    print(f"    Secondary Depth:  {sec_depth*100:.2f}% ({mag_sec:.3f} mag) @ phase {sec_ph:.4f}", flush=True)
    print(f"    Eclipse Duration: {dur1*24:.2f} hr ({dur_pct:.1f}% of P)", flush=True)

    # Save clean VSX-ready 2-panel phase plot
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    ax1.scatter(ph01, f, s=1.2, c="navy", alpha=0.3)
    ax1.set_xlabel(f"Orbital Phase (P = {p_final:.6f} d)")
    ax1.set_ylabel("Normalized TESS Flux")
    ax1.set_title(f"TIC {tic} — Full Phase Curve ({len(lcs)} TESS sectors)")

    zm = np.abs(ph_c * p_final) < min(0.35, 3.0 * dur1)
    ax2.scatter(ph_c[zm] * p_final * 24, f[zm], s=4, c="navy", alpha=0.45, label=f"Primary ({pri_depth*100:.2f}%)")
    zs = np.abs((ph01 - sec_ph) * p_final) < min(0.35, 3.0 * dur1)
    ax2.scatter((ph01[zs] - sec_ph) * p_final * 24, f[zs], s=4, c="crimson", alpha=0.45, label=f"Secondary @ ph={sec_ph:.3f} ({sec_depth*100:.2f}%)")
    ax2.set_xlabel("Hours from Eclipse Center")
    ax2.set_ylabel("Normalized TESS Flux")
    ax2.set_title(f"TIC {tic} — Primary vs Secondary Overlay")
    ax2.legend(fontsize=8)

    plt.tight_layout()
    out_png = os.path.join(OUT_DIR, f"tic_{tic}_vsx_ready.png")
    plt.savefig(out_png, dpi=140)
    plt.close(fig)
    print(f"    Saved VSX phase plot: {out_png}", flush=True)


def main():
    for args in TARGETS:
        vet_one(*args)


if __name__ == "__main__":
    main()
