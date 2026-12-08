#!/usr/bin/env python3
"""
Real-Time ZTF Supernova / Extragalactic Transient Hunter (Swarm Worker: brown-dwarfs)
Queries ALeRCE ZTF REST API (stamp_classifier=SN) + Fink REST API (Early SN Ia / SN candidate),
fetches full ZTF g/r light curves + non-detection upper limits, vets against:
  1. IAU TNS (via Fink d:tns alert history + Fink /api/v1/resolver TNS lookup)
  2. Asteroid / AGN / QSO / CV / Stellar variable filters (Fink d:roid, d:cdsxmatch,
     ALeRCE lc_classifier, and Harvard SIMBAD TAP 5" & 20" host-galaxy check)
  3. Clean positive-flux detections (isdiffpos > 0, ndet >= 2, min_mag < 19.5)
  4. Legacy Survey DR10 host-galaxy cutout (pixscale=0.3", size=128)
Saves unreported_transients.csv, all_vetted_candidates.csv, and 2-panel diagnostic PNGs
in /Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_supernovae/.
"""

import os
import time
import math
from io import BytesIO
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
import pandas as pd
import requests
from astropy.time import Time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT_DIR = "/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_supernovae"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

ALERCE_BASE = "https://api.alerce.online/ztf/v1"
FINK_BASE = "https://fink-portal.org/api/v1"
HARVARD_SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"

BAD_SIMBAD_OTYPES = {
    "QSO", "QSO?", "AGN", "AGN?", "Sy1", "Sy2", "SyG", "BLL", "Bla", "BZG",
    "CV*", "CV?", "No*", "No?", "DN*", "NL*", "AM*", "SN*", "SN?",
    "V*", "V*?", "RR*", "Mi*", "LP*", "EB*", "EA*", "EW*", "BY*", "RS*",
    "Fl*", "PM*", "*", "WD*", "WD?", "BD*", "BD?", "Y*O", "Y*?", "C*", "S*",
}
HOST_GALAXY_OTYPES = {"G", "GiG", "GiC", "GiP", "BiC", "IG", "EmG", "LSB", "PaG", "GrG", "H2G", "rG", "SBG", "AGN", "Sy2", "Sy1"}
BAD_FINK_CDS = {
    "QSO", "AGN", "Seyfert_1", "Seyfert_2", "BLLac", "Blazar", "CataclyV*",
    "Nova", "DwarfNova", "RRLyr", "Mira", "EclBin", "Star", "PM*", "WhiteDwarf",
    "V*", "SN", "SuperNova",
}
BAD_ALERCE_LC = {"AGN", "QSO", "Blazar", "CV/Nova", "RRL", "CEP", "DSCT", "E", "EA", "EB/EW", "LPV", "Periodic-Other", "YSO"}


def mjd_to_utc(mjd):
    try:
        return Time(float(mjd), format="mjd", scale="utc").iso[:19]
    except Exception:
        return ""


def fetch_alerce_sn(page_size=50):
    """Fetch freshest SN candidates from ALeRCE ZTF stamp_classifier."""
    url = f"{ALERCE_BASE}/objects/"
    params = {
        "classifier": "stamp_classifier",
        "class": "SN",
        "ndet": 2,
        "order_by": "firstmjd",
        "order_mode": "DESC",
        "page_size": page_size,
    }
    out = []
    try:
        r = requests.get(url, params=params, timeout=25)
        if r.status_code == 200:
            items = r.json().get("items", [])
            for it in items:
                oid = str(it.get("oid", "")).strip()
                if not oid:
                    continue
                out.append({
                    "oid": oid,
                    "ra": float(it["meanra"]) if it.get("meanra") is not None else np.nan,
                    "dec": float(it["meandec"]) if it.get("meandec") is not None else np.nan,
                    "first_mjd": float(it["firstmjd"]) if it.get("firstmjd") is not None else np.nan,
                    "last_mjd": float(it["lastmjd"]) if it.get("lastmjd") is not None else np.nan,
                    "ndet_api": int(it.get("ndet", 0) or 0),
                    "alerce_sn_prob": float(it.get("probability", np.nan)) if it.get("probability") is not None else np.nan,
                    "source_feed": "ALeRCE",
                    "fink_class_init": "",
                })
            print(f"    ALeRCE stamp_classifier=SN: {len(out)} candidates fetched", flush=True)
        else:
            print(f"    ALeRCE HTTP {r.status_code}: {r.text[:160]}", flush=True)
    except Exception as e:
        print(f"    ALeRCE error: {e}", flush=True)
    return out


