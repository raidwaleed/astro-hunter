"""Transit-masked detrending of a light curve, shared by the hunters and testable offline.

The trend of a light curve has to be estimated without the transit, so the in-transit points
are masked, the gap is bridged, and a Savitzky-Golay filter runs over the bridged series.
How the gap is bridged decides how well a single transit's depth is measured.

Until 2026-12-13 the bridge was ``np.interp`` over the masked points: a straight line between
the *two single samples* next to the mask.  Each of those carries the full photometric noise,
and about 70% of the filter's weight at mid-transit sits on that line, so every transit depth
got a random error of roughly 0.5x the per-point scatter: 770 ppm for a star with 1,500 ppm
scatter at 2-minute cadence, against a white-noise limit of 170 ppm for a 2.8-hour transit.
Averaged over many transits the depth was unbiased, but per-transit and per-sector depths,
and every test built on them (odd/even, sector-to-sector depth ratio, the two-sector
confirmation), were far noisier than the data.

``bridge_masked`` fits a local quadratic to the unmasked points around each masked run
instead.  Measured 2026-12-13:

* 800 injected 1,750 ppm transits in 1,500 ppm noise plus stellar variability: recovered
  depth 1,775 +- 9 ppm, scatter 261 ppm per transit, against 768 ppm before (the bridge adds
  25 +- 9 ppm to every depth, with or without a transit);
* 14 confirmed planets on K and M dwarfs (2-minute data): the chi-square per degree of
  freedom of the per-transit depths drops from a median of 8.2 to 2.3, and falls for 13 of
  the 14.

Pure numpy/scipy.
"""

from __future__ import annotations

import numpy as np
from scipy.signal import savgol_filter

MIN_SIDE_POINTS = 5        # unmasked points needed on a side of the run to use that side
QUADRATIC_SIDE_POINTS = 10  # ... on both sides, for a quadratic instead of a line
CLIP_SIGMA = 4.0           # one pass of outlier rejection (flares) before the final fit


def bridge_masked(t: np.ndarray, f: np.ndarray, in_mask: np.ndarray, half_window_d: float) -> np.ndarray:
    """``f`` with every masked run replaced by a smooth estimate of the flux without the transit.

    For each run of consecutive masked points, a polynomial is fitted to the unmasked points
    within ``half_window_d`` days of the run's centre: a quadratic when both sides hold at
    least ``QUADRATIC_SIDE_POINTS`` points, a line when both hold ``MIN_SIDE_POINTS``.  When
    only one side has data (a transit at the edge of an orbit or next to a gap) the run takes
    the median of that side's nearest points: a level, never an extrapolated slope.  With too
    few points on either side it falls back to plain linear interpolation.
    """
    t = np.asarray(t, dtype=float)
    out = np.array(f, dtype=float, copy=True)
    in_mask = np.asarray(in_mask, dtype=bool)
    idx = np.flatnonzero(in_mask)
    if not len(idx) or in_mask.all():
        return out
    unmasked = ~in_mask
    # A new run starts where the masked indices are not consecutive or time jumps.
    breaks = np.flatnonzero((np.diff(idx) > 1) | (np.diff(t[idx]) > 0.5 * half_window_d)) + 1
    for run in np.split(idx, breaks):
        t_first, t_last = t[run[0]], t[run[-1]]
        tc = 0.5 * (t_first + t_last)
        near = unmasked & (np.abs(t - tc) <= half_window_d + 0.5 * (t_last - t_first))
        left, right = near & (t < t_first), near & (t > t_last)
        n_left, n_right = int(left.sum()), int(right.sum())
        if n_left >= MIN_SIDE_POINTS and n_right >= MIN_SIDE_POINTS:
            x, y = t[near] - tc, out[near]
            deg = 2 if min(n_left, n_right) >= QUADRATIC_SIDE_POINTS else 1
            coef = np.polyfit(x, y, deg)
            resid = y - np.polyval(coef, x)
            scatter = 1.4826 * np.median(np.abs(resid - np.median(resid)))
            if scatter > 0:
                keep = np.abs(resid) < CLIP_SIGMA * scatter
                if keep.sum() >= deg + 3 and not keep.all():
                    coef = np.polyfit(x[keep], y[keep], deg)
            out[run] = np.polyval(coef, t[run] - tc)
        elif max(n_left, n_right) >= MIN_SIDE_POINTS:
            side = left if n_left >= n_right else right
            nearest = np.argsort(np.abs(t[side] - tc))[:30]
            out[run] = np.median(out[side][nearest])
        else:
            out[run] = np.interp(t[run], t[unmasked], np.asarray(f, dtype=float)[unmasked])
    return out


def transit_mask(t: np.ndarray, period_d: float, t0: float, dur_d: float) -> np.ndarray:
    """Points within 0.75 durations of a mid-transit (at least 0.04 d either side)."""
    phase = ((np.asarray(t, dtype=float) - t0 + 0.5 * period_d) % period_d) - 0.5 * period_d
    return np.abs(phase) <= max(0.75 * dur_d, 0.04)


def detrend_transit_masked(t, f, period_d, t0, dur_d, pts_per_day=720.0):
    """``f`` divided by its median and by a smooth trend that ignores the transits.

    The trend is a second-order Savitzky-Golay filter, 4 durations wide (between 0.5 and 1.5
    days), over the series with the transits bridged by ``bridge_masked``.  A light curve too
    short for the filter is only normalised.
    """
    t = np.asarray(t, dtype=float)
    f_norm = np.asarray(f, dtype=float) / np.median(f)
    in_mask = transit_mask(t, period_d, t0, dur_d)
    win_d = min(1.5, max(0.5, 4.0 * dur_d))
    win_cad = int(round(win_d * pts_per_day)) | 1
    win = min(win_cad, (len(f_norm) // 3) | 1)
    if win >= 7 and np.sum(~in_mask) > win:
        bridged = bridge_masked(t, f_norm, in_mask, 0.5 * win_d)
        trend = savgol_filter(bridged, window_length=win, polyorder=2)
        return f_norm / trend
    return f_norm
