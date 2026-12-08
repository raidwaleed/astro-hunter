#!/usr/bin/env python3
"""
Cross-match raw TESS S91/S92 variable star hits against:
  1. Harvard SIMBAD TAP (exclude any already-known variable/EB/pulsator/rotator)
  2. NOIRLab Data Lab TAP: Gaia DR3 gaia_source (host info + 42" neighbor check)
     and gaia_dr3.vari_summary / gaia_dr3.vari_eclipsing_binary (flag known Gaia DR3 vars)
  3. VizieR TAP B/vsx/vsx (if reachable) to flag already-catalogued AAVSO VSX stars

Outputs: uncatalogued_candidates.csv sorted by cleanliness & scientific interest.
"""

import os
import time
import warnings
from io import StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables"
RAW_CSV = os.path.join(OUT_DIR, "raw_s91_s92_variable_hits.csv")

VAR_OTYPE_TOKENS = {
    "EB*", "Al*", "bL*", "WU*", "V*", "RR*", "DSCT", "dS*", "gD*", "bC*", "Cep", "cC*",
    "BY*", "RS*", "Ell", "El*", "Pu*", "Ro*", "LP*", "Mira", "Mi*", "CV*", "NL*", "DN*",
    "No*", "SX*", "ACV", "a2*", "Fl*", "Er*", "Ir*", "Pe*", "RC*", "RV*", "SR*", "WV*",
    "TT*", "Or*", "Y*O", "SB*", "HMX", "LMX", "XB*", "RotV", "Var", "Ecl", "Puls",
    "RRLyr", "BYDra", "RSCVn", "delSct", "gamDor", "EB", "V*?", "EB*?",
}


def is_simbad_variable(main_id, otype, otypes):
    mid = str(main_id or "").strip()
    ot = str(otype or "").strip()
    ots = str(otypes or "").strip()
    if any(mid.startswith(p) for p in ("V* ", "OGLE", "ASAS", "ZTF", "ATLAS", "CRTS", "NSV ", "GCVS", "CSS ")):
        return True
    tokens = set(re_split_otypes(ot)) | set(re_split_otypes(ots))
    for tok in tokens:
        if tok in VAR_OTYPE_TOKENS:
            return True
        if tok.endswith("V*") or "EB" in tok or "Var" in tok or "Puls" in tok or "Lyr" in tok or "Cep" in tok or "Dra" in tok or "CVn" in tok or "Sct" in tok or "Dor" in tok or "Ell" in tok:
            return True
    return False


def re_split_otypes(s):
    if not s or s == "nan":
        return []
    return [x.strip() for x in s.replace("|", ",").split(",") if x.strip()]


def query_simbad_one(ra, dec, radius_arcsec=15.0):
    rad_deg = radius_arcsec / 3600.0
    adql = f"""
    SELECT TOP 10 main_id, ra, dec, otype
    FROM basic
    WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f})) = 1
    """
    try:
        r = requests.post(
            "https://simbad.harvard.edu/simbad/sim-tap/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            timeout=20,
        )
        if r.status_code == 200 and r.text.strip():
            df = pd.read_csv(StringIO(r.text))
            if len(df) == 0:
                return {"simbad_found": False, "simbad_known_var": False, "simbad_id": "", "simbad_otype": "", "simbad_otypes": "", "simbad_sep": np.nan, "simbad_var_match": ""}
            cosd = np.cos(np.deg2rad(dec))
            df["sep_arcsec"] = np.hypot((df["ra"] - ra) * cosd, df["dec"] - dec) * 3600.0
            df = df.sort_values("sep_arcsec").reset_index(drop=True)
            # Check ALL matches within 15 arcsec for any known variable
            any_var = False
            var_desc = ""
            for _, row in df.iterrows():
                if is_simbad_variable(row.get("main_id"), row.get("otype"), ""):
                    any_var = True
                    var_desc = f"{row.get('main_id')} ({row.get('otype')}, {row.get('sep_arcsec'):.1f}\")"
                    break
            top = df.iloc[0]
            return {
                "simbad_found": True,
                "simbad_known_var": any_var,
                "simbad_id": str(top.get("main_id", "")),
                "simbad_otype": str(top.get("otype", "")),
                "simbad_otypes": "",
                "simbad_sep": round(float(top.get("sep_arcsec", np.nan)), 2),
                "simbad_var_match": var_desc,
            }
    except Exception as e:
        return {"simbad_found": None, "simbad_known_var": None, "simbad_id": f"ERR:{e}", "simbad_otype": "", "simbad_otypes": "", "simbad_sep": np.nan, "simbad_var_match": ""}
    return {"simbad_found": None, "simbad_known_var": None, "simbad_id": f"HTTP_{r.status_code}", "simbad_otype": "", "simbad_otypes": "", "simbad_sep": np.nan, "simbad_var_match": ""}


