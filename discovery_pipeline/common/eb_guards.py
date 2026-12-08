"""Eclipsing-binary and contamination guards shared by every transit hunter.

These checks exist because the Wave 3 sweeps promoted false positives that
NASA's own SPOC products already flagged:

* TIC 365356389 (the "Warm Jupiter" RNAAS draft): SPOC lists TCE 1 at
  P = 7.87416 d with a 137,779 ppm (13.8%) eclipse and TCE 2 at the same
  period with 21,519 ppm, offset by 0.40 in phase.  The rescue script cut
  TCE 1 for being too deep *before* grouping by star, kept TCE 2 (the
  secondary eclipse) and the phase-0.5-only secondary check could not see
  an eccentric binary's other eclipse at phase 0.40.
* TIC 198366673: the kept 0.88 d signal is exactly half of SPOC's 1.76 d,
  9.5%-deep primary TCE.
* TIC 140889464: the TPF difference image sits ~24" off target on a
  fainter Gaia neighbour, yet a fixed 0.5 px threshold with no noise model
  or neighbour comparison was used to call it "on target".

Every function here is pure numpy/pandas so it can be unit-tested offline.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

# Period ratios (other / candidate) treated as "the same system".
HARMONICS: tuple[float, ...] = (1.0 / 3.0, 0.5, 1.0, 2.0, 3.0)

# A same-period signal shallower than this fraction of the candidate could
# still be a planet's occultation; anything deeper is a stellar eclipse.
OCCULTATION_MAX_RATIO = 0.10

TESS_PIXEL_ARCSEC = 21.0


# ---------------------------------------------------------------------------
# 1. Catalog level: compare every TCE against all other TCEs on the same star
# ---------------------------------------------------------------------------

def _wrap_phase(x: np.ndarray | float) -> np.ndarray | float:
    """Map a phase in cycles to [-0.5, 0.5)."""
    return (np.asarray(x) + 0.5) % 1.0 - 0.5


@dataclass
class SiblingVerdict:
    """Outcome of comparing one TCE against the other TCEs of its star."""

    reject: bool = False
    reason: str = ""
    related: list[dict] = field(default_factory=list)


def classify_against_siblings(
    cand: dict,
    others: pd.DataFrame,
    period_tol: float = 0.003,
    occultation_max_ratio: float = OCCULTATION_MAX_RATIO,
    alias_depth_ratio: float = 1.3,
) -> SiblingVerdict:
    """Decide whether ``cand`` is really a piece of an eclipsing binary.

    ``cand`` and ``others`` use the columns ``period``, ``epoch``,
    ``duration_hr`` and ``depth_ppm`` (BTJD epochs, ppm depths).  ``others``
    must already exclude ``cand`` itself, but may contain TCEs of the same
    star from other sector spans (repeat detections are recognised and
    ignored).

    Rejection rules
    ---------------
    * Same period, different phase (two eclipses per orbit) and the other
      dip is deeper than ``occultation_max_ratio`` x the candidate: the pair
      is a primary + secondary eclipse.  It does not matter which one the
      candidate is.
    * Same period, same phase but much deeper (> 3x): the candidate is a
      degraded re-detection of a deep eclipse.
    * Period ratio 1/3, 1/2, 2 or 3, epochs aligned, and the related signal
      more than ``alias_depth_ratio`` x deeper: the candidate is an alias
      (e.g. both eclipses of an EB folded together).  Near-equal depths are a
      planet re-detected at a multiple of its period (data gaps) and are kept.
    """
    verdict = SiblingVerdict()
    p_c = float(cand["period"])
    t_c = float(cand["epoch"])
    dur_c_d = float(cand.get("duration_hr", np.nan)) / 24.0
    dep_c = float(cand["depth_ppm"])
    if not (np.isfinite(p_c) and p_c > 0 and np.isfinite(dep_c) and dep_c > 0):
        return verdict
    if not np.isfinite(dur_c_d) or dur_c_d <= 0:
        dur_c_d = 0.02 * p_c
    # Phase window inside which two detections are "the same event".
    same_event_win = max(2.0 * dur_c_d / p_c, 0.02)

    for _, o in others.iterrows():
        p_o = float(o["period"])
        dep_o = float(o["depth_ppm"])
        if not (np.isfinite(p_o) and p_o > 0 and np.isfinite(dep_o) and dep_o > 0):
            continue
        ratio = p_o / p_c
        k = next((h for h in HARMONICS if abs(ratio / h - 1.0) < period_tol), None)
        if k is None:
            continue
        t_o = float(o["epoch"])
        dphase = float(_wrap_phase((t_o - t_c) / p_c)) if np.isfinite(t_o) else np.nan
        info = {
            "plnt_num": o.get("plnt_num"),
            "span": o.get("span"),
            "harmonic": k,
            "period": p_o,
            "depth_ppm": dep_o,
            "phase_offset": dphase,
        }
        verdict.related.append(info)

        if k == 1.0:
            if not np.isfinite(dphase):
                continue
            # Projecting an epoch many cycles away with slightly different periods
            # smears the phase; skip comparisons whose phase is not trustworthy.
            n_cyc = abs(t_o - t_c) / p_c
            if n_cyc * abs(p_o - p_c) / p_c > 0.5 * same_event_win:
                info["phase_unreliable"] = True
                continue
            if abs(dphase) > same_event_win:
                # Two distinct dips per orbit at the same period.
                if dep_o >= occultation_max_ratio * dep_c:
                    verdict.reject = True
                    role = "primary" if dep_o > dep_c else "secondary"
                    verdict.reason = (
                        f"EB_SIBLING: same-period {role} eclipse {dep_o:.0f} ppm at phase "
                        f"{dphase:+.3f} (candidate {dep_c:.0f} ppm)"
                    )
            elif dep_o > 3.0 * dep_c:
                verdict.reject = True
                verdict.reason = (
                    f"EB_SIBLING: same ephemeris re-detected at {dep_o:.0f} ppm "
                    f"(> 3x candidate {dep_c:.0f} ppm)"
                )
        elif dep_o > alias_depth_ratio * dep_c and np.isfinite(t_o):
            # An alias of the same eclipse train shares its transit times: with the
            # shorter of the two periods, the epochs must line up to within the
            # transit window.  Resonant planet pairs (e.g. TOI-1136 c/d, ratio
            # 2.0002) have unrelated epochs and are kept.
            p_short, p_long = min(p_o, p_c), max(p_o, p_c)
            m = round(p_long / p_short)
            win_short = max(2.0 * dur_c_d / p_short, 0.02)
            align = abs(float(_wrap_phase((t_o - t_c) / p_short)))
            drift = abs(t_o - t_c) / p_short * abs(p_long / m - p_short) / p_short
            if drift > 0.5 * win_short:
                info["phase_unreliable"] = True
                continue
            if align <= win_short:
                verdict.reject = True
                verdict.reason = (
                    f"EB_ALIAS: deeper signal {dep_o:.0f} ppm at P x {k:.3g} = {p_o:.5f} d, epochs aligned "
                    f"(candidate {dep_c:.0f} ppm)"
                )
        if verdict.reject:
            break
    return verdict


def normalize_spoc_tce_table(df: pd.DataFrame, span: str = "") -> pd.DataFrame:
    """Reduce a raw SPOC ``*_dvr-tcestats.csv`` table to the sibling-check columns."""
    def col(name: str) -> pd.Series:
        if name in df.columns:
            return pd.to_numeric(df[name], errors="coerce")
        return pd.Series(np.nan, index=df.index)

    out = pd.DataFrame({
        "tic": col("ticid"),
        "plnt_num": col("tce_plnt_num"),
        "period": col("tce_period"),
        "epoch": col("tce_time0bt"),
        "duration_hr": col("tce_duration"),
        "depth_ppm": col("tce_depth"),
        "wst_depth": col("wst_depth"),
        "wst_robstat": col("wst_robstat"),
        "span": span,
    })
    out = out.dropna(subset=["tic", "period", "depth_ppm"])
    out["tic"] = out["tic"].astype(np.int64)
    return out


def flag_eb_siblings(all_tces: pd.DataFrame, **kwargs) -> pd.DataFrame:
    """Run :func:`classify_against_siblings` for every TCE of every star.

    ``all_tces`` must contain *every* TCE of the stars of interest, before any
    depth/radius/SNR cut, with columns ``tic, plnt_num, span, period, epoch,
    duration_hr, depth_ppm``.  Returns the frame with ``eb_reject`` (bool)
    and ``eb_reason`` (str) columns added.
    """
    res = all_tces.copy()
    res["eb_reject"] = False
    res["eb_reason"] = ""
    multi = res.groupby("tic")["tic"].transform("size") > 1
    for _, grp in res[multi].groupby("tic"):
        for idx, row in grp.iterrows():
            v = classify_against_siblings(row.to_dict(), grp.drop(index=idx), **kwargs)
            if v.reject:
                res.at[idx, "eb_reject"] = True
                res.at[idx, "eb_reason"] = v.reason
    return res


def sibling_reject_reasons(candidates: pd.DataFrame, raw: pd.DataFrame, **kwargs) -> pd.Series:
    """Sibling check for a (cut) candidate list against the full, *uncut* TCE table.

    ``candidates`` and ``raw`` both need ``tic, span, plnt_num, period, epoch,
    duration_hr, depth_ppm``.  ``raw`` should hold every TCE of every span
    that was loaded, so a candidate is compared with deep signals that the
    planet-like cuts removed and with detections of the same star in other
    sector spans.  Returns a Series of rejection reasons ("" = keep) aligned
    with ``candidates.index``.
    """
    reasons = pd.Series("", index=candidates.index, dtype=object)
    if candidates.empty or raw.empty:
        return reasons
    raw_sub = raw[raw["tic"].isin(set(candidates["tic"]))]
    by_tic = {tic: grp for tic, grp in raw_sub.groupby("tic")}
    for idx, row in candidates.iterrows():
        grp = by_tic.get(row["tic"])
        if grp is None or len(grp) < 2:
            continue
        others = grp[~((grp["span"] == row["span"]) & (grp["plnt_num"] == row["plnt_num"]))]
        v = classify_against_siblings(row.to_dict(), others, **kwargs)
        if v.reject:
            reasons.at[idx] = v.reason
    return reasons


def weak_secondary_flag(
    depth_ppm: float,
    wst_depth_ppm: float,
    wst_robstat: float,
    min_robstat: float = 7.0,
    max_ratio: float = OCCULTATION_MAX_RATIO,
) -> str:
    """Use SPOC DV's own weak-secondary test (anywhere in phase, not just 0.5).

    Returns a rejection reason or an empty string.
    """
    if not all(np.isfinite(v) for v in (depth_ppm, wst_depth_ppm, wst_robstat)):
        return ""
    if depth_ppm <= 0 or wst_robstat < min_robstat:
        return ""
    if wst_depth_ppm >= max_ratio * depth_ppm:
        return f"DV_WEAK_SECONDARY({wst_depth_ppm:.0f}ppm,robstat={wst_robstat:.1f})"
    return ""


def dv_centroid_flag(offset_arcsec: float, offset_err_arcsec: float, max_sigma: float = 3.0,
                     max_arcsec: float = 12.0) -> str:
    """Reject on DV difference-image centroid offset by *significance*, not only size.

    SPOC writes ``-1`` for a missing error; such rows are treated as unmeasured.
    """
    if not np.isfinite(offset_arcsec) or offset_arcsec < 0:
        return ""
    if offset_arcsec >= max_arcsec:
        return f"DV_CENTROID({offset_arcsec:.1f}\")"
    if np.isfinite(offset_err_arcsec) and offset_err_arcsec > 0:
        sig = offset_arcsec / offset_err_arcsec
        if sig >= max_sigma:
            return f"DV_CENTROID({offset_arcsec:.1f}\",{sig:.1f}sig)"
    return ""


# ---------------------------------------------------------------------------
# 2. Light-curve level: search the whole orbit for a second eclipse
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# 3. Pixel level: difference-image centroid with a noise model
# ---------------------------------------------------------------------------

@dataclass
class OddEvenResult:
    depth_odd: float = np.nan
    depth_even: float = np.nan
    sig: float = np.nan
    frac: float = np.nan
    n_odd: int = 0
    n_even: int = 0


def per_transit_depths(t: np.ndarray, flux: np.ndarray, period: float, t0: float, duration_d: float,
                       good: np.ndarray | None = None, in_frac: float = 0.35, oot_lo: float = 1.0,
                       oot_hi: float = 2.5, min_in: int = 3, min_oot: int = 6) -> tuple[np.ndarray, np.ndarray]:
    """Depth of every individual transit against its own local baseline.

    Returns ``(epoch, depth)``; epochs are integer cycle numbers from ``t0``.
    """
    t = np.asarray(t, dtype=float)
    f = np.asarray(flux, dtype=float)
    ok = np.isfinite(t) & np.isfinite(f)
    if good is not None:
        ok &= np.asarray(good, dtype=bool)
    t, f = t[ok], f[ok]
    ep = np.round((t - t0) / period)
    dt = np.abs(t - (t0 + ep * period))
    epochs, depths = [], []
    for e in np.unique(ep):
        m = ep == e
        inn = m & (dt <= in_frac * duration_d)
        oot = m & (dt > oot_lo * duration_d) & (dt <= oot_hi * duration_d)
        if inn.sum() < min_in or oot.sum() < min_oot:
            continue
        epochs.append(int(e))
        depths.append(float(np.median(f[oot]) - np.mean(f[inn])))
    return np.asarray(epochs, dtype=int), np.asarray(depths, dtype=float)


def odd_even_test(t, flux, period, t0, duration_d, good=None) -> OddEvenResult:
    """Odd vs even transit depths, compared with their transit-to-transit scatter.

    A white-noise error ignores red noise and depth offsets between sectors and
    cadences, and called confirmed hot Jupiters 9-13 sigma "odd/even"; a Welch t
    statistic over per-transit depths does not.
    """
    res = OddEvenResult()
    ep, d = per_transit_depths(t, flux, period, t0, duration_d, good=good)
    odd, even = d[ep % 2 == 1], d[ep % 2 == 0]
    res.n_odd, res.n_even = int(odd.size), int(even.size)
    if odd.size < 3 or even.size < 3:
        return res
    res.depth_odd, res.depth_even = float(np.mean(odd)), float(np.mean(even))
    se = np.sqrt(np.var(odd, ddof=1) / odd.size + np.var(even, ddof=1) / even.size)
    diff = abs(res.depth_odd - res.depth_even)
    res.sig = float(diff / se) if se > 0 else np.inf
    res.frac = float(diff / max(abs(res.depth_odd), abs(res.depth_even), 1e-12))
    return res


def max_transit_duration_hr(period_d: float, rstar_rsun: float, k: float = 0.1) -> float:
    """Longest possible (central, circular) transit for a main-sequence host of radius ``rstar_rsun``.

    Mass from M ~ R**1.25 (main sequence, valid below ~1.5 Rsun); NaN otherwise.
    Observed / maximum is <= 1.18 for 61 confirmed planets; a blended binary on a
    larger star can run far longer (TIC 32068898: 4.0 h where 0.8 h is possible).
    """
    if not (np.isfinite(period_d) and np.isfinite(rstar_rsun)) or period_d <= 0 or not (0.08 < rstar_rsun < 1.5):
        return np.nan
    m = rstar_rsun ** 1.25
    a_rsun = (m * (period_d / 365.25) ** 2) ** (1.0 / 3.0) * 215.032
    x = min(rstar_rsun * (1.0 + k) / a_rsun, 1.0)
    return float(period_d / np.pi * np.arcsin(x) * 24.0)


def diff_image_centroid(diff_img: np.ndarray, peak_img: np.ndarray | None = None,
                        window_sigma_px: float = 1.0, n_iter: int = 20) -> tuple[float, float]:
    """Sub-pixel centroid (row, col) of the difference-image source.

    The source is the peak of ``peak_img`` (default ``diff_img``); passing a
    significance image keeps a bright neighbour whose flux wanders from capturing
    the peak just because its absolute difference is large.  The position is an
    iterated Gaussian-windowed first moment (SExtractor's "windowed" centroid)
    over positive pixels within 3 px, which, unlike a plain 3x3 centre of mass, is
    not dragged toward the centre of the brightest pixel.
    """
    d = np.asarray(diff_img, dtype=float)
    sel = d if peak_img is None else np.asarray(peak_img, dtype=float)
    clean = np.where(np.isfinite(sel), sel, -np.inf)
    if not np.isfinite(clean).any():
        return np.nan, np.nan
    pr, pc = np.unravel_index(int(np.argmax(clean)), clean.shape)
    r0, r1 = max(0, pr - 3), min(d.shape[0], pr + 4)
    c0, c1 = max(0, pc - 3), min(d.shape[1], pc + 4)
    sub = np.maximum(np.nan_to_num(d[r0:r1, c0:c1], nan=0.0), 0.0)
    if sub.sum() <= 0:
        return float(pr), float(pc)
    rr, cc = np.mgrid[r0:r1, c0:c1]
    y, x = float(pr), float(pc)
    w2 = 2.0 * window_sigma_px ** 2
    for _ in range(n_iter):
        w = sub * np.exp(-((rr - y) ** 2 + (cc - x) ** 2) / w2)
        if w.sum() <= 0:
            break
        y_new, x_new = float((rr * w).sum() / w.sum()), float((cc * w).sum() / w.sum())
        # Windowed moments of a Gaussian converge to the centre; the factor 2 speeds that up.
        y_new, x_new = y + 2.0 * (y_new - y), x + 2.0 * (x_new - x)
        y_new = min(max(y_new, r0), r1 - 1)
        x_new = min(max(x_new, c0), c1 - 1)
        if abs(y_new - y) < 1e-4 and abs(x_new - x) < 1e-4:
            y, x = y_new, x_new
            break
        y, x = y_new, x_new
    return y, x


@dataclass
class CentroidResult:
    cent_row: float = np.nan
    cent_col: float = np.nan
    sigma_row: float = np.nan
    sigma_col: float = np.nan
    offset_px: float = np.nan
    offset_sigma: float = np.nan
    n_transits: int = 0
    method: str = ""


def transit_diff_stack(
    flux_cube: np.ndarray,
    t: np.ndarray,
    period: float,
    t0: float,
    duration_d: float,
    in_frac: float = 0.45,
    oot_lo: float = 1.2,
    oot_hi: float = 3.0,
    min_in: int = 3,
    min_oot: int = 6,
) -> np.ndarray:
    """One out-minus-in difference image per transit, each with a local baseline.

    The baseline is the median of frames within ``oot_lo``-``oot_hi`` durations of
    that transit only, so slow drifts and a neighbour's own variability largely
    cancel instead of leaking into a phase-folded difference.
    Returns an array of shape (n_transits, ny, nx); empty if none qualify.
    """
    cube = np.asarray(flux_cube, dtype=float)
    t = np.asarray(t, dtype=float)
    epoch = np.round((t - t0) / period)
    dt = t - (t0 + epoch * period)
    out = []
    for e in np.unique(epoch):
        m = epoch == e
        a = np.abs(dt[m])
        inn = a <= in_frac * duration_d
        oot = (a > oot_lo * duration_d) & (a <= oot_hi * duration_d)
        if inn.sum() < min_in or oot.sum() < min_oot:
            continue
        sub = cube[m]
        out.append(np.nanmedian(sub[oot], axis=0) - np.nanmedian(sub[inn], axis=0))
    if not out:
        return np.empty((0,) + cube.shape[1:])
    return np.stack(out)


def _robust_sigma(x) -> float:
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if x.size < 3:
        return np.nan
    return float(1.4826 * np.median(np.abs(x - np.median(x))))


def centroid_from_stack(
    stack: np.ndarray,
    tgt_row: float,
    tgt_col: float,
    n_boot: int = 200,
    sigma_floor_px: float = 0.15,
    seed: int = 12345,
) -> CentroidResult:
    """Centroid of the mean per-transit difference image, peak chosen on significance.

    The error comes from resampling whole transits, so it includes transit-to-transit
    systematics.  Needs at least three transits.
    """
    res = CentroidResult(method="stack")
    st = np.asarray(stack, dtype=float)
    n = st.shape[0]
    res.n_transits = int(n)
    if n < 3:
        return res

    def _cent(s):
        mean = np.nanmean(s, axis=0)
        sd = np.nanstd(s, axis=0, ddof=1)
        snr = mean / np.where(sd > 0, sd / np.sqrt(s.shape[0]), np.inf)
        return diff_image_centroid(mean, snr)

    res.cent_row, res.cent_col = _cent(st)
    rng = np.random.default_rng(seed)
    rows, cols = [], []
    for _ in range(n_boot):
        r, c = _cent(st[rng.integers(0, n, n)])
        rows.append(r)
        cols.append(c)
    # Robust spread: with few transits an occasional resample's peak jumps to a noise
    # pixel, which would blow up a plain standard deviation.
    # Floor added in quadrature: calibrated on 61 confirmed planets re-detected by the
    # sweeps (WCS and PSF-shape systematics of ~0.15 px per axis; 48 ON-TARGET, 3 NEB).
    res.sigma_row = float(np.hypot(_robust_sigma(rows), sigma_floor_px))
    res.sigma_col = float(np.hypot(_robust_sigma(cols), sigma_floor_px))
    dr, dc = res.cent_row - tgt_row, res.cent_col - tgt_col
    res.offset_px = float(np.hypot(dr, dc))
    res.offset_sigma = float(np.hypot(dr / res.sigma_row, dc / res.sigma_col))
    return res


def centroid_with_uncertainty(
    flux_cube: np.ndarray,
    in_mask: np.ndarray,
    oot_mask: np.ndarray,
    transit_id: np.ndarray,
    tgt_row: float,
    tgt_col: float,
    n_boot: int = 150,
    sigma_floor_px: float = 0.03,
    seed: int = 12345,
) -> CentroidResult:
    """Phase-folded difference-image centroid plus a bootstrap error and offset significance.

    Fallback for when there are too few transits for ``centroid_from_stack``.
    In-transit frames are resampled by whole transits when there are at
    least three (so the error includes transit-to-transit systematics);
    otherwise by frame.
    """
    res = CentroidResult(method="folded")
    cube = np.asarray(flux_cube, dtype=float)
    in_mask = np.asarray(in_mask, dtype=bool)
    oot_mask = np.asarray(oot_mask, dtype=bool)
    if in_mask.sum() < 3 or oot_mask.sum() < 3:
        return res
    oot_img = np.nanmedian(cube[oot_mask], axis=0)
    res.cent_row, res.cent_col = diff_image_centroid(oot_img - np.nanmedian(cube[in_mask], axis=0))

    rng = np.random.default_rng(seed)
    in_idx = np.flatnonzero(in_mask)
    tid = np.asarray(transit_id)[in_idx]
    groups = [in_idx[tid == u] for u in np.unique(tid)]
    res.n_transits = len(groups)
    rows, cols = [], []
    for _ in range(n_boot):
        if len(groups) >= 3:
            pick = rng.integers(0, len(groups), len(groups))
            sel = np.concatenate([groups[i] for i in pick])
        else:
            sel = rng.choice(in_idx, size=in_idx.size, replace=True)
        r, c = diff_image_centroid(oot_img - np.nanmedian(cube[sel], axis=0))
        rows.append(r)
        cols.append(c)
    res.sigma_row = max(float(np.nanstd(rows)), sigma_floor_px)
    res.sigma_col = max(float(np.nanstd(cols)), sigma_floor_px)
    dr, dc = res.cent_row - tgt_row, res.cent_col - tgt_col
    res.offset_px = float(np.hypot(dr, dc))
    res.offset_sigma = float(np.hypot(dr / res.sigma_row, dc / res.sigma_col))
    return res


GAIA_DR3_EPOCH = 2016.0


def btjd_to_year(btjd: float) -> float:
    """Julian year of a TESS BJD-2457000 time (J2016.0 = JD 2457389.0)."""
    return GAIA_DR3_EPOCH + (float(btjd) + 2457000.0 - 2457389.0) / 365.25


def propagate_radec(ra: np.ndarray, dec: np.ndarray, pmra_masyr: np.ndarray, pmdec_masyr: np.ndarray,
                    from_year: float, to_year: float) -> tuple[np.ndarray, np.ndarray]:
    """Linear proper-motion propagation (pmra includes cos(dec), as in Gaia); NaN pm = no motion."""
    ra = np.asarray(ra, dtype=float)
    dec = np.asarray(dec, dtype=float)
    dy = float(to_year) - float(from_year)
    pa = np.nan_to_num(np.asarray(pmra_masyr, dtype=float), nan=0.0)
    pd_ = np.nan_to_num(np.asarray(pmdec_masyr, dtype=float), nan=0.0)
    dec_new = dec + pd_ * dy / 3.6e6
    ra_new = ra + pa * dy / 3.6e6 / np.cos(np.radians(dec))
    return ra_new, dec_new


def gaia_at_epoch(gaia_df: pd.DataFrame | None, target_ra: float, target_dec: float,
                  year: float, target_year: float = 2000.0) -> tuple[pd.DataFrame | None, int | None]:
    """Gaia sources moved to ``year``, plus the row label of the target.

    The target is the source whose position propagated to ``target_year`` (the epoch
    of the input coordinates; TIC positions are J2000) lies closest to them, so a
    high-proper-motion star is matched to itself, not to whatever now sits there.
    """
    if gaia_df is None or gaia_df.empty or "pmra" not in gaia_df.columns:
        return gaia_df, None
    g = gaia_df.copy()
    ra_t, de_t = propagate_radec(g["ra"], g["dec"], g["pmra"], g["pmdec"], GAIA_DR3_EPOCH, target_year)
    cosd = np.cos(np.radians(target_dec))
    sep = np.hypot((ra_t - target_ra) * cosd, de_t - target_dec) * 3600.0
    tgt_label = g.index[int(np.argmin(sep))] if np.min(sep) < 10.0 else None
    g["ra"], g["dec"] = propagate_radec(g["ra"], g["dec"], g["pmra"], g["pmdec"], GAIA_DR3_EPOCH, year)
    return g, tgt_label


def max_dilution_dmag(depth_ppm: float) -> float:
    """Faintest neighbour (G mag difference) that could produce ``depth_ppm`` with a 100% eclipse."""
    if not np.isfinite(depth_ppm) or depth_ppm <= 0:
        return np.nan
    return float(-2.5 * np.log10(depth_ppm * 1e-6))


def localize_host(
    cent_ra: float,
    cent_dec: float,
    target_ra: float,
    target_dec: float,
    target_gmag: float,
    gaia_df: pd.DataFrame | None,
    depth_ppm: float,
    margin_arcsec: float = 0.25 * TESS_PIXEL_ARCSEC,
) -> tuple[str, str]:
    """Is the target the most likely host of the difference-image centroid?

    Returns ``(flag, detail)`` with ``flag`` one of ``TARGET``,
    ``NEIGHBOUR_CLOSER`` or ``NO_GAIA``.  Only neighbours bright enough to
    produce ``depth_ppm`` with a total eclipse are considered.
    """
    if gaia_df is None or gaia_df.empty or not np.isfinite(cent_ra):
        return "NO_GAIA", ""
    cosd = np.cos(np.radians(target_dec))

    def sep(ra, dec):
        return np.hypot((np.asarray(ra) - cent_ra) * cosd, np.asarray(dec) - cent_dec) * 3600.0

    sep_t = float(sep(target_ra, target_dec))
    nb = gaia_df.copy()
    nb["_sep_tgt"] = np.hypot((nb["ra"] - target_ra) * cosd, nb["dec"] - target_dec) * 3600.0
    nb = nb[nb["_sep_tgt"] > 2.0]  # drop the target itself
    if np.isfinite(target_gmag):
        lim = max_dilution_dmag(depth_ppm)
        nb = nb[(nb["phot_g_mean_mag"] - target_gmag) <= lim]
    if nb.empty:
        return "TARGET", f"centroid {sep_t:.1f}\" from target; no neighbour bright enough"
    nb["_sep_c"] = sep(nb["ra"].to_numpy(), nb["dec"].to_numpy())
    best_idx = nb["_sep_c"].idxmin()
    best = nb.loc[best_idx]
    src_id = gaia_df.loc[best_idx, "source_id"] if "source_id" in gaia_df.columns else "?"
    if best["_sep_c"] + margin_arcsec < sep_t:
        dg = best["phot_g_mean_mag"] - target_gmag if np.isfinite(target_gmag) else np.nan
        return "NEIGHBOUR_CLOSER", (
            f"centroid {sep_t:.1f}\" from target but {best['_sep_c']:.1f}\" from Gaia "
            f"{src_id} (dG={dg:+.2f}, {best['_sep_tgt']:.1f}\" from target)"
        )
    return "TARGET", f"centroid {sep_t:.1f}\" from target; nearest viable neighbour {best['_sep_c']:.1f}\""


def tpf_verdict(cres: CentroidResult, host_flag: str, max_px: float = 0.5,
                max_sigma: float = 3.0, tiny_px: float = 0.15, clear_sigma: float = 2.0,
                max_err_px: float = 0.5) -> str:
    """Combine size, significance and neighbour tests into one TPF flag.

    ``NEB``: the offset is significant (>= ``max_sigma``) and not negligible, or a
    neighbour that could host the signal fits the centroid better than the target
    and the offset is at least marginal (>= ``clear_sigma``).
    ``ON-TARGET``: the offset is small (< ``max_px``), not even marginal
    (< ``clear_sigma``, or below ``tiny_px``), measured to within ``max_err_px``
    (when an error is available), and no neighbour fits better.
    ``INCONCLUSIVE``: anything else, e.g. a large offset measured too noisily to
    mean anything.  It is not a pass.
    """
    if not np.isfinite(cres.offset_px):
        return "NO_CENTROID"
    sig = cres.offset_sigma if np.isfinite(cres.offset_sigma) else np.inf
    err = float(np.hypot(cres.sigma_row, cres.sigma_col))
    if cres.offset_px >= tiny_px and sig >= max_sigma:
        return "NEB"
    if host_flag == "NEIGHBOUR_CLOSER" and sig >= clear_sigma:
        return "NEB"
    # A pass also needs a measurement precise enough to mean something: with a
    # positional error of a pixel or more, "no significant offset" excludes nothing.
    precise = not np.isfinite(err) or err <= max_err_px
    if (host_flag != "NEIGHBOUR_CLOSER" and precise and cres.offset_px < max_px
            and (sig < clear_sigma or cres.offset_px < tiny_px)):
        return "ON-TARGET"
    return "INCONCLUSIVE"
