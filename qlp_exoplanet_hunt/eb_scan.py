"""Whole-orbit secondary-eclipse search for the standalone QLP package.

This is a verbatim copy of ``SecondaryScan``, ``scan_secondary_eclipse`` and
``secondary_reject_reason`` from ``discovery_pipeline/common/eb_guards.py``:
``qlp_exoplanet_hunt`` must not import from ``discovery_pipeline`` (see
``tests/test_isolation_and_deliverables.py``).  ``tests/test_eb_guards.py``
asserts the two copies give identical results.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

OCCULTATION_MAX_RATIO = 0.10


def _wrap_phase(x):
    """Map a phase in cycles to [-0.5, 0.5)."""
    return (np.asarray(x) + 0.5) % 1.0 - 0.5


@dataclass
class SecondaryScan:
    phase: float = np.nan
    depth: float = np.nan
    snr: float = np.nan
    n_points: int = 0
    ratio: float = np.nan


def scan_secondary_eclipse(
    t: np.ndarray,
    flux: np.ndarray,
    period: float,
    t0: float,
    duration_d: float,
    primary_depth: float,
    good: np.ndarray | None = None,
    min_points: int = 10,
) -> SecondaryScan:
    """Find the deepest box-shaped dip anywhere outside the primary transit.

    Phase-folds normalised ``flux`` (median ~ 1), bins it at a quarter of the
    transit duration, slides a duration-wide box across all phases that do
    not overlap the primary, and returns the most significant dip.  Noise is
    the robust (MAD) scatter of the out-of-primary points.

    This catches eccentric eclipsing binaries whose secondary eclipse is far
    from phase 0.5 (TIC 365356389's sits at phase 0.40).
    """
    out = SecondaryScan()
    t = np.asarray(t, dtype=float)
    flux = np.asarray(flux, dtype=float)
    ok = np.isfinite(t) & np.isfinite(flux)
    if good is not None:
        ok &= np.asarray(good, dtype=bool)
    if not (np.isfinite(period) and period > 0 and np.isfinite(duration_d) and duration_d > 0):
        return out
    t, flux = t[ok], flux[ok]
    if t.size < 4 * min_points:
        return out

    phase = ((t - t0) / period) % 1.0
    dur_ph = duration_d / period
    away = np.abs(_wrap_phase(phase)) > 1.0 * dur_ph
    if np.sum(away) < 4 * min_points:
        return out
    base = float(np.median(flux[away]))
    sig = 1.4826 * float(np.median(np.abs(flux[away] - base)))
    if not np.isfinite(sig) or sig <= 0:
        return out

    bin_w = max(dur_ph / 4.0, 1.0 / 20000.0)
    nbins = max(int(np.ceil(1.0 / bin_w)), 8)
    bin_w = 1.0 / nbins
    idx = np.minimum((phase / bin_w).astype(int), nbins - 1)
    resid = base - flux
    s = np.bincount(idx[away], weights=resid[away], minlength=nbins)
    n = np.bincount(idx[away], minlength=nbins).astype(float)
    win = max(int(round(0.9 * dur_ph / bin_w)), 1)
    # Circular running sums over ``win`` consecutive bins.
    s_ext = np.concatenate([s, s[:win]])
    n_ext = np.concatenate([n, n[:win]])
    cs = np.concatenate([[0.0], np.cumsum(s_ext)])
    cn = np.concatenate([[0.0], np.cumsum(n_ext)])
    ws = cs[win:win + nbins] - cs[:nbins]
    wn = cn[win:win + nbins] - cn[:nbins]
    centers = ((np.arange(nbins) + 0.5 * win) * bin_w) % 1.0
    # Exclude windows that overlap the primary transit.
    clear = np.abs(_wrap_phase(centers)) > (1.5 * dur_ph + 0.5 * win * bin_w)
    valid = clear & (wn >= min_points)
    if not np.any(valid):
        return out
    depth = np.where(valid, ws / np.maximum(wn, 1.0), np.nan)
    snr = depth / (sig / np.sqrt(np.maximum(wn, 1.0)))
    j = int(np.nanargmax(snr))
    out.phase = float(centers[j])
    out.depth = float(depth[j])
    out.snr = float(snr[j])
    out.n_points = int(wn[j])
    out.ratio = float(out.depth / primary_depth) if primary_depth and primary_depth > 0 else np.nan
    return out


def secondary_reject_reason(scan: SecondaryScan, min_snr: float = 5.0,
                            min_ratio: float = OCCULTATION_MAX_RATIO) -> str:
    """Reject when an off-primary dip is both significant and too deep for a planet.

    ``min_snr`` is higher than a single-phase test because the scan looks at
    hundreds of phases (look-elsewhere effect).
    """
    if np.isfinite(scan.snr) and np.isfinite(scan.ratio) and scan.snr >= min_snr and scan.ratio >= min_ratio:
        return f"SECONDARY_ANY_PHASE(phase={scan.phase:.3f},snr={scan.snr:.1f},r={scan.ratio:.2f})"
    return ""
