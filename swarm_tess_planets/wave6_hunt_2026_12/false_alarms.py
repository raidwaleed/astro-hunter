"""False alarms: the survey's own search and gates on light curves that can hold no transit.

flip   the flux is turned upside down, so a dip can only be a flare, a spot or an instrument effect;
shift  every sector is moved by its own random time, so no real period lines up across sectors.
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import measure as M
import search as S
from lc import load_star
from survey import SNR_MEASURE, clean

COLS = ("det", "sml", "lag", "sys", "sap")


def one(a):
    tic, sec, rad, mass, cache, seed, kind = a
    out = dict(tic=int(tic), rad=rad, mass=mass, kind=kind)
    try:
        _, segs = load_star(tic, sec, cache)
        if kind == "flip":
            for g in segs:
                g.update({k: 2 - g[k] for k in COLS if k in g})
        else:
            off = np.cumsum(np.random.default_rng(seed).uniform(0, 14, len(segs)))
            for g, o in zip(segs, off):
                g["t"] = np.asarray(g["t"], float) + o
        c = [x for x in (S.clean_segment(g, "det") for g in segs) if x]
        if not c:
            return {**out, "status": "NO_DATA"}
        r = S.search(c, rad, mass)
        out.update(r, nsec=len(c), status="OK")
        if r["snr"] >= SNR_MEASURE:
            out.update(M.measure(segs, r["p"], r["t0"], r["dur"]))
            if out.get("snr_red", 0) >= 7.5:
                out.update(M.apertures(segs, r["p"], r["t0"], r["dur"]))
    except Exception as exc:
        out.update(status="ERROR", error=repr(exc)[:200])
    return clean(out)


if __name__ == "__main__":
    targets, cache, outfile, n, workers = *sys.argv[1:4], int(sys.argv[4]), int(sys.argv[5])
    d = pd.read_pickle(targets).sample(n, random_state=11)
    jobs = [(r.tic, list(r.sec), r.rad, r.mass, cache, 5000 + i, k)
            for i, r in enumerate(d.itertuples()) for k in ("flip", "shift")]
    with ProcessPoolExecutor(workers) as ex, open(outfile, "w") as f:
        for o in ex.map(one, jobs, chunksize=4):
            f.write(json.dumps(o) + "\n")
    print("FINISHED")
