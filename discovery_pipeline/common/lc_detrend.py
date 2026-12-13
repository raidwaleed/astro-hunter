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


def detrend_masked(t, f, in_mask, dur_d, pts_per_day=720.0):
    """``f`` divided by its median and by a smooth trend that ignores the masked points.

    The trend is a second-order Savitzky-Golay filter, 4 durations wide (between 0.5 and 1.5
    days), over the series with the masked runs bridged by ``bridge_masked``.  A light curve
    too short for the filter is only normalised.
    """
    t = np.asarray(t, dtype=float)
    f_norm = np.asarray(f, dtype=float) / np.median(f)
    in_mask = np.asarray(in_mask, dtype=bool)
    win_d = min(1.5, max(0.5, 4.0 * dur_d))
    win_cad = int(round(win_d * pts_per_day)) | 1
    win = min(win_cad, (len(f_norm) // 3) | 1)
    if win >= 7 and np.sum(~in_mask) > win:
        bridged = bridge_masked(t, f_norm, in_mask, 0.5 * win_d)
        trend = savgol_filter(bridged, window_length=win, polyorder=2)
        return f_norm / trend
    return f_norm


def detrend_transit_masked(t, f, period_d, t0, dur_d, pts_per_day=720.0):
    """``detrend_masked`` with the transits of one signal as the mask."""
    t = np.asarray(t, dtype=float)
    return detrend_masked(t, f, transit_mask(t, period_d, t0, dur_d), dur_d, pts_per_day)


# ---------------------------------------------------------------------------------------
# Single-transit depths and their real error
# ---------------------------------------------------------------------------------------
BOX_IN = 0.45        # in transit: within this many durations of the mid-time
BOX_OUT_NEAR = 1.2   # reference points start this many durations away ...
BOX_OUT_FAR = 3.5    # ... and end here (at least 0.5 d away)
BOX_MIN_COVER = 0.6  # share of the expected in-transit points that must be present
BOX_MIN_SIDE = 0.5   # reference points needed close by on each side, per in-transit point


def box_depth(t, f, tc, dur_d, exclude=None):
    """Depth of a box centred on ``tc``: median of the nearby reference points minus the
    in-transit mean.  NaN when the transit is not covered: fewer than ``BOX_MIN_COVER`` of the
    expected in-transit points, fewer than twice as many reference points, or a side without
    reference points close by (``BOX_MIN_SIDE`` per in-transit point within ``BOX_OUT_FAR``
    durations).

    A transit at the start of a data segment has reference points on one side only, and the
    flux often ramps there.  TIC 394278368 (2026-12-13): the first transit of sector 64 began
    one hour into the data and read 4,189 ppm for a 280 ppm signal, 14 sigma from the rest.

    ``exclude`` marks points that must not serve as reference (another signal's transits).
    """
    dt = np.asarray(t, dtype=float) - tc
    x = np.abs(dt)
    intr = x <= BOX_IN * dur_d
    ref = (x > BOX_OUT_NEAR * dur_d) & (x <= max(0.5, BOX_OUT_FAR * dur_d))
    if exclude is not None:
        ref &= ~np.asarray(exclude, dtype=bool)
    n_in = int(intr.sum())
    if n_in < 3 or ref.sum() < 2 * n_in:
        return np.nan
    close = ref & (x <= BOX_OUT_FAR * dur_d)
    if min(int((close & (dt < 0)).sum()), int((close & (dt > 0)).sum())) < BOX_MIN_SIDE * n_in:
        return np.nan
    near = x <= max(0.5, BOX_OUT_FAR * dur_d)
    cadence = np.median(np.diff(np.asarray(t, dtype=float)[near])) if near.sum() > 3 else np.nan
    if not np.isfinite(cadence) or cadence <= 0 or n_in < BOX_MIN_COVER * (2 * BOX_IN * dur_d) / cadence:
        return np.nan
    f = np.asarray(f, dtype=float)
    return float(np.median(f[ref]) - np.mean(f[intr]))


def transit_depths(t, f, period_d, t0, dur_d, pts_per_day=720.0):
    """Box depth of every transit a light curve covers, after transit-masked detrending.

    Returns ``(cycles, mid_times, depths)`` for the transits that are covered.
    """
    t = np.asarray(t, dtype=float)
    flat = detrend_transit_masked(t, f, period_d, t0, dur_d, pts_per_day)
    cycles = np.arange(np.ceil((t.min() - t0) / period_d), np.floor((t.max() - t0) / period_d) + 1).astype(int)
    rows = [(c, t0 + c * period_d, box_depth(t, flat, t0 + c * period_d, dur_d)) for c in cycles]
    rows = [r for r in rows if np.isfinite(r[2])]
    if not rows:
        return np.array([], dtype=int), np.array([]), np.array([])
    c, tc, d = zip(*rows)
    return np.array(c, dtype=int), np.array(tc), np.array(d)


def null_depths(t, f, period_d, t0, dur_d, pts_per_day=720.0, n_phases=60):
    """Box depths at epochs without a transit, processed exactly like the real ones.

    The scatter of this sample is the error of one transit's depth, with red noise and the
    bridge under the mask included.  Measuring fake boxes on an already detrended light curve
    is not the same thing: the filter ran straight through those points and removed part of
    any fluctuation there, whereas a real transit is masked and bridged.  For the 4.9-hour
    transits of TIC 370977908 (2026-12-13) that shortcut gave 40-55 ppm per transit in each
    of five sectors; this function gives 77-137 ppm.

    For each of up to ``n_phases`` phase offsets, the light curve is detrended with the real
    transits and the shifted (fake) ones masked together, and the box is measured at the fake
    epochs; real in-transit points never serve as reference.  Offsets keep the two masks
    apart, so a signal whose transits fill most of its orbit returns an empty array.
    """
    t = np.asarray(t, dtype=float)
    half_mask = max(0.75 * dur_d, 0.04)
    lo = max(2.5 * dur_d, 2.0 * half_mask + 0.02)
    if period_d - 2.0 * lo <= 0 or len(t) < 20:
        return np.array([])
    n = int(min(n_phases, max(1, np.floor((period_d - 2.0 * lo) / (0.5 * dur_d)) + 1)))
    offsets = np.linspace(lo, period_d - lo, n)
    real_mask = transit_mask(t, period_d, t0, dur_d)
    phase = ((t - t0 + 0.5 * period_d) % period_d) - 0.5 * period_d
    real_in = np.abs(phase) <= 0.6 * dur_d
    cycles = np.arange(np.floor((t.min() - t0) / period_d) - 1, np.ceil((t.max() - t0) / period_d) + 1)
    out = []
    for off in offsets:
        flat = detrend_masked(t, f, real_mask | transit_mask(t, period_d, t0 + off, dur_d), dur_d, pts_per_day)
        for c in cycles:
            d = box_depth(t, flat, t0 + off + c * period_d, dur_d, exclude=real_in)
            if np.isfinite(d):
                out.append(d)
    return np.array(out)


def robust_sigma(x) -> float:
    """1.4826 x the median absolute deviation; NaN for fewer than 8 values."""
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 8:
        return float("nan")
    return float(1.4826 * np.median(np.abs(x - np.median(x))))