def fetch_fink_sn(n=50):
    """Fetch freshest Early SN Ia and SN candidates from Fink REST API."""
    out = []
    for cls in ("Early SN Ia candidate", "SN candidate"):
        try:
            r = requests.get(
                f"{FINK_BASE}/latests",
                params={"class": cls, "n": n, "output-format": "json"},
                timeout=25,
            )
            if r.status_code == 200:
                rows = r.json()
                if isinstance(rows, list):
                    for it in rows:
                        oid = str(it.get("i:objectId", "")).strip()
                        if not oid:
                            continue
                        jd = it.get("i:jd")
                        mjd = float(jd) - 2400000.5 if jd is not None else np.nan
                        out.append({
                            "oid": oid,
                            "ra": float(it["i:ra"]) if it.get("i:ra") is not None else np.nan,
                            "dec": float(it["i:dec"]) if it.get("i:dec") is not None else np.nan,
                            "first_mjd": mjd,
                            "last_mjd": mjd,
                            "ndet_api": int(it.get("i:ndethist", 1) or 1),
                            "alerce_sn_prob": np.nan,
                            "source_feed": f"Fink({cls})",
                            "fink_class_init": cls,
                        })
                    print(f"    Fink '{cls}': {len(rows)} alerts fetched", flush=True)
            else:
                print(f"    Fink '{cls}' HTTP {r.status_code}", flush=True)
        except Exception as e:
            print(f"    Fink '{cls}' error: {e}", flush=True)
    return out


def fetch_alerce_lightcurve(oid):
    try:
        r = requests.get(f"{ALERCE_BASE}/objects/{oid}/lightcurve", timeout=20)
        if r.status_code == 200:
            js = r.json()
            return js.get("detections", []), js.get("non_detections", [])
    except Exception:
        pass
    return [], []


def fetch_alerce_probs(oid):
    try:
        r = requests.get(f"{ALERCE_BASE}/objects/{oid}/probabilities", timeout=15)
        if r.status_code == 200:
            rows = r.json()
            if isinstance(rows, list):
                best = {}
                for row in rows:
                    clf = row.get("classifier_name", "")
                    rank = row.get("ranking", 99)
                    if rank == 1:
                        best[clf] = (row.get("class_name", ""), float(row.get("probability", 0.0)))
                return best
    except Exception:
        pass
    return {}


def fetch_fink_object(oid):
    """Fetch full Fink alert history for a ZTF objectId (gives d:tns, d:cdsxmatch, d:roid, lightcurve)."""
    try:
        r = requests.post(
            f"{FINK_BASE}/objects",
            json={"objectId": oid, "output-format": "json"},
            timeout=20,
        )
        if r.status_code == 200:
            rows = r.json()
            if isinstance(rows, list):
                return rows
    except Exception:
        pass
    return []


def check_fink_tns_resolver(oid, ra, dec):
    """Cross-check IAU TNS via Fink resolver by objectId (and cone search if supported)."""
    # 1. By ZTF name
    try:
        r = requests.post(
            f"{FINK_BASE}/resolver",
            json={"resolver": "tns", "name": oid},
            timeout=12,
        )
        if r.status_code == 200:
            js = r.json()
            if isinstance(js, list) and len(js) > 0:
                for item in js:
                    dname = str(item.get("d:fullname", "") or item.get("d:name", "") or item.get("fullname", "")).strip()
                    if dname:
                        return True, dname
    except Exception:
        pass
    return False, ""


def check_simbad(ra, dec, radius_as=20.0):
    rad_deg = radius_as / 3600.0
    adql = (
        f"SELECT main_id, otype, ra, dec FROM basic "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {rad_deg:.6f}))"
    )
    for attempt in range(2):
        try:
            r = requests.post(
                HARVARD_SIMBAD_TAP,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": adql},
                timeout=12,
            )
            if r.status_code == 200:
                rows = r.json().get("data", [])
                cosd = math.cos(math.radians(dec))
                out = []
                for main_id, otype, sra, sdec in rows:
                    sep = math.hypot((ra - float(sra)) * cosd * 3600.0, (dec - float(sdec)) * 3600.0)
                    out.append((sep, str(main_id).strip(), str(otype).strip()))
                out.sort(key=lambda x: x[0])
                return out
        except Exception:
            if attempt == 0:
                time.sleep(0.5)
    return []


