#!/usr/bin/env python3
"""Rebuild the lost Wave 6 star table and draw the 15,000 stars of diagnostic D1.  No light curve is read here.

    python vetting_holdout/build_wave6_table.py GAIA_GLOB QLP_LIST_DIR CATALOG_DIR

The recipe is select_targets.py's own (inputs in GATES.md): Gaia DR3 rows with parallax > 2.5 mas at > 15 sigma,
G < 15.4, BP-RP 1.25-4.2 and M_G > 6.5; every list of archive.stsci.edu/hlsps/qlp/target_lists/ to s0105; ExoFOP's
toi.csv and ctoi.csv.  A star the archive lists under two TIC numbers can come out under the other one, so stars that
were searched but not selected are matched to their Gaia row again.
"""
from __future__ import annotations

import glob
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
WAVE6 = HERE.parent / "swarm_tess_planets/wave6_hunt_2026_12"
sys.path.insert(0, str(WAVE6))
import select_targets as S  # noqa: E402

SEED, SAMPLE = 20261225, 15_000


class BoundedTree:
    """select_targets keeps matches within 1.5 arcsec, so a search bounded at 3 changes nothing but the run time."""

    def __init__(self, x):
        self.tree = cKDTree(x, balanced_tree=False, compact_nodes=False)

    def query(self, x):
        return self.tree.query(x, distance_upper_bound=np.radians(3 / 3600), workers=-1)


def main(gaia_glob: str, lists: str, cats: str) -> None:
    S.cKDTree = BoundedTree
    with tempfile.TemporaryDirectory() as tmp:
        S.main(gaia_glob, lists, cats, f"{tmp}/t.pkl")
        t = pd.read_pickle(f"{tmp}/t.pkl")
    searched = pd.read_csv(WAVE6 / "searched_stars.csv.gz")
    lost = searched.loc[~searched.tic.isin(t.tic), "tic"].to_numpy(np.int64)
    q = pd.concat([pd.read_csv(f"{lists}/s{s:04d}.csv", names=["tic", "ra", "dec"], skiprows=1) for s in S.NEW_SECTORS])
    q = q[q.tic.isin(lost)].drop_duplicates("tic")
    dist, i = np.full(len(q), 9.0), np.zeros(len(q), int)
    for ep in (2000.0, 2015.5):                          # the same rule, and the same two epochs, as select_targets
        dt = (ep - 2016.0) / 3.6e6
        moved = S.xyz(t.ra + t.pmra.fillna(0) * dt / np.cos(np.radians(t.dec)), t.dec + t.pmdec.fillna(0) * dt)
        d, k = cKDTree(moved).query(S.xyz(q.ra, q.dec))
        i[d < dist], dist[d < dist] = k[d < dist], d[d < dist]
    q, i = q[dist < np.radians(1.5 / 3600)], i[dist < np.radians(1.5 / 3600)]
    twin = t.iloc[i].assign(tic=q.tic.to_numpy())
    on = np.array([S._sector((lists, s, twin.tic.to_numpy(np.int64))) for s in range(1, S.LAST + 1)])
    twin["sec"] = [list(np.where(on[:, k])[0] + 1) for k in range(len(twin))]
    pool = pd.concat([t[t.tic.isin(searched.tic)], twin])[["tic", "sec", "rad", "mass"]].sort_values("tic")
    print(f"searched {len(searched)}, rebuilt {len(pool)} ({len(twin)} under their second TIC number)")
    c = searched.merge(pool, on="tic")
    c = c[c.rp > 1.5]
    ratio = c.rp / np.sqrt(c.depth_ppm * 1e-6) / c.rad
    print(f"published against rebuilt radius, {len(c)} stars: largest departure {abs(ratio / ratio.median() - 1).max():.2%}")
    d1 = pool.sample(SAMPLE, random_state=SEED)
    d1["sec"] = d1.sec.map(lambda v: " ".join(map(str, v)))
    d1.round({"rad": 5, "mass": 5}).to_csv(HERE / "d1_stars.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    pool.to_pickle(f"{cats}/wave6_table.pkl")            # the whole table, not kept in the repository


if __name__ == "__main__":
    main(*sys.argv[1:4])
