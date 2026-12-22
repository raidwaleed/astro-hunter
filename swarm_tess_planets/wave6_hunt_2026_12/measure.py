"""Light-curve tests of one signal (all on the binned, detrended sectors)."""
from __future__ import annotations

import numpy as np

import search as S


def phase_d(t, p, t0):
    return (t - t0 + p / 2) % p - p / 2


def wmean(r, w):
    return float((r * w).sum() / w.sum()), float(1 / np.sqrt(w.sum()))


def box(t, r, e, p, t0, dur, phase=0.0):
    """Depth of a box at a phase, against the curve within 3 durations either side."""
    x = np.abs(phase_d(t, p, t0 + phase * p))
    i, o = x < dur / 2, (x > 0.75 * dur) & (x < 3 * dur)
    if i.sum() < 2 or o.sum() < 6:
        return np.nan, np.nan, 0
    a, ea = wmean(r[i], 1 / e[i] ** 2)
    b, eb = wmean(r[o], 1 / e[o] ** 2)
    return b - a, float(np.hypot(ea, eb)), int(i.sum())


def clean_masked(segs, col, p, t0, dur, win=0.9):
    """Detrend with the transits hidden from the trend, so depths are not eaten by it."""
    out = []
    for g in segs:
        if col not in g or not np.isfinite(g[col]).any():
            continue
        t = np.asarray(g["t"], float)
        f = np.asarray(g[col], float).copy()
        ok = np.isfinite(f)
        t, f = t[ok], f[ok]
        if len(t) < 200:
            continue
        inn = np.abs(phase_d(t, p, t0)) < 0.65 * dur + 0.007
        if (~inn).sum() < 100:
            continue
        g2 = f.copy()
        g2[inn] = np.interp(t[inn], t[~inn], S.biweight_trend(t[~inn], f[~inn], min(win, 0.5))) if inn.any() else 0
        c = S.clean_segment({"t": t, "x": g2}, "x", win)
        if c is None:
            continue
        # same trend, real fluxes
        tr = S.biweight_trend(t, g2, win)
        pos = np.searchsorted(t, c[0])
        out.append((g["sector"], c[0], f[pos] / tr[pos] - 1, c[2]))
    return out


def sample_step(t):
    """Days covered by one sample: 30 min in sectors 1-26, the 10-minute bin afterwards."""
    return max(S_BIN, float(np.median(np.diff(t))))


def measure(segs, p, t0, dur, col="det"):
    c = clean_masked(segs, col, p, t0, dur)
    if not c:
        return {}
    t, r, e = (np.concatenate([x[k] for x in c]) for k in (1, 2, 3))
    step = np.concatenate([np.full(len(x[1]), sample_step(x[1])) for x in c])
    d, ed, n = box(t, r, e, p, t0, dur)
    out = dict(depth_ppm=d * 1e6, npts=n)
    ph = np.arange(0.0, 1.0, max(0.01, 0.5 * dur / p))
    ph = ph[(ph * p > 1.5 * dur) & ((1 - ph) * p > 1.5 * dur)]
    null = np.array([box(t, r, e, p, t0, dur, x)[:2] for x in ph]) if len(ph) else np.empty((0, 2))
    null = null[np.isfinite(null).all(1)] if len(null) else null
    sc = max(1.0, 1.4826 * np.median(np.abs(null[:, 0])) / np.median(null[:, 1])) if len(null) > 8 else 1.5
    ed *= sc
    out.update(err_ppm=ed * 1e6, red=sc, snr_red=d / ed)
    if len(null) > 8:
        k = int(np.argmax(null[:, 0] / null[:, 1]))
        out.update(sec_ppm=null[k, 0] * 1e6, sec_sig=null[k, 0] / null[k, 1] / sc, sec_phase=float(ph[k]))
        out["n_deeper"] = int((null[:, 0] > 0.6 * d).sum())
        # equally strong brightenings mean the curve is variable, not transited
        out["bright_sig"] = float((-null[:, 0] / null[:, 1]).max() / sc)
    h = box(t, r, e, p, t0, dur, 0.5)
    out.update(half_ppm=h[0] * 1e6, half_sig=h[0] / h[1] / sc if h[1] and np.isfinite(h[1]) else np.nan)
    a, b = box(t, r, e, 2 * p, t0, dur), box(t, r, e, 2 * p, t0 + p, dur)
    out.update(odd_ppm=a[0] * 1e6, even_ppm=b[0] * 1e6, oe_sig=abs(a[0] - b[0]) / np.hypot(a[1], b[1]) / sc)
    sec = []
    for s, tt, rr, ee in c:
        q = box(tt, rr, ee, p, t0, dur)
        if np.isfinite(q[0]):
            sec.append((s, round(q[0] * 1e6), round(q[1] * sc * 1e6)))
    out["sectors"] = sec
    if sec:
        x = np.array(sec, float)
        out["chi2_sec"] = float((((x[:, 1] - d * 1e6) / x[:, 2]) ** 2).sum() / max(1, len(x) - 1))
        out["max_share"] = float(np.max((x[:, 1] / x[:, 2]) * np.abs(x[:, 1] / x[:, 2])) / np.sum((x[:, 1] / x[:, 2]) ** 2))
    # single transits: how many carry the signal, and does one carry it all
    cyc = np.round((t - t0) / p).astype(int)
    it = np.abs(phase_d(t, p, t0)) < dur / 2
    sg = []
    for k in np.unique(cyc[it]):
        m = it & (cyc == k)
        if step[m].sum() >= 0.5 * dur:
            v, ev = wmean(r[m], 1 / e[m] ** 2)
            sg.append((-v / ev, -v))
    sg = np.array(sg)
    out["ntr"] = len(sg)
    if len(sg) > 1:
        g = sg[:, 0]
        out["top_tr_share"] = float(np.max(g) ** 2 / np.sum(g[g > 0] ** 2)) if (g > 0).any() else 1.0
        out["frac_pos"] = float((g > 0).mean())
        out["depth_med_ppm"] = float(np.median(sg[:, 1]) * 1e6)
    # box vs V: depth of the middle third against the outer thirds
    x = np.abs(phase_d(t, p, t0))
    m1, m2 = x < dur / 6, (x > dur / 6) & (x < dur / 2)
    if m1.sum() > 1 and m2.sum() > 1:
        out["shape"] = wmean(r[m1], 1 / e[m1] ** 2)[0] / wmean(r[m2], 1 / e[m2] ** 2)[0]
    return out


S_BIN = 10.0 / 1440.0


def apertures(segs, p, t0, dur):
    """Depth in the small, standard and large QLP apertures."""
    out = {}
    for col in ("sml", "det", "lag", "sys"):
        c = clean_masked(segs, col, p, t0, dur)
        if c:
            t, r, e = (np.concatenate([x[k] for x in c]) for k in (1, 2, 3))
            d, ed, _ = box(t, r, e, p, t0, dur)
            out[f"ap_{col}"], out[f"ap_{col}_err"] = d * 1e6, ed * 1e6
    return out