def fetch_ls_cutout(ra, dec, pixscale=0.3, size=128):
    url = (
        f"https://www.legacysurvey.org/viewer/jpeg-cutout"
        f"?ra={ra:.6f}&dec={dec:.6f}&layer=ls-dr10&pixscale={pixscale}&size={size}"
    )
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            im = Image.open(BytesIO(r.content)).convert("RGB")
            arr = np.asarray(im, dtype=float)
            # Check if image is completely blank/black (outside LS-DR10 footprint)
            in_fp = float(arr.mean()) > 3.0 and float(arr.std()) > 2.0
            return im, in_fp
    except Exception:
        pass
    return None, False


def make_diagnostic_plot(cand, dets, nondets, im_ls, out_path):
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(11.2, 4.4), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Left panel: ZTF g/r light curve
    mjd_ref = min(d["mjd"] for d in dets)
    band_cfg = {1: ("ZTF-g", "#1f9d55", "o"), 2: ("ZTF-r", "#d62728", "s"), 3: ("ZTF-i", "#9467bd", "^")}
    for fid, (lbl, col, mk) in band_cfg.items():
        bd = [d for d in dets if d["fid"] == fid]
        if bd:
            ts = [d["mjd"] - mjd_ref for d in bd]
            ms = [d["mag"] for d in bd]
            es = [d["err"] for d in bd]
            ax0.errorbar(ts, ms, yerr=es, fmt=mk, color=col, markersize=6, capsize=2.5, lw=1.2, label=f"{lbl} ({len(bd)} det)")

        # Recent non-detections (within 15 days before first detection)
        bnd = [nd for nd in nondets if nd["fid"] == fid and (mjd_ref - 15.0) <= nd["mjd"] <= (max(d["mjd"] for d in dets) + 2.0)]
        if bnd:
            ax0.scatter([nd["mjd"] - mjd_ref for nd in bnd], [nd["lim"] for nd in bnd],
                        marker="v", s=24, facecolors="none", edgecolors=col, alpha=0.55, label=f"{lbl} upper lim")

    ax0.invert_yaxis()
    ax0.set_xlabel(f"Days since first detection (MJD {mjd_ref:.2f} / {cand['first_utc'][:10]})", fontsize=9)
    ax0.set_ylabel("ZTF Difference Magnitude (AB)", fontsize=9)
    ax0.grid(True, alpha=0.3, ls="--")
    ax0.legend(fontsize=8, loc="best")
    ax0.set_title(
        f"{cand['oid']} | ndet={cand['ndet']} | min_mag={cand['min_mag']:.2f} | {cand['trend']}\n"
        f"TNS: {cand['tns_status']} | ALeRCE SN={cand['alerce_sn_prob_str']} | Fink: {cand['fink_class']}",
        fontsize=9,
    )

    # Right panel: LS-DR10 host galaxy cutout (38.4" x 38.4")
    if im_ls is not None:
        ax1.imshow(im_ls)
    else:
        ax1.text(0.5, 0.5, "Outside LS-DR10 / NA", ha="center", va="center", transform=ax1.transAxes)
    ctr = 64.0
    ax1.axhline(ctr, color="cyan", lw=0.7, alpha=0.7)
    ax1.axvline(ctr, color="cyan", lw=0.7, alpha=0.7)
    # 5" radius dashed circle (5 / 0.3 = 16.67 px)
    theta = np.linspace(0, 2 * np.pi, 100)
    ax1.plot(ctr + 16.67 * np.cos(theta), ctr + 16.67 * np.sin(theta), color="yellow", ls="--", lw=0.9, alpha=0.8)
    ax1.set_title(
        f"LS-DR10 Optical (38.4\"x38.4\", 5\" circle)\n"
        f"RA={cand['ra']:.5f}, Dec={cand['dec']:.5f} | Host: {cand['simbad_host_20as']}",
        fontsize=8.5,
    )
    ax1.axis("off")

    plt.tight_layout()
    plt.savefig(out_path, dpi=140)
    plt.close(fig)


