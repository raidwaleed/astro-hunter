import os
import json
import warnings
import requests
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io import StringIO
from astropy.io import fits
import lightkurve as lk

warnings.filterwarnings('ignore')

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "AstroHunter-Verifier-R2/1.0"})

CANDIDATES = [
    {
        "tic": 140889464,
        "name": "HD 313350",
        "sector": 92,
        "ra": 277.19944495071,
        "dec": -19.1779718638346,
        "tmag": 8.9555,
        "period": 1.9559963,
        "t0_btjd": 3804.734189,
        "dur_hr": 2.0,
        "depth_ppm": 991.0,
        "furl": "https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/tess2025127075000-s0092-0000000140889464-0289-s_lc.fits",
    },
    {
        "tic": 32431480,
        "name": "TYC 5600-377-1",
        "sector": 91,
        "ra": 235.037464460071,
        "dec": -9.48395821857131,
        "tmag": 10.2621,
        "period": None,
        "t0_btjd": 3790.892651,
        "dur_hr": 3.0,
        "depth_ppm": 17224.0,
        "furl": "https://mast.stsci.edu/api/v0.1/Download/file/?uri=mast:TESS/product/tess2025099153000-s0091-0000000032431480-0288-s_lc.fits",
    },
]

def query_exofop(tic):
    url = f"https://exofop.ipac.caltech.edu/tess/target.php?id={int(tic)}&json"
    try:
        r = SESSION.get(url, timeout=25)
        r.raise_for_status()
        d = r.json()
        return {
            "n_tois": len(d.get("tois", [])),
            "tois": d.get("tois", [])[:3],
            "n_ctois": len(d.get("ctois", [])),
            "ctois": d.get("ctois", [])[:3],
            "n_tces": len(d.get("tces", [])),
            "tces": d.get("tces", [])[:5],
            "notes": d.get("notes", [])[:5],
            "stellar_params": d.get("stellar_parameters", [])[:2],
        }
    except Exception as e:
        return {"error": str(e)}

def query_vsx_direct(ra, dec, radius_arcsec=60.0):
    url = "https://www.aavso.org/vsx/index.php"
    params = {"view": "api.list", "ra": f"{ra:.6f}", "dec": f"{dec:.6f}",
              "radius": f"{radius_arcsec/3600.0:.5f}", "format": "json"}
    try:
        r = SESSION.get(url, params=params, timeout=20)
        if r.status_code == 200 and r.text.strip().startswith("{"):
            return r.json()
        return {"status": r.status_code, "text": r.text[:150]}
    except Exception as e:
        return {"error": str(e)}

def query_gaia_dr3(ra, dec, radius_arcsec=42.0):
    r_deg = radius_arcsec / 3600.0
    # 1. ESA Gaia TAP
    adql_esa = f"""
    SELECT TOP 30 source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe,
           non_single_star, radial_velocity, radial_velocity_error,
           teff_gspphot, logg_gspphot, distance_gspphot,
           DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec})) * 3600.0 AS sep_arcsec
    FROM gaiadr3.gaia_source
    WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {r_deg}))
    ORDER BY sep_arcsec ASC
    """
    try:
        r = SESSION.post("https://gea.esac.esa.int/tap-server/tap/sync",
                         data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_esa}, timeout=20)
        r.raise_for_status()
        return "ESA", pd.read_csv(StringIO(r.text)).to_dict(orient="records")
    except Exception as e1:
        pass
    # 2. VizieR TAP I/355/gaiadr3
    adql_viz = f"""
    SELECT TOP 30 Source AS source_id, RA_ICRS AS ra, DE_ICRS AS dec, Gmag AS phot_g_mean_mag,
           "BP-RP" AS bp_rp, Plx AS parallax, RUWE AS ruwe, NSS AS non_single_star,
           RV AS radial_velocity, e_RV AS radial_velocity_error, Teff AS teff_gspphot, logg AS logg_gspphot,
           DISTANCE(POINT('ICRS', RA_ICRS, DE_ICRS), POINT('ICRS', {ra}, {dec})) * 3600.0 AS sep_arcsec
    FROM "I/355/gaiadr3"
    WHERE 1=CONTAINS(POINT('ICRS', RA_ICRS, DE_ICRS), CIRCLE('ICRS', {ra}, {dec}, {r_deg}))
    ORDER BY sep_arcsec ASC
    """
    try:
        r = SESSION.post("https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
                         data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_viz}, timeout=25)
        r.raise_for_status()
        return "VizieR", pd.read_csv(StringIO(r.text)).to_dict(orient="records")
    except Exception as e2:
        return "ERROR", [{"error": f"ESA+VizieR failed: {e2}"}]

