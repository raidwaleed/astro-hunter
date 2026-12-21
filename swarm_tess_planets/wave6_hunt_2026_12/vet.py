"""Gates, shared ephemerides, known objects nearby and the pixel test for every survivor; resumable.

usage: vet.py TARGETS.pkl SURVEY.jsonl CACHE CATALOG_DIR VET.jsonl [workers]
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import gates
import pixels
from lc import load_star
from survey import clean

RATIOS = {"1": 1.0, "1/2": 0.5, "2": 2.0, "1/3": 1 / 3, "3": 3.0}


def sky_sep(ra, dec, r2, d2):
    """Arcminutes, small angles."""
    return 60 * np.hypot((np.asarray(r2) - ra) * np.cos(np.radians(dec)), np.asarray(d2) - dec)


def read_survey(path, targets):
    rows = [json.loads(ln) for ln in open(path) if ln.endswith("\n")]
    d = pd.DataFrame(rows).drop_duplicates("tic", keep="last")
    t = targets[["tic", "ra", "dec", "source_id", "phot_g_mean_mag", "parallax", "ruwe", "bp_rp", "ipd_frac_multi_peak"]]
    return d.merge(t, on="tic", how="left")


def known_objects(cats):
    """TOI, CTOI and T16 signals with positions and periods."""
    a = pd.read_csv(f"{cats}/toi.csv", low_memory=False)
    b = pd.read_csv(f"{cats}/ctoi.csv", low_memory=False)
    c = pd.read_csv(f"{cats}/t16.tab", sep="\t", low_memory=False)
    pos = __import__("astropy.coordinates", fromlist=["SkyCoord"]).SkyCoord(a.RA.to_numpy(str), a.Dec.to_numpy(str), unit=("hourangle", "deg"))
    k = [pd.DataFrame(dict(src="TOI", tic=a["TIC ID"], name=a.TOI.astype(str), p=a["Period (days)"], ra=pos.ra.deg, dec=pos.dec.deg)),
         pd.DataFrame(dict(src="CTOI", tic=b["TIC ID"], name=b.CTOI.astype(str), p=b["Period (days)"], ra=b.RA, dec=b.Dec)),
         pd.DataFrame(dict(src="T16", tic=c.TICID, name=c.TICID.astype(str), p=c.P_med, ra=c.ra, dec=c.dec))]
    k = pd.concat(k, ignore_index=True)
    for x in ("p", "ra", "dec", "tic"):
        k[x] = pd.to_numeric(k[x], errors="coerce")
    if len(k) < 15000:
        raise SystemExit("a catalogue of known signals is short; refusing to run")
    return k


def pileups(d, c, tol=0.003):
    """Other searched stars, any S/N above 7, with a commensurate period that dips at the same time."""
    s = d[(d.snr_red > 5) & (d.tic != c.tic)]
    out = []
    for r in RATIOS.values():
        q = s[np.abs(s.p / (c.p * r) - 1) < tol]
        for o in q.itertuples():
            p = max(o.p, c.p)
            n = np.round((3000 - c.t0) / c.p)   # compared in mid-mission, where most data are
            x = (c.t0 + n * c.p - o.t0 + o.p / 2) % o.p - o.p / 2
            sep = sky_sep(c.ra, c.dec, o.ra, o.dec) / 60
            if abs(x) < 0.15 and p > 0:
                out.append((int(o.tic), round(float(sep), 2), round(o.p, 5), round(o.depth_ppm)))
    return sorted(out, key=lambda v: v[1])


def near_known(k, c, arcmin=4.0):
    n = k[(np.abs(k.dec - c.dec) < 0.1) & (sky_sep(c.ra, c.dec, k.ra, k.dec) < arcmin) | (k.tic == c.tic)]
    out = []
    for o in n.itertuples():
        rel = next((f"P x{m}" for m, r in RATIOS.items() if o.p > 0 and abs(o.p / (c.p * r) - 1) < 0.01), "")
        if rel or o.tic == c.tic:
            out.append((o.src, o.name, round(float(sky_sep(c.ra, c.dec, o.ra, o.dec)), 2), round(o.p, 5), rel))
    return out


def pixel(a):
    c, cache = a
    try:
        meta, segs = load_star(c["tic"], [], cache)
        o, _, g = pixels.locate(c["tic"], meta["ra"], meta["dec"], c["phot_g_mean_mag"], c["p"], c["t0"], c["dur"],
                                c["depth_ppm"], [s["sector"] for s in segs])
    except Exception as exc:
        return dict(tic=c["tic"], px="ERROR", px_detail=repr(exc)[:200])
    return clean(o)


def main(targets, survey, cache, cats, outfile, workers=3):
    t = pd.read_pickle(targets)
    d = gates.apply(read_survey(survey, t))
    ok = d[d.fail.map(len) == 0].copy()
    k = known_objects(cats)
    ok["pile"] = [pileups(d, c) for c in ok.itertuples()]
    ok["known"] = [near_known(k, c) for c in ok.itertuples()]
    ok.drop(columns=["sectors"]).to_pickle(outfile + ".pkl")
    done = {}
    if os.path.exists(outfile):
        done = {j["tic"]: j for j in map(json.loads, open(outfile)) if j["px"] != "ERROR"}
    print(f"{len(d)} stars, {len(ok)} pass, {len(done)} with pixels", flush=True)
    jobs = [(c, cache) for c in ok.sort_values("snr_red", ascending=False).to_dict("records") if c["tic"] not in done]
    with ProcessPoolExecutor(int(workers)) as ex, open(outfile, "a") as f:
        for o in ex.map(pixel, jobs):
            f.write(json.dumps(o) + "\n")
            f.flush()
    print("FINISHED", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
