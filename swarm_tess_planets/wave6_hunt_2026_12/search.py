"""Two-stage box search tuned to K and M dwarfs seen in a few sectors spread over eight years.

A coherent search over an 8-year baseline needs some 1e6 trial periods per star.  Instead each
group of adjacent sectors is searched on its own on a grid fine enough for that group, the
chi-square gains of the groups are added at equal period (each group free to pick its phase),
and only the best periods are then refined coherently over the full baseline.
"""
from __future__ import annotations

import numpy as np
from numba import njit

PMIN, PMAX = 0.5, 14.0


def biweight_trend(t, f, win):
    """Running biweight (centre of each window), broken at gaps over 0.5 d; written for binned data."""
    return _bw(t, f, win)


@njit(cache=True)
def _bw(t, f, win):
    n = len(t)
    out = np.empty(n)
    a = b = 0
    h = win / 2
    for i in range(n):
        while t[a] < t[i] - h:
            a += 1
        while b < n and t[b] <= t[i] + h:
            b += 1
        lo, hi = a, b
        for j in range(i, a, -1):
            if t[j] - t[j - 1] > 0.5:
                lo = j
                break
        for j in range(i, b - 1):
            if t[j + 1] - t[j] > 0.5:
                hi = j + 1
                break
        w = f[lo:hi]
        m = np.median(w)
        mad = np.median(np.abs(w - m))
        if mad <= 0:
            out[i] = m
            continue
        for _ in range(3):
            c = 5.0 * mad
            s = sw = 0.0
            for x in w:
                u = (x - m) / c
                if u * u < 1:
                    k = (1 - u * u) ** 2
                    s += k * x
                    sw += k
            m = s / sw
        out[i] = m
    return out


def rho_star(rad, mass):
    return mass / rad ** 3


def central_duration_d(p, rad, mass, k=0.04):
    """Duration (d) of a central transit on a circular orbit."""
    a_rs = 4.2083 * p ** (2 / 3) * rho_star(rad, mass) ** (1 / 3)
    return p / np.pi * np.arcsin(np.minimum(1, (1 + k) / a_rs))


def clean_segment(g, col="sys", win=0.9, edge_d=0.25):
    """Detrend one sector; returns t, f-1, and the per-point error (robust)."""
    t = np.asarray(g["t"], float)
    if col == "sys" and ("sys" not in g or not np.isfinite(g["sys"]).any()):
        col = "sap"
    f = np.asarray(g[col], float)
    ok = np.isfinite(f)
    t, f = t[ok], f[ok]
    if len(t) < 200:
        return None
    tr = biweight_trend(t, f, win)
    with np.errstate(all="ignore"):
        r = f / tr - 1
    r[~np.isfinite(r)] = 0.0
    # orbit starts, ends and the points round gaps carry scattered light and thermal ramps
    d = np.diff(t)
    brk = np.where(d > 0.5)[0]
    starts = np.r_[t[0], t[brk + 1]]
    ends = np.r_[t[brk], t[-1]]
    keep = np.zeros(len(t), bool)
    for a, b in zip(starts, ends):
        if b - a > 1.5:
            keep |= (t >= a + edge_d) & (t <= b - edge_d)
    t, r = t[keep], r[keep]
    if len(t) < 200:
        return None
    s = 1.4826 * np.median(np.abs(r - np.median(r)))
    up = r < 3.5 * s
    t, r = t[up], r[up]
    # local noise: bad stretches (scattered light) are down-weighted, not trusted
    day = np.floor((t - t[0]) / 1.0).astype(int)
    e = np.full(len(t), s)
    dd = np.abs(np.diff(r, prepend=r[0]))
    for k in np.unique(day):
        m = day == k
        if m.sum() > 20:
            e[m] = max(s, 1.4826 * np.median(dd[m]) / np.sqrt(2) * 1.05, 1.4826 * np.median(np.abs(r[m] - np.median(r[m]))))
    return t, r, e


@njit(cache=True, fastmath=True)
def _fold_best(t, wr, w, W, p, dmin, dmax):
    """Best box at one period: (chi2 gain, phase of centre in d, width in d, depth)."""
    bw = dmin / 3.0
    nb = int(p / bw) + 1
    bw = p / nb
    a = np.zeros(nb)
    b = np.zeros(nb)
    ip = 1.0 / p
    for i in range(len(t)):
        x = t[i] * ip
        k = int((x - np.floor(x)) * nb)
        if k >= nb:
            k = nb - 1
        a[k] += wr[i]
        b[k] += w[i]
    best = (0.0, 0.0, 0.0, 0.0)
    q = max(2, int(round(dmin / bw)))
    qmax = max(q, int(np.ceil(dmax / bw)))
    while q <= qmax and q < nb // 2 + 1:
        s = u = 0.0
        for k in range(q):
            s += a[k]
            u += b[k]
        for k in range(nb):
            if s < 0 and u > 0:
                # box against the rest of the curve (weighted mean of r is ~0)
                g = s * s / u / (1 - u / W) if u < 0.6 * W else 0.0
                if g > best[0]:
                    best = (g, (k + q / 2.0) * bw % p, q * bw, -s / u)
            s += a[(k + q) % nb] - a[k]
            u += b[(k + q) % nb] - b[k]
        q = max(q + 1, int(q * 1.35))
    return best