def load_fits_local(url, fname):
    fpath = os.path.join(OUT_DIR, fname)
    if not os.path.exists(fpath):
        r = SESSION.get(url, timeout=60)
        r.raise_for_status()
        with open(fpath, "wb") as f:
            f.write(r.content)
    with fits.open(fpath) as h:
        d = h[1].data
        t = np.array(d["TIME"], float)
        pdc = np.array(d["PDCSAP_FLUX"], float)
        sap = np.array(d["SAP_FLUX"], float)
        q = np.array(d["QUALITY"], int)
        crowdsap = h[1].header.get("CROWDSAP", np.nan)
    m = np.isfinite(t) & np.isfinite(pdc) & (q == 0)
    return t[m], pdc[m]/np.nanmedian(pdc[m]), sap[m]/np.nanmedian(sap[m]), float(crowdsap)

out = []
for c in CANDIDATES:
    tic = c["tic"]
    print(f"\n================ ROUND 2 VETTING: TIC {tic} ({c['name']}) ================")
    exofop = query_exofop(tic)
    print(f"ExoFOP: TOIs={exofop.get('n_tois')}, cTOIs={exofop.get('n_ctois')}, TCEs={exofop.get('n_tces')}, notes={len(exofop.get('notes', []))}")
    if exofop.get("tces"):
        print("  TCEs:", exofop["tces"][:3])

    vsx = query_vsx_direct(c["ra"], c["dec"], 60.0)
    print("VSX (60\"):", str(vsx)[:350])

    gsrc, gaia = query_gaia_dr3(c["ra"], c["dec"], 42.0)
    blends = []
    if gaia and "error" not in gaia[0]:
        p0 = gaia[0]
        g0 = p0.get("phot_g_mean_mag", c["tmag"])
        print(f"Gaia ({gsrc}) primary: G={g0:.2f}, BP-RP={p0.get('bp_rp')}, plx={p0.get('parallax')}, RUWE={p0.get('ruwe')}, NSS={p0.get('non_single_star')}, RV_err={p0.get('radial_velocity_error')}, Teff={p0.get('teff_gspphot')}, logg={p0.get('logg_gspphot')}")
        for nb in gaia[1:]:
            dg = nb.get("phot_g_mean_mag", 99) - g0
            fr = 10 ** (-0.4 * dg)
            if fr >= (c["depth_ppm"] / 1e6) * 0.5:
                blends.append({"source_id": str(nb.get("source_id")), "sep_as": round(nb["sep_arcsec"], 2), "G": round(nb["phot_g_mean_mag"], 2), "dG": round(dg, 2), "max_depth_ppm": round(fr*1e6, 0)})
        print(f"Gaia neighbors <42\": total={len(gaia)-1}, potential blend hosts={len(blends)}: {blends[:5]}")
    else:
        print(f"Gaia error: {gaia}")

    # Search ALL available TESS sectors (SPOC 2-min + QLP/TESS-SPOC)
    all_sectors = []
    sector_lcs = []
    try:
        sr = lk.search_lightcurve(f"TIC {tic}", author="SPOC")
        print(f"MAST SPOC light curves found: {len(sr)}")
        seen = set()
        for i, row in enumerate(sr.table):
            mission = str(row["mission"])
            expt = float(row["exptime"])
            if (mission, expt) in seen or expt > 1800:
                continue
            seen.add((mission, expt))
            all_sectors.append(f"{mission} ({int(expt)}s)")
            try:
                lc = sr[i].download()
                t_s = lc.time.value
                f_s = lc.flux.value
                m_s = np.isfinite(t_s) & np.isfinite(f_s)
                t_s, f_s = t_s[m_s], f_s[m_s] / np.nanmedian(f_s[m_s])
                sector_lcs.append((f"{mission} ({int(expt)}s)", t_s, f_s))
            except Exception as e:
                print(f"  Could not download {mission}: {e}")
    except Exception as e:
        print(f"MAST search error: {e}")

    # Always also load the discovery sector FITS directly
    t_disc, pdc_disc, sap_disc, csap = load_fits_local(c["furl"], f"r2_tic{tic}_s{c['sector']}.fits")

    extra_checks = {"all_spoc_sectors": all_sectors, "crowdsap_disc": csap}

    if c["period"] is not None:
        # Multi-transit: odd/even, secondary eclipse at phase 0.5, and check prior sectors!
        P = c["period"]
        t0 = c["t0_btjd"]
        dur_ph = (c["dur_hr"] / 24.0) / P

        # Check odd vs even on discovery sector
        cyc = np.round((t_disc - t0) / P).astype(int)
        ph = ((t_disc - t0 + 0.5*P) % P) / P - 0.5
        in_tr = np.abs(ph) < (dur_ph * 0.45)
        oot = (np.abs(ph) > dur_ph * 1.2) & (np.abs(ph) < 0.35)
        sec_tr = (np.abs(ph - 0.5) < dur_ph * 0.45) | (np.abs(ph + 0.5) < dur_ph * 0.45)

        odd_in = in_tr & (cyc % 2 != 0)
        even_in = in_tr & (cyc % 2 == 0)
        oot_med = np.nanmedian(pdc_disc[oot])
        oot_std = np.nanstd(pdc_disc[oot])

        odd_dep = (oot_med - np.nanmedian(pdc_disc[odd_in])) * 1e6
        odd_err = (oot_std / np.sqrt(np.sum(odd_in))) * 1e6
        even_dep = (oot_med - np.nanmedian(pdc_disc[even_in])) * 1e6
        even_err = (oot_std / np.sqrt(np.sum(even_in))) * 1e6
        oe_sig = abs(odd_dep - even_dep) / np.hypot(odd_err, even_err)

        sec_dep = (oot_med - np.nanmedian(pdc_disc[sec_tr])) * 1e6
        sec_err = (oot_std / np.sqrt(np.sum(sec_tr))) * 1e6
        sec_sig = sec_dep / sec_err

        extra_checks.update({
            "odd_depth_ppm": round(float(odd_dep), 1),
            "odd_err_ppm": round(float(odd_err), 1),
            "even_depth_ppm": round(float(even_dep), 1),
            "even_err_ppm": round(float(even_err), 1),
            "odd_even_diff_sig": round(float(oe_sig), 2),
            "sec_depth_ppm": round(float(sec_dep), 1),
            "sec_err_ppm": round(float(sec_err), 1),
            "sec_depth_sig": round(float(sec_sig), 2),
        })
        print(f"Odd/Even: odd={odd_dep:.0f}±{odd_err:.0f} ppm, even={even_dep:.0f}±{even_err:.0f} ppm (diff={oe_sig:.2f} sigma)")
        print(f"Secondary (ph=0.5): {sec_dep:.0f}±{sec_err:.0f} ppm ({sec_sig:.2f} sigma)")

        # Check all downloaded sectors at this period
        sec_depths = []
        for label, ts, fs in sector_lcs:
            phs = ((ts - t0 + 0.5*P) % P) / P - 0.5
            m_in = np.abs(phs) < (dur_ph * 0.45)
            m_oot = (np.abs(phs) > dur_ph * 1.2) & (np.abs(phs) < 0.35)
            if np.sum(m_in) > 3 and np.sum(m_oot) > 20:
                d_ppm = (np.nanmedian(fs[m_oot]) - np.nanmedian(fs[m_in])) * 1e6
                e_ppm = (np.nanstd(fs[m_oot]) / np.sqrt(np.sum(m_in))) * 1e6
                sec_depths.append({"sector": label, "depth_ppm": round(float(d_ppm), 1), "err_ppm": round(float(e_ppm), 1), "snr": round(float(d_ppm/e_ppm), 2)})
        extra_checks["multi_sector_depths"] = sec_depths
        print("Multi-sector depths at P=1.9560d:", sec_depths)

        # Plot odd/even + secondary + multi-sector
        fig, axes = plt.subplots(3, 1, figsize=(10, 10), constrained_layout=True)
        loc_p = np.abs(ph) < 0.15
        axes[0].plot(ph[loc_p & (cyc%2!=0)]*P*24, (pdc_disc[loc_p & (cyc%2!=0)]-1)*1e6, 'b.', ms=2.5, alpha=0.4, label=f'Odd ({odd_dep:.0f}±{odd_err:.0f} ppm)')
        axes[0].plot(ph[loc_p & (cyc%2==0)]*P*24, (pdc_disc[loc_p & (cyc%2==0)]-1)*1e6, 'r.', ms=2.5, alpha=0.4, label=f'Even ({even_dep:.0f}±{even_err:.0f} ppm)')
        axes[0].set_title(f"TIC {tic} ({c['name']}) | Odd vs Even (diff={oe_sig:.2f}σ) | P={P:.6f} d")
        axes[0].set_ylabel("Flux (ppm)")
        axes[0].legend()

        ph_sec = ((t_disc - t0) % P) / P - 0.5
        loc_s = np.abs(ph_sec) < 0.15
        axes[1].plot(ph_sec[loc_s]*P*24, (pdc_disc[loc_s]-1)*1e6, 'k.', ms=2.5, alpha=0.4)
        axes[1].axvspan(-c["dur_hr"]/2, c["dur_hr"]/2, color='orange', alpha=0.15)
        axes[1].set_title(f"Phase-0.5 Secondary Eclipse Check | {sec_dep:.0f}±{sec_err:.0f} ppm ({sec_sig:.2f}σ)")
        axes[1].set_ylabel("Flux (ppm)")

        for label, ts, fs in sector_lcs[:4]:
            phs = ((ts - t0 + 0.5*P) % P) / P - 0.5
            m_loc = np.abs(phs) < 0.15
            # bin 20-min
            bins = np.linspace(-0.15, 0.15, 45)
            bx, by = [], []
            for k in range(len(bins)-1):
                mk = m_loc & (phs >= bins[k]) & (phs < bins[k+1])
                if np.sum(mk) >= 2:
                    bx.append(0.5*(bins[k]+bins[k+1])*P*24)
                    by.append((np.nanmedian(fs[mk])-1)*1e6)
            axes[2].plot(bx, by, 'o-', ms=3, lw=1.2, label=label)
        axes[2].set_title("Multi-Sector Fold Comparison (20-min bins)")
        axes[2].set_xlabel("Hours from Mid-Transit")
        axes[2].set_ylabel("Flux (ppm)")
        axes[2].legend(fontsize=8)
        plot_path = os.path.join(PLOT_DIR, f"r2_vet_TIC_{tic}.png")
        fig.savefig(plot_path, dpi=130)
        plt.close(fig)
    else:
        # Single transit: search ALL downloaded sectors for any other deep dips (> 0.5%)!
        other_dips = []
        for label, ts, fs in sector_lcs:
            # 1-hour rolling median or simple dip search
            m_deep = fs < 0.992
            if np.sum(m_deep) >= 5:
                t_d = ts[m_deep]
                # cluster dips separated by > 0.5 d
                splits = np.where(np.diff(t_d) > 0.5)[0] + 1
                for grp in np.split(t_d, splits):
                    if len(grp) >= 3:
                        tc = float(np.median(grp))
                        dep = float((1.0 - np.min(fs[(ts >= grp[0]-0.05) & (ts <= grp[-1]+0.05)])) * 1e6)
                        other_dips.append({"sector": label, "btjd": round(tc, 4), "max_depth_ppm": round(dep, 0)})
        extra_checks["all_sector_dips_gt_0p8pct"] = other_dips
        print("All-sector dips >0.8%:", other_dips)

        fig, axes = plt.subplots(max(1, len(sector_lcs)), 1, figsize=(10, 3.5*max(1, len(sector_lcs))), constrained_layout=True)
        if len(sector_lcs) == 1:
            axes = [axes]
        for ax, (label, ts, fs) in zip(axes, sector_lcs):
            ax.plot(ts, fs, 'k.', ms=1.2, alpha=0.5)
            ax.set_title(f"TIC {tic} ({c['name']}) | {label}")
            ax.set_ylabel("Norm Flux")
        axes[-1].set_xlabel("BTJD")
        plot_path = os.path.join(PLOT_DIR, f"r2_vet_TIC_{tic}.png")
        fig.savefig(plot_path, dpi=130)
        plt.close(fig)

    out.append({
        "tic": tic,
        "name": c["name"],
        "exofop": exofop,
        "vsx_60as": vsx,
        "gaia_source": gsrc,
        "gaia_primary": gaia[0] if gaia and "error" not in gaia[0] else gaia,
        "gaia_n_neighbors_42as": max(0, len(gaia)-1) if gaia and "error" not in gaia[0] else None,
        "gaia_potential_blends": blends[:5],
        "extra_checks": extra_checks,
        "plot_path": plot_path,
    })

with open(os.path.join(OUT_DIR, "round2_exoplanet_vetting.json"), "w") as f:
    json.dump(out, f, indent=2, default=str)

print("\nSaved round2_exoplanet_vetting.json")
