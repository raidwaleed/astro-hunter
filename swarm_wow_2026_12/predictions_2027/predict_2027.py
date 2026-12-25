"""Pulse arrival predictions for Gaia DR4 4223502720986764672: slowing clock against constant clock.

Usage: python predict_2027.py points_2018_2025.csv points_2025_2026.csv [resamples]
Phase 0 is defined by the ephemerides printed here. Errors: observing nights resampled with replacement.
Times are barycentric MJD (TDB), mid-exposure. Needs numpy, pandas, scipy.
"""
import sys
import numpy as np, pandas as pd
from scipy.optimize import minimize

P_ORB, T0, DAY = 0.15559795347, 59585.0, 86400.0
F_START, FD_START = 353.78299193, -3.672e-7            # cycles/day, cycles/day^2
DATES = [("2027-05-01", 61526), ("2027-06-15", 61571), ("2027-08-01", 61618), ("2027-09-15", 61663), ("2027-10-15", 61693), ("2028-07-01", 61953)]
NB = int(sys.argv[3]) if len(sys.argv) > 3 else 100

def load(files):
    d = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    for c in ("burst", "blurred"):
        if c in d: d = d[d[c].fillna(0) == 0]
    return d.reset_index(drop=True)

class Fit:
    def __init__(self, d, tone):
        self.tone = tone                               # 1: 244 s, 2: 122 s, 0: both (full pulse shape)
        self.x, self.y = d.mjd_tdb_bary.values - T0, d.mag.values
        c = [((d.source == s) & (d.band == b)).values.astype(float) for s in d.source.unique() for b in "gri"]
        c = [v for v in c if v.any()]
        for b in "gri":
            m = (d.band == b).values.astype(float)
            for h in (1, 2, 3):
                a = 2*np.pi*h*self.x/P_ORB
                c += [m*np.cos(a), m*np.sin(a)]
        self.base, self.s = np.array(c).T, np.hypot(d.magerr.values, 0.167)
        self.span = np.ptp(self.x)
    def design(self, f, fd):
        p, o = 2*np.pi*(f*self.x + .5*fd*self.x**2), 2*np.pi*self.x/P_ORB
        a = {1: [p, p-o, p+o], 2: [2*p], 0: [p, p-o, p+o, 2*p]}[self.tone]
        return np.column_stack([self.base] + [g(v) for v in a for g in (np.cos, np.sin)])
    def chi2(self, f, fd, w):
        A = self.design(f, fd)*(w/self.s)[:, None]; b = self.y*w/self.s
        k = np.linalg.solve(A.T@A + 1e-9*np.eye(A.shape[1]), A.T@b); r = b - A@k
        return r@r, k
    def best(self, slow, w, start):
        u, v = 0.1/self.span, 0.5/self.span**2
        if slow:
            m = minimize(lambda q: self.chi2(start[0]+q[0]*u, start[1]+q[1]*v, w)[0], [0, 0], method="Nelder-Mead",
                         options=dict(xatol=.01, fatol=.02, initial_simplex=[[0, 0], [1, 0], [0, 1]]))
            f, fd = start[0]+m.x[0]*u, start[1]+m.x[1]*v
        else:
            m = minimize(lambda q: self.chi2(start[0]+q[0]*u, 0., w)[0], [0], method="Nelder-Mead", options=dict(xatol=.01, fatol=.02, initial_simplex=[[0], [1]]))
            f, fd = start[0]+m.x[0]*u, 0.
        c, k = self.chi2(f, fd, w); i = self.base.shape[1]
        amp = np.hypot(k[i], k[i+1])
        return f, fd, (np.arctan2(k[i+1], k[i])/2/np.pi + .5) % 1, amp, c      # phase of brightest light, in cycles of this tone

if __name__ == "__main__":
    A, B = load(sys.argv[1:2]), load(sys.argv[1:3])
    rng = np.random.default_rng(20261225)
    for name, d, tone in (("main tone 244 s, 2018-2025", A, 1), ("half-period tone 122 s, 2018-2026", B, 2), ("half-period tone 122 s, 2018-2025", A, 2)):
        F = Fit(d, tone); one = np.ones(len(d)); n = max(tone, 1); P = DAY/F_START/n
        S = F.best(True, one, (F_START, FD_START))
        g = min((F.chi2(F_START + a, 0., one)[0], F_START + a) for a in np.linspace(-1.5, 1.5, 241)/F.span)[1]
        C = F.best(False, one, (g, 0.))
        print(f"\n## {name}: {len(d)} points")
        nights = np.floor(d.mjd_tdb_bary.values).astype(int); un, inv = np.unique(nights, return_inverse=True)
        def when(q, X): return n*(q[0]*X + .5*q[1]*X*X) - q[2]          # cycles of this tone since brightest light
        X = np.array([m - T0 for _, m in DATES]); out = []
        for _ in range(NB):
            w = np.sqrt(np.bincount(rng.integers(0, len(un), len(un)), minlength=len(un))[inv])
            out.append([when(F.best(True, w, S[:2]), X) - when(S, X), when(F.best(False, w, C[:2]), X) - when(C, X)])
        out = (np.array(out) + .5) % 1 - .5
        lo, hi = np.percentile(out, [16, 84], axis=0); e = (hi - lo)/2
        for lab, q in (("slowing", S), ("constant", C)):
            print(f"{lab:9s} f={q[0]:.9f} c/d  fdot={q[1]:.4e} c/d^2 ({q[1]/DAY**2:.2e} Hz/s)  brightest-light phase {q[2]:.4f} of the tone  half-range {q[3]:.3f} mag  chi2 {q[4]:.0f}")
        for j, (lab, m) in enumerate(DATES):
            gap = (when(C, X)[j] - when(S, X)[j] + .5) % 1 - .5
            tt = []
            for q in (S, C):                                             # first brightest light after 0h TDB on that date
                r = when(q, X)[j]; f = n*(q[0] + q[1]*X[j]); tt.append(m + (np.ceil(r) - r)/f)
            print(f"{lab} MJD {m}: slowing {tt[0]:.6f} +- {e[0][j]*P:.0f} s | constant {tt[1]:.6f} +- {e[1][j]*P:.0f} s | gap {gap:+.3f} cycle = {abs(gap)*P:.0f} s | errors {e[0][j]:.3f} {e[1][j]:.3f} cycle")