@njit(cache=True, fastmath=True)
def _scan(t, wr, w, freqs, dlo, dhi):
    out = np.zeros(len(freqs))
    W = w.sum()
    for i in range(len(freqs)):
        out[i] = _fold_best(t, wr, w, W, 1.0 / freqs[i], dlo[i], dhi[i])[0]
    return out


def groups(segs):
    """Runs of sectors observed back to back (gap under 20 d)."""
    out = [[segs[0]]]
    for g in segs[1:]:
        (out[-1].append(g) if g[0][0] - out[-1][-1][0][-1] < 20 else out.append([g]))
    return out


def grid(span, rad, mass, os=2.2, pmin=PMIN, pmax=PMAX):
    """Trial frequencies: the step keeps the drift over ``span`` under a duration / os."""
    f = [1 / pmax]
    while f[-1] < 1 / pmin:
        p = 1 / f[-1]
        f.append(f[-1] + 0.8 * central_duration_d(p, rad, mass) / p / span / os)
    return np.array(f)


def rebin(t, r, w, m):
    """Weighted means of m-times longer bins."""
    k = np.floor((t - t[0]) / (m * 10.0 / 1440.0)).astype(np.int64)
    _, inv = np.unique(k, return_inverse=True)
    sw = np.bincount(inv, w)
    return np.bincount(inv, t * w) / sw, np.bincount(inv, r * w) / sw, sw


def coarse(segs, rad, mass, pmax=PMAX):
    gs = groups(segs)
    span = max(g[-1][0][-1] - g[0][0][0] for g in gs)
    fr = grid(span, rad, mass, pmax=pmax)
    d = central_duration_d(1 / fr, rad, mass)
    tot = np.zeros(len(fr))
    for g in gs:
        t, r, e = (np.concatenate([x[k] for x in g]) for k in range(3))
        w = 1 / e ** 2
        # long periods have long transits: longer bins lose nothing there
        lo, hi = np.maximum(0.4 * d, 0.02), 1.25 * d
        for m, sel in ((1, d < 0.055), (2, (d >= 0.055) & (d < 0.085)), (3, d >= 0.085)):
            if sel.any():
                tt, rr, ww = rebin(t - t[0], r, w, m)
                tot[sel] += _scan(tt, rr * ww, ww, fr[sel], np.maximum(lo[sel], m * 0.008), hi[sel])
    return fr, tot, len(gs)


def refine(segs, p0, dp, rad, mass, os=3.0):
    """Coherent search of all sectors within p0 +- dp."""
    t, r, e = (np.concatenate([x[k] for x in segs]) for k in range(3))
    w = 1 / e ** 2
    d = float(central_duration_d(p0, rad, mass))
    df = 0.8 * d / p0 / (t[-1] - t[0]) / os
    f0, f1 = 1 / (p0 + dp), 1 / (p0 - dp)
    fr = np.linspace(f0, f1, max(3, int((f1 - f0) / df) + 1))
    lo, hi = max(0.4 * d, 0.02), 1.25 * d
    n = len(fr)
    m = 1 if d < 0.055 else 2 if d < 0.085 else 3
    tt, rr, ww = rebin(t, r, w, m) if m > 1 else (t, r, w)
    s = _scan(tt, rr * ww, ww, fr, np.full(n, max(lo, m * 0.008)), np.full(n, hi))
    p = 1 / fr[int(np.argmax(s))]
    g, ph, du, de = _fold_best(t, r * w, w, w.sum(), p, lo, hi)
    return dict(p=p, t0=ph, dur=du, depth=de, snr=float(np.sqrt(g)))


def search(segs, rad, mass, npeaks=20, pmax=PMAX):
    """Best coherent signal of a cleaned star (list of (t, r, e) per sector)."""
    fr, tot, ng = coarse(segs, rad, mass, pmax=pmax)
    # expected noise power varies smoothly with period: compare with the local median
    n = len(fr)
    k = max(51, n // 40)
    cut = np.linspace(0, n, max(3, n // k) + 1).astype(int)
    mid = 0.5 * (cut[1:] + cut[:-1])
    med = np.interp(np.arange(n), mid, [np.median(tot[a:b]) for a, b in zip(cut, cut[1:])])
    res = tot - med
    mad = 1.4826 * np.median(np.abs(res))
    z = res / mad
    order = np.argsort(z)[::-1]
    taken, peaks = np.zeros(n, bool), []
    for i in order:
        if taken[i]:
            continue
        peaks.append(i)
        taken[max(0, i - 4):i + 5] = True
        if len(peaks) >= npeaks:
            break
    best = []
    for i in peaks:
        p = 1 / fr[i]
        dp = 1.6 * abs(1 / fr[min(i + 1, n - 1)] - 1 / fr[max(i - 1, 0)]) / 2
        r = refine(segs, p, dp, rad, mass)
        r["z"] = float(z[i])
        best.append(r)
    best.sort(key=lambda r: -r["snr"])
    top = best[0]
    # best peak that is not the same signal or a simple multiple of it
    other = [b["snr"] for b in best[1:] if not any(abs(b["p"] / top["p"] / m - 1) < 0.004 for m in (1, 2, 3, .5, 1 / 3, 1.5, 2 / 3, .25, 4))]
    top["snr2"] = max(other) if other else 0.0
    top["ngroups"] = ng
    return top
