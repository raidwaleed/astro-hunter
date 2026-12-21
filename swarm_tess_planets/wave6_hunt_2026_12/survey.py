"""Download, search and measure every target; resumable (one JSON line per star)."""
from __future__ import annotations

import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import measure as M
import search as S
from lc import load_star

SNR_MEASURE = 7.0


def run_star(a):
    tic, sectors, rad, mass, cache = a
    out = dict(tic=int(tic), rad=rad, mass=mass)
    try:
        meta, segs = load_star(tic, sectors, cache)
        c = [x for x in (S.clean_segment(g, "det") for g in segs) if x]
        out.update(nsec=len(c), tmag=meta["tmag"])
        if not c:
            return {**out, "status": "NO_DATA"}
        out["sig1h_ppm"] = float(1e6 * np.median(np.concatenate([x[2] for x in c])) / 6 ** 0.5)
        r = S.search(c, rad, mass)
        out.update(r, status="OK")
        if r["snr"] >= SNR_MEASURE:
            out.update(M.measure(segs, r["p"], r["t0"] + offset(c), r["dur"]))
            out.update(M.apertures(segs, r["p"], r["t0"] + offset(c), r["dur"]))
    except Exception as exc:  # a failed star is listed as failed, never as empty
        out.update(status="ERROR", error=repr(exc)[:200])
    return out


def offset(c):
    """refine() folds absolute times, so its phase is already absolute."""
    return 0.0


def clean(o):
    return {k: (None if isinstance(v, (float, np.floating)) and not np.isfinite(v) else
                v.item() if isinstance(v, np.generic) else v) for k, v in o.items()}


def main(targets, outfile, cache, workers=9):
    d = pd.read_pickle(targets)
    done = set()
    if os.path.exists(outfile):
        with open(outfile) as f:
            for ln in f:
                j = json.loads(ln)
                if j["status"] != "ERROR":
                    done.add(j["tic"])
    jobs = [(r.tic, list(r.sec), r.rad, r.mass, cache) for r in d.itertuples() if r.tic not in done]
    t0 = time.time()
    print(f"{len(jobs)} to do, {len(done)} done", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(outfile, "a") as f:
        for i, o in enumerate(ex.map(run_star, jobs, chunksize=2), 1):
            f.write(json.dumps(clean(o)) + "\n")
            if i % 200 == 0:
                f.flush()
                print(i, f"{i / (time.time() - t0):.2f}/s", flush=True)
    print("FINISHED", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 9)