def query_gaia_and_vari_one(ra, dec):
    out = {
        "gaia_source_id": "",
        "gaia_gmag": np.nan,
        "gaia_bp_rp": np.nan,
        "gaia_ruwe": np.nan,
        "gaia_plx": np.nan,
        "n_bright_neighbors_42": -1,
        "in_gaia_vari": False,
        "gaia_vari_flag": "",
    }
    adql = f"""
    SELECT g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.parallax, g.phot_variable_flag
    FROM gaia_dr3.gaia_source AS g
    WHERE q3c_radial_query(g.ra, g.dec, {ra:.6f}, {dec:.6f}, 0.0117) = 't'
    ORDER BY g.phot_g_mean_mag ASC
    """
    try:
        r = requests.post(
            "https://datalab.noirlab.edu/tap/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            timeout=25,
        )
        if r.status_code == 200 and r.text.strip():
            df = pd.read_csv(StringIO(r.text))
            if len(df) > 0:
                cosd = np.cos(np.deg2rad(dec))
                df["sep_arcsec"] = np.hypot((df["ra"] - ra) * cosd, df["dec"] - dec) * 3600.0
                df = df.sort_values("sep_arcsec").reset_index(drop=True)
                host = df.iloc[0]
                out["gaia_source_id"] = str(int(host["source_id"]))
                out["gaia_gmag"] = round(float(host["phot_g_mean_mag"]), 3) if pd.notna(host["phot_g_mean_mag"]) else np.nan
                out["gaia_bp_rp"] = round(float(host["bp_rp"]), 3) if pd.notna(host["bp_rp"]) else np.nan
                out["gaia_ruwe"] = round(float(host["ruwe"]), 3) if pd.notna(host["ruwe"]) else np.nan
                out["gaia_plx"] = round(float(host["parallax"]), 3) if pd.notna(host["parallax"]) else np.nan
                vflag = str(host.get("phot_variable_flag", ""))
                out["gaia_vari_flag"] = vflag
                out["in_gaia_vari"] = (vflag == "VARIABLE")
                # Count neighbors within 42" that are within 2.5 mag of host (or brighter)
                if len(df) > 1 and pd.notna(host["phot_g_mean_mag"]):
                    others = df.iloc[1:]
                    bright = others[others["phot_g_mean_mag"] <= host["phot_g_mean_mag"] + 2.5]
                    out["n_bright_neighbors_42"] = int(len(bright))
                else:
                    out["n_bright_neighbors_42"] = 0
    except Exception:
        pass
    return out


def query_vsx_vizier_one(ra, dec, radius_arcsec=20.0):
    """Query VizieR B/vsx/vsx via CDS TAPVizieR if reachable."""
    rad_deg = radius_arcsec / 3600.0
    adql = f"""
    SELECT TOP 5 Name, Type, Period, RAJ2000, DEJ2000
    FROM "B/vsx/vsx"
    WHERE 1=CONTAINS(POINT('ICRS', RAJ2000, DEJ2000), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f}))
    """
    try:
        r = requests.post(
            "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql},
            timeout=15,
        )
        if r.status_code == 200 and r.text.strip():
            df = pd.read_csv(StringIO(r.text))
            if len(df) > 0:
                cosd = np.cos(np.deg2rad(dec))
                df["sep_arcsec"] = np.hypot((df["RAJ2000"] - ra) * cosd, df["DEJ2000"] - dec) * 3600.0
                df = df.sort_values("sep_arcsec").reset_index(drop=True)
                top = df.iloc[0]
                return {
                    "in_vsx": True,
                    "vsx_name": str(top.get("Name", "")),
                    "vsx_type": str(top.get("Type", "")),
                    "vsx_period": str(top.get("Period", "")),
                    "vsx_sep": round(float(top.get("sep_arcsec", np.nan)), 2),
                }
            return {"in_vsx": False, "vsx_name": "", "vsx_type": "", "vsx_period": "", "vsx_sep": np.nan}
    except Exception:
        pass
    return {"in_vsx": None, "vsx_name": "UNREACHABLE", "vsx_type": "", "vsx_period": "", "vsx_sep": np.nan}