def vet_one_candidate(cand):
    oid = cand["oid"]

    # 1. Fetch ALeRCE lightcurve + probabilities AND Fink object history
    al_dets, al_nondets = fetch_alerce_lightcurve(oid)
    al_probs = fetch_alerce_probs(oid)
    fink_rows = fetch_fink_object(oid)

    # Parse clean positive detections (prefer ALeRCE, fall back to Fink)
    dets = []
    nondets = []
    if al_dets:
        for d in al_dets:
            ispos = d.get("isdiffpos")
            if ispos in (-1, "-1", "f", False):
                continue
            mag = d.get("magpsf")
            mjd = d.get("mjd")
            fid = d.get("fid")
            if mag is None or mjd is None or fid is None:
                continue
            err = d.get("sigmapsf", 0.1)
            dets.append({"mjd": float(mjd), "fid": int(fid), "mag": float(mag), "err": float(err if err is not None else 0.1)})
        for nd in al_nondets:
            if nd.get("mjd") is not None and nd.get("diffmaglim") is not None and nd.get("fid") is not None:
                nondets.append({"mjd": float(nd["mjd"]), "fid": int(nd["fid"]), "lim": float(nd["diffmaglim"])})
    elif fink_rows:
        for d in fink_rows:
            ispos = str(d.get("i:isdiffpos", "t")).lower()
            if ispos in ("f", "-1", "false", "0"):
                continue
            mag = d.get("i:magpsf")
            jd = d.get("i:jd")
            fid = d.get("i:fid")
            if mag is None or jd is None or fid is None:
                continue
            err = d.get("i:sigmapsf", 0.1)
            dets.append({"mjd": float(jd) - 2400000.5, "fid": int(fid), "mag": float(mag), "err": float(err if err is not None else 0.1)})

    dets.sort(key=lambda x: x["mjd"])
    if len(dets) < 2:
        return {"oid": oid, "status": "LOW_NDET", "reason": f"ndet_pos={len(dets)} < 2"}

    min_mag = min(d["mag"] for d in dets)
    if min_mag >= 19.5:
        return {"oid": oid, "status": "TOO_FAINT", "reason": f"min_mag={min_mag:.2f} >= 19.5"}

    first_mjd = dets[0]["mjd"]
    last_mjd = dets[-1]["mjd"]
    baseline_d = last_mjd - first_mjd
    first_mag = dets[0]["mag"]
    last_mag = dets[-1]["mag"]
    delta_mag = last_mag - first_mag  # negative = brightening (rising), positive = fading
    if delta_mag <= -0.15:
        trend = f"RISING ({delta_mag:+.2f}m/{baseline_d:.1f}d)"
    elif delta_mag >= 0.15:
        trend = f"FADING ({delta_mag:+.2f}m/{baseline_d:.1f}d)"
    else:
        trend = f"FLAT ({delta_mag:+.2f}m/{baseline_d:.1f}d)"

    # Coordinates (refine from Fink if missing)
    ra, dec = cand["ra"], cand["dec"]
    if (math.isnan(ra) or math.isnan(dec)) and fink_rows:
        ra = float(fink_rows[0].get("i:ra", np.nan))
        dec = float(fink_rows[0].get("i:dec", np.nan))

    # 2. Check Fink metadata (TNS, SSO/asteroid, CDS xmatch, classification)
    tns_name = ""
    fink_cds = ""
    fink_roid = 0
    fink_cls = cand.get("fink_class_init", "")
    for fr in fink_rows:
        t = str(fr.get("d:tns", "") or "").strip()
        if t and t.lower() not in ("unknown", "none", "nan", ""):
            tns_name = t
        c = str(fr.get("d:cdsxmatch", "") or "").strip()
        if c and c.lower() not in ("unknown", "none", "nan", "fail", ""):
            fink_cds = c
        rd = int(fr.get("d:roid", 0) or 0)
        if rd > fink_roid:
            fink_roid = rd
        vc = str(fr.get("v:classification", "") or "").strip()
        if vc and not fink_cls:
            fink_cls = vc

    if not tns_name:
        in_tns_res, tns_res_name = check_fink_tns_resolver(oid, ra, dec)
        if in_tns_res:
            tns_name = tns_res_name

    # ALeRCE classifier info
    st_cls, st_prob = al_probs.get("stamp_classifier", ("", cand.get("alerce_sn_prob", np.nan)))
    lc_cls, lc_prob = al_probs.get("lc_classifier", ("", 0.0))

    # 3. Harvard SIMBAD check (5" nuclear/contam + 20" host galaxy)
    sim_matches = check_simbad(ra, dec, radius_as=20.0) if not (math.isnan(ra) or math.isnan(dec)) else []
    sim_5as = ""
    sim_host_20as = "None in SIMBAD (<20\")"
    bad_simbad = False
    for sep, mid, otype in sim_matches:
        if sep <= 5.0:
            sim_5as = f"{mid} ({otype}) @{sep:.1f}\""
            if otype in BAD_SIMBAD_OTYPES:
                bad_simbad = True
        if otype in HOST_GALAXY_OTYPES and sim_host_20as.startswith("None"):
            sim_host_20as = f"{mid} ({otype}) @{sep:.1f}\""

    # 4. Decision logic
    status = "UNREPORTED_CAND"
    reason = "Clean unreported transient"
    if tns_name:
        status = "IN_TNS"
        reason = f"Already in TNS: {tns_name}"
    elif fink_roid in (1, 2, 3):
        status = "ASTEROID"
        reason = f"Fink roid={fink_roid}"
    elif fink_cds in BAD_FINK_CDS:
        status = "CONTAM_CDS"
        reason = f"Fink CDS={fink_cds}"
    elif bad_simbad:
        status = "CONTAM_SIMBAD"
        reason = f"SIMBAD 5\": {sim_5as}"
    elif lc_cls in BAD_ALERCE_LC and lc_prob > 0.60:
        status = "CONTAM_LC"
        reason = f"ALeRCE lc={lc_cls} ({lc_prob:.2f})"
    elif baseline_d < 0.04 and len(dets) <= 2:
        status = "SINGLE_NIGHT"
        reason = f"baseline={baseline_d*24:.1f}h"

    out = {
        "oid": oid,
        "status": status,
        "reason": reason,
        "ra": round(ra, 6),
        "dec": round(dec, 6),
        "first_mjd": round(first_mjd, 5),
        "last_mjd": round(last_mjd, 5),
        "first_utc": mjd_to_utc(first_mjd),
        "last_utc": mjd_to_utc(last_mjd),
        "baseline_days": round(baseline_d, 2),
        "ndet": len(dets),
        "min_mag": round(min_mag, 3),
        "first_mag": round(first_mag, 3),
        "last_mag": round(last_mag, 3),
        "delta_mag": round(delta_mag, 3),
        "trend": trend,
        "alerce_sn_prob": round(st_prob, 3) if (st_prob is not None and not math.isnan(st_prob)) else np.nan,
        "alerce_sn_prob_str": f"{st_prob:.2f}" if (st_prob is not None and not math.isnan(st_prob)) else "NA",
        "alerce_lc_class": f"{lc_cls}({lc_prob:.2f})" if lc_cls else "",
        "fink_class": fink_cls or "NA",
        "fink_cds": fink_cds,
        "tns_status": tns_name if tns_name else "NOT IN TNS",
        "simbad_5as": sim_5as or "None",
        "simbad_host_20as": sim_host_20as,
        "source_feed": cand["source_feed"],
        "alerce_url": f"https://alerce.online/object/{oid}",
        "fink_url": f"https://fink-portal.org/{oid}",
        "ls_viewer_url": f"https://www.legacysurvey.org/viewer?ra={ra:.6f}&dec={dec:.6f}&layer=ls-dr10&zoom=15",
        "tns_search_url": f"https://www.wis-tns.org/search?ra={ra:.5f}&decl={dec:.5f}&radius=10&coords_unit=arcsec",
        "_dets": dets,
        "_nondets": nondets,
    }
    return out


