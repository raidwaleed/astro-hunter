"""K and M dwarfs within 400 pc that QLP extracted in sectors 100-105: Gaia DR3 x QLP target lists.

usage: select_targets.py GAIA_GLOB QLP_LIST_DIR CATALOG_DIR OUT.pkl
"""
from __future__ import annotations

import glob
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

NEW_SECTORS = range(100, 106)
LAST = 105
# absolute G -> radius, mass (main sequence of Pecaut & Mamajek 2013, on-line table; rounded)
MG = [6.3, 6.8, 7.3, 7.8, 8.16, 8.8, 9.4, 10.4, 11.5, 12.2, 13.3]
RS = [0.78, 0.73, 0.68, 0.63, 0.588, 0.50, 0.446, 0.361, 0.274, 0.217, 0.196]
MS = [0.80, 0.74, 0.69, 0.63, 0.57, 0.50, 0.44, 0.37, 0.23, 0.18, 0.16]


def tess_mag(g, x):
    return g - 0.00522555 * x ** 3 + 0.0891337 * x ** 2 - 0.633923 * x + 0.0324473


def xyz(ra, dec):
    r, d = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]


def _sector(a):
    d, s, ids = a
    x = np.sort(pd.read_csv(f"{d}/s{s:04d}.csv", usecols=[0], names=["t"], skiprows=1).t.to_numpy())
    i = np.searchsorted(x, ids)
    i[i == len(x)] = 0
    return x[i] == ids


def main(gaia_glob, lists, cats, out):
    g = pd.concat([pd.read_csv(f) for f in glob.glob(gaia_glob)], ignore_index=True).drop_duplicates("source_id")
    n = [("Gaia rows (parallax > 2.5 mas, G < 15.4, dwarf cut)", len(g))]
    q = pd.concat([pd.read_csv(f"{lists}/s{s:04d}.csv", names=["tic", "ra", "dec"], skiprows=1) for s in NEW_SECTORS])
    q = q.drop_duplicates("tic").reset_index(drop=True)
    n.append(("QLP stars in S100-S105", len(q)))
    # QLP positions are TIC positions; the epoch differs between entries, so both are tried
    tree = cKDTree(xyz(q.ra, q.dec))
    cosd = np.cos(np.radians(g.dec))
    dist, idx = np.full(len(g), 9.0), np.zeros(len(g), int)
    for ep in (2000.0, 2015.5):
        dt = (ep - 2016.0) / 3.6e6
        a, b = tree.query(xyz(g.ra + g.pmra.fillna(0) * dt / cosd, g.dec + g.pmdec.fillna(0) * dt))
        m = a < dist
        dist[m], idx[m] = a[m], b[m]
    g["sep"], g["tic"] = np.degrees(dist) * 3600, q.tic.to_numpy()[idx]
    g = g[g.sep < 1.5].sort_values("sep").drop_duplicates("tic")
    n.append(("matched within 1.5 arcsec", len(g)))
    x = g.phot_bp_mean_mag - g.phot_rp_mean_mag
    g["bp_rp"], g["tmag"] = x, tess_mag(g.phot_g_mean_mag, x)
    g["MG"] = g.phot_g_mean_mag + 5 * np.log10(g.parallax) - 10
    g["rad"], g["mass"] = np.interp(g.MG, MG, RS), np.interp(g.MG, MG, MS)
    g = g[(g.tmag > 9) & (g.tmag < 14.0)]
    n.append(("9 < T < 14", len(g)))
    rvbin = (g.rv_nb_transits >= 5) & (g.rv_chisq_pvalue < 0.01) & (g.rv_renormalised_gof > 4) & (g.rv_amplitude_robust > 20)
    g = g[(g.ruwe < 2.5) & (g.non_single_star == 0) & ~rvbin]
    n.append(("Gaia single star (RUWE < 2.5, no NSS, no RV binary)", len(g)))
    known = set()
    for f, need in (("toi.csv", 7000), ("ctoi.csv", 3000)):
        t = pd.read_csv(f"{cats}/{f}", low_memory=False)
        s = set(pd.to_numeric(t[t.columns[0]], errors="coerce").dropna().astype(int))
        if len(s) < need:
            raise SystemExit(f"{f}: only {len(s)} stars; refusing to run without it")
        known |= s
    g = g[~g.tic.isin(known)]
    n.append(("no TOI or CTOI", len(g)))
    ids = g.tic.to_numpy(np.int64)
    with ProcessPoolExecutor(4) as ex:
        m = np.array(list(ex.map(_sector, [(lists, s, ids) for s in range(1, LAST + 1)])))
    g["sec"] = [list(np.where(m[:, k])[0] + 1) for k in range(len(ids))]
    g = g[g.sec.map(len) >= 2]
    n.append(("two or more QLP sectors", len(g)))
    # order of work: signal expected from a 3 Earth-radius planet at 4 d, in units of the noise
    noise = 10 ** (0.4 * 0.62 * (g.tmag - 12.0) * 1.25) * 1100
    g["rank"] = (0.0275 / g.rad) ** 2 * 1e6 / noise * np.sqrt(g.sec.map(len))
    g.sort_values("rank", ascending=False).reset_index(drop=True).to_pickle(out)
    for a, b in n:
        print(f"{b:>9,}  {a}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
