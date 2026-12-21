"""Detection rate: synthetic transits put into targets' own light curves and searched blind."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import batman
import numpy as np
import pandas as pd

import gates
import measure as M
import search as S
from lc import load_star
from survey import clean

ATT = 0.90  # QLP's own detrending acts before we can inject; its share of the attenuation


def model(t, p, t0, rp_rs, a_rs, b):
    m = batman.TransitParams()
    m.t0, m.per, m.rp, m.a, m.ecc, m.w, m.u, m.limb_dark = t0, p, rp_rs, a_rs, 0, 90, [0.35, 0.25], "quadratic"
    m.inc = np.degrees(np.arccos(b / a_rs))
    return batman.TransitModel(m, t, supersample_factor=5, exp_time=0.0139).light_curve(m) - 1


def one(a):
    tic, sec, rad, mass, tmag, cache, seed = a
    rng = np.random.default_rng(seed)
    _, segs = load_star(tic, sec, cache)
    p = float(np.exp(rng.uniform(np.log(0.6), np.log(12.0))))
    rp = float(np.exp(rng.uniform(np.log(1.5), np.log(11.0))))
    b, t0 = float(rng.uniform(0, 0.85)), float(rng.uniform(0, p))
    a_rs = 4.2083 * p ** (2 / 3) * (mass / rad ** 3) ** (1 / 3)
    for g in segs:
        y = 1 + ATT * model(np.asarray(g["t"], float), p, t0, rp / 109.08 / rad, a_rs, b)
        for k in ("det", "sml", "lag", "sys", "sap"):
            if k in g:
                g[k] = g[k] * y
    out = dict(tic=tic, tmag=tmag, rad=rad, inj_p=p, inj_rp=rp, inj_b=b)
    c = [x for x in (S.clean_segment(g, "det") for g in segs) if x]
    if not c:
        return out
    r = S.search(c, rad, mass)
    out.update(r, nsec=len(c), found=abs(r["p"] / p - 1) < 0.003,
               found_alias=any(abs(r["p"] / p / m - 1) < 0.003 for m in (1, 2, 0.5)))
    if r["snr"] >= 7:
        out.update(M.measure(segs, r["p"], r["t0"], r["dur"]), **M.apertures(segs, r["p"], r["t0"], r["dur"]))
    return clean(out)


if __name__ == "__main__":
    targets, cache, out, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    d = pd.read_pickle(targets).sample(n, random_state=6)
    jobs = [(r.tic, list(r.sec), r.rad, r.mass, r.tmag, cache, 1000 + i) for i, r in enumerate(d.itertuples())]
    with ProcessPoolExecutor(6) as ex:
        o = list(ex.map(one, jobs))
    with open(out, "w") as f:
        f.writelines(json.dumps(x) + "\n" for x in o)