def main():
    t0 = time.time()
    print("[1/4] Querying ALeRCE ZTF + Fink REST APIs for freshest SN/transient candidates...", flush=True)
    al_list = fetch_alerce_sn(page_size=50)
    fk_list = fetch_fink_sn(n=50)

    # Merge and deduplicate by oid (prefer ALeRCE metadata when present, keep freshest)
    merged = {}
    for row in al_list + fk_list:
        oid = row["oid"]
        if oid not in merged:
            merged[oid] = row
        else:
            if math.isnan(merged[oid]["alerce_sn_prob"]) and not math.isnan(row["alerce_sn_prob"]):
                merged[oid]["alerce_sn_prob"] = row["alerce_sn_prob"]
            if not merged[oid]["fink_class_init"] and row["fink_class_init"]:
                merged[oid]["fink_class_init"] = row["fink_class_init"]
            if not math.isnan(row["first_mjd"]):
                if math.isnan(merged[oid]["first_mjd"]) or row["first_mjd"] > merged[oid]["first_mjd"]:
                    merged[oid]["first_mjd"] = row["first_mjd"]

    cands = list(merged.values())
    if not cands:
        print("No candidates returned from ALeRCE or Fink.")
        return

    # Sort freshest first and keep candidates within last 14 days of newest alert (or top 35 freshest)
    valid_mjds = [c["first_mjd"] for c in cands if not math.isnan(c["first_mjd"])]
    max_mjd = max(valid_mjds) if valid_mjds else 0.0
    cands.sort(key=lambda c: c["first_mjd"] if not math.isnan(c["first_mjd"]) else 0.0, reverse=True)
    recent = [c for c in cands if not math.isnan(c["first_mjd"]) and c["first_mjd"] >= (max_mjd - 14.0)]
    if len(recent) < 15:
        recent = cands[:35]
    else:
        recent = recent[:35]

    print(f"[2/4] Vetting top {len(recent)} freshest unique ZTF candidates (newest MJD={max_mjd:.2f} / {mjd_to_utc(max_mjd)})...", flush=True)

    vetted = []
    counts = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(vet_one_candidate, c) for c in recent]
        for fut in as_completed(futs):
            res = fut.result()
            st = res["status"]
            counts[st] = counts.get(st, 0) + 1
            vetted.append(res)
            if st == "UNREPORTED_CAND":
                print(
                    f"    [UNREPORTED!] {res['oid']} | RA={res['ra']:.5f}, Dec={res['dec']:.5f} | "
                    f"ndet={res['ndet']}, min_mag={res['min_mag']:.2f}, {res['trend']} | "
                    f"ALeRCE={res['alerce_sn_prob_str']} | Fink={res['fink_class']} | Host={res['simbad_host_20as']}",
                    flush=True,
                )
            elif st == "IN_TNS":
                print(f"    [IN_TNS] {res['oid']} -> {res['tns_status']} (min_mag={res['min_mag']:.2f}, ndet={res['ndet']})", flush=True)

    print(f"[3/4] Vetting complete in {time.time()-t0:.1f}s! Breakdown: {counts}", flush=True)

    # Save full audit table
    audit_rows = [{k: v for k, v in r.items() if not k.startswith("_")} for r in vetted]
    pd.DataFrame(audit_rows).to_csv(os.path.join(OUT_DIR, "all_vetted_candidates.csv"), index=False)

    # Filter unreported candidates, download LS-DR10 cutouts & render 2-panel PNGs
    unrep = [r for r in vetted if r["status"] == "UNREPORTED_CAND"]
    unrep.sort(key=lambda r: (r["min_mag"], -r["ndet"]))

    final_rows = []
    for idx, r in enumerate(unrep[:15]):
        im_ls, in_fp = fetch_ls_cutout(r["ra"], r["dec"], pixscale=0.3, size=128)
        r["ls_dr10_in_footprint"] = in_fp
        plot_path = os.path.join(PLOT_DIR, f"{idx+1:02d}_{r['oid']}_diag.png")
        make_diagnostic_plot(r, r["_dets"], r["_nondets"], im_ls, plot_path)
        r["plot_path"] = plot_path
        final_rows.append({k: v for k, v in r.items() if not k.startswith("_")})

    out_csv = os.path.join(OUT_DIR, "unreported_transients.csv")
    if final_rows:
        pd.DataFrame(final_rows).to_csv(out_csv, index=False)
        print(f"[4/4] Saved {len(final_rows)} unreported ZTF transient candidates to {out_csv} + PNGs in {PLOT_DIR}", flush=True)
    else:
        pd.DataFrame(columns=["oid", "ra", "dec", "first_utc", "last_utc", "ndet", "min_mag", "trend", "tns_status", "alerce_url", "fink_url", "ls_viewer_url", "plot_path"]).to_csv(out_csv, index=False)
        print(f"[4/4] 0 unreported candidates survived all filters (saved empty {out_csv}).", flush=True)


if __name__ == "__main__":
    main()
