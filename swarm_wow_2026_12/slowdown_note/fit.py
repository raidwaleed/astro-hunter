"""Measure the period change of the 244 s pulse of Gaia DR4 4223502720986764672.

Usage: python fit.py points_2018_2025.csv [points_2025_2026.csv]
Needs numpy and pandas. Times are mid-exposure, barycentric, MJD (TDB).
Each data source and band gets its own mean level. The 3.73 h orbit is three harmonics per band.
"""
import sys
import numpy as np, pandas as pd

P_ORB = 0.15559795347      # days
F0 = 353.7829912           # cycles per day, starting point
T0 = 59585.0
DAY = 86400.0

d = pd.concat([pd.read_csv(f) for f in sys.argv[1:]], ignore_index=True)
for c in ("burst", "blurred"):                       # leave out the burst night and blurred images
    if c in d:
        d = d[d[c].fillna(0) == 0]
d = d.reset_index(drop=True)
x, y, e = d.mjd_tdb_bary.values - T0, d.mag.values, d.magerr.values
span = np.ptp(x)

cols = [((d.source == s) & (d.band == b)).values.astype(float) for s in d.source.unique() for b in "gri"]
cols = [c for c in cols if c.any()]
for b in "gri":
    m = (d.band == b).values.astype(float)
    for h in (1, 2, 3):
        cols += [m * np.cos(2*np.pi*h*x/P_ORB), m * np.sin(2*np.pi*h*x/P_ORB)]
base = np.array(cols)

def pulse(f, fd):
    p, o = 2*np.pi*(f*x + 0.5*fd*x*x), 2*np.pi*x/P_ORB
    return np.array([g(a) for a in (p, p - o, p + o, 2*p) for g in (np.cos, np.sin)])

def chi2(f, fd, s):
    q, _ = np.linalg.qr((np.vstack([base, pulse(f, fd)]) / s).T)
    r = y/s - q @ (q.T @ (y/s))
    return r @ r, r

def search(s, f, fd, wf, wd, nf, nd):
    best = (np.inf, f, fd)
    for a in f + np.linspace(-wf, wf, nf)/span:
        for b in fd + np.linspace(-wd, wd, nd)/span**2:
            c = chi2(a, b, s)[0]
            if c < best[0]:
                best = (c, a, b)
    return best

s = np.hypot(e, 0.17)
c, f, fd = search(s, F0, 0.0, 2.0, 12.0, 41, 61)
for _ in range(4):                                   # estimate the extra scatter, then refine
    r = chi2(f, fd, s)[1]
    s = np.hypot(e, np.sqrt(max(np.mean((r*s)**2 - e**2), 1e-6)))
c, f, fd = search(s, f, fd, 0.12, 0.6, 25, 41)
c, f, fd = search(s, f, fd, 0.012, 0.04, 13, 21)
c0 = min(chi2(a, 0.0, s)[0] for a in f + np.linspace(-1.5, 1.5, 601)/span)

print(f"points {len(d)}, {span:.0f} days, extra scatter {np.sqrt(np.median(s**2 - e**2)):.3f} mag")
print(f"period at MJD {T0} (TDB): {DAY/f:.5f} s")
print(f"frequency change: {fd/DAY**2:.3e} Hz/s; period change: {-fd/f**2:.3e} s/s")
print(f"chi-squared: {c:.0f} with the change, {c0:.0f} for the best constant period (improvement {c0 - c:.0f})")
