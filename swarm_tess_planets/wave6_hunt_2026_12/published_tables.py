"""Match survivors to the large published signal tables that carry no planet claim.

usage: published_tables.py survivors.pkl raven/nsfp09_table.csv raven/vet_table.csv exominer_2min.csv exominer_ffi.csv kostov_all_tables.tsv

RAVEN    Zenodo 19661443   14,815 signals, 2,170 of them vetted (by position, 90")
ExoMiner Zenodo 17707413   TCEs of 2-minute and full-frame TESS-SPOC data (by TIC)
Kostov   J/ApJS/279/50     table 2 has no periods, so a match in period alone misses it (by TIC)
"""
import sys

import numpy as np
import pandas as pd

HARM = (.25, 1 / 3, .5, 1, 2, 3, 4)


def harmonic(a, b):
    return next((round(k, 3) for k in HARM if abs(a / b / k - 1) < .004), None)


def main(surv, raven, raven_vet, em2, emf, kostov):
    v = pd.read_pickle(surv).set_index("tic")
    r, w = pd.read_csv(raven, low_memory=False), set(pd.read_csv(raven_vet, low_memory=False).ticid)
    for t, d in v.iterrows():
        s = 3600 * np.hypot((r.ra - d.ra) * np.cos(np.radians(d.dec)), r.dec - d.dec)
        for i, e in r[s < 90].iterrows():
            print(t, round(d.p, 4), "RAVEN", int(e.ticid), f'{s[i]:.1f}"', round(e.bls_per, 4), harmonic(e.bls_per, d.p),
                  "vetted" if e.ticid in w else "signal list only")
    for n, f in (("2min", em2), ("FFI", emf)):
        x = pd.read_csv(f, comment="#", low_memory=False)
        for t, g in x[x.target_id.isin(v.index)].groupby("target_id"):
            b = g.loc[g.mean_score.idxmax()]
            print(t, round(v.p[t], 4), "ExoMiner", n, round(b.tce_period, 4), harmonic(b.tce_period, v.p[t]), "score", round(b.mean_score, 2))
    table = None
    for ln in open(kostov):
        if ln.startswith("#Name:"):
            table = ln.split("/")[-1].strip()
        elif not ln.startswith("#"):
            a = ln.split("\t")[0].strip()
            if a.isdigit() and int(a) in v.index:
                print(a, round(v.p[int(a)], 4), "Kostov", table)


if __name__ == "__main__":
    main(*sys.argv[1:7])