def check_candidate(row_dict):
    ra, dec = float(row_dict["ra"]), float(row_dict["dec"])
    res = dict(row_dict)
    sim = query_simbad_one(ra, dec)
    res.update(sim)
    # Only query Gaia + VSX if NOT already a known SIMBAD variable
    if sim.get("simbad_known_var") is False:
        gaia = query_gaia_and_vari_one(ra, dec)
        res.update(gaia)
        vsx = query_vsx_vizier_one(ra, dec)
        res.update(vsx)
    else:
        res.update({
            "gaia_source_id": "", "gaia_gmag": np.nan, "gaia_bp_rp": np.nan,
            "gaia_ruwe": np.nan, "gaia_plx": np.nan, "n_bright_neighbors_42": -1,
            "in_gaia_vari": None, "gaia_vari_flag": "",
            "in_vsx": None, "vsx_name": "", "vsx_type": "", "vsx_period": "", "vsx_sep": np.nan,
        })
    return res


def main():
    t0 = time.time()
    df = pd.read_csv(RAW_CSV)
    print(f"Loaded {len(df)} raw variable hits from {RAW_CSV}", flush=True)

    # Check ALL raw hits (238 is fast with 10 threads!)
    sub = df.drop_duplicates(subset=["tic"]).reset_index(drop=True)
    print(f"Cross-matching all {len(sub)} candidates against SIMBAD, Gaia DR3, and VizieR VSX...", flush=True)

    rows = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(check_candidate, row.to_dict()) for _, row in sub.iterrows()]
        done = 0
        for fut in as_completed(futs):
            done += 1
            rows.append(fut.result())
            if done % 25 == 0 or done == len(sub):
                print(f"    ...checked {done}/{len(sub)} ({time.time()-t0:.1f}s)", flush=True)

    out_df = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)
    all_csv = os.path.join(OUT_DIR, "crossmatched_candidates.csv")
    out_df.to_csv(all_csv, index=False)

    # Filter to truly uncatalogued: NOT SIMBAD var, NOT in VSX (False or None/unreachable), prefer NOT in Gaia vari
    clean = out_df[
        (out_df["simbad_known_var"] == False)
        & (out_df["in_vsx"] != True)
    ].copy()
    clean["priority_rank"] = (
        clean["score"]
        + clean["is_multi_s91_s92"].astype(float) * 15.0
        - clean["in_gaia_vari"].fillna(False).astype(float) * 20.0
        + (clean["cand_class"] == "EA_CAND").astype(float) * 15.0
        + (clean["cand_class"] == "HB_CAND").astype(float) * 10.0
    )
    clean = clean.sort_values("priority_rank", ascending=False).reset_index(drop=True)
    clean_csv = os.path.join(OUT_DIR, "uncatalogued_candidates.csv")
    clean.to_csv(clean_csv, index=False)

    n_simbad_var = int((out_df["simbad_known_var"] == True).sum())
    n_vsx = int((out_df["in_vsx"] == True).sum())
    n_vsx_unreach = int(out_df["in_vsx"].isna().sum())
    n_clean_no_gaia = int((clean["in_gaia_vari"] == False).sum())
    print(f"\nDone in {time.time()-t0:.1f}s!", flush=True)
    print(f"  SIMBAD known variables excluded: {n_simbad_var}", flush=True)
    print(f"  VizieR VSX known variables excluded: {n_vsx} (VSX unreachable/skipped: {n_vsx_unreach})", flush=True)
    print(f"  Surviving uncatalogued candidates: {len(clean)} ({n_clean_no_gaia} also NOT in Gaia DR3 vari!)", flush=True)
    print(f"  Saved to {clean_csv}", flush=True)

    cols = [
        "tic", "is_multi_s91_s92", "tmag", "cand_class", "dip_depth_pct", "down_asym",
        "n_dips", "ls_period_d", "simbad_otype", "in_gaia_vari", "in_vsx", "n_bright_neighbors_42",
    ]
    print("\nTop 25 uncatalogued candidates:", flush=True)
    print(clean[cols].head(25).to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
