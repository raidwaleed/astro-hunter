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
import warnings

import numpy as np
import pandas as pd

# Period ratios (other / candidate) treated as "the same system".
HARMONICS: tuple[float, ...] = (1.0 / 3.0, 0.5, 1.0, 2.0, 3.0)

# A same-period signal shallower than this fraction of the candidate could
# still be a planet's occultation; anything deeper is a stellar eclipse.
OCCULTATION_MAX_RATIO = 0.10

# A dip that lives in one orbit only and stacks to at least this fraction of the
# candidate's depth makes the transits "not unique" (lone_event_verdict).
LONE_EVENT_MIN_RATIO = 0.5

# A circular orbit puts the secondary eclipse at phase 0.5.  A dip found within this
# window of it is one trial fixed in advance, not the best of the hundreds of phases
# the whole-orbit scan looks at, so it needs less significance (secondary_verdict).
HALF_PHASE_WINDOW = 0.02
HALF_PHASE_MIN_SNR = 4.0

# The examined sectors that do not confirm a signal must fall this many of their own
# (white-noise) errors short of half the confirmed depth before the signal is called
# not persistent (persistence_verdict).
NOT_PERSISTENT_MIN_SIG = 8.0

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


def _pos(value) -> float:
    """A positive finite float, else NaN (SPOC writes -1 for 'not measured')."""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return np.nan
    return v if (np.isfinite(v) and v > 0) else np.nan


def classify_against_siblings(
    cand: dict,
    others: pd.DataFrame,
    period_tol: float = 0.003,
    occultation_max_ratio: float = OCCULTATION_MAX_RATIO,
    alias_depth_ratio: float = 1.5,
    max_phase_sigma: float = 0.10,
) -> SiblingVerdict:
    """Decide whether ``cand`` is really a piece of an eclipsing binary.

    ``cand`` and ``others`` use the columns ``period``, ``epoch``,
    ``duration_hr`` and ``depth_ppm`` (BTJD epochs, ppm depths), and
    optionally ``span``, ``period_err`` and ``snr``.  ``others`` must already
    exclude ``cand`` itself, but may contain TCEs of the same star from other
    sector spans.

    Two TCEs of the *same table* were found in the same data, so their phases
    compare directly.  Across tables the epochs can be years apart and the
    phase difference is only as good as the periods: it carries an uncertainty
    of (cycles between epochs) x (period error), which is allowed for.  Before
    this, one real transit seen in two sectors often looked like "two eclipses
    per orbit" and cost 10% of confirmed planets.

    Rejection rules
    ---------------
    * Same table, same period, different phase and the other dip deeper than
      ``occultation_max_ratio`` x the candidate: a primary + secondary
      eclipse.  It does not matter which one the candidate is.
    * Same period and more than 3x deeper, in the same table at the same phase
      or in another table at any phase: the candidate is a secondary eclipse or
      a degraded re-detection of a deep eclipse.
    * Another table, phase trustworthy, different phase, and depths that differ
      by more than 2x: a second eclipse that the candidate's table missed.
      Similar depths across tables are the same event and are kept.
    * Period ratio 1/3, 1/2, 2 or 3, epochs aligned, and the related signal
      more than ``alias_depth_ratio`` x deeper (and, when both SNRs are known,
      significantly so): the candidate is an alias (e.g. both eclipses of an
      EB folded together).  Near-equal depths are a planet re-detected at a
      multiple of its period (data gaps) and are kept.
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
    span_c = cand.get("span")
    perr_c, snr_c = _pos(cand.get("period_err")), _pos(cand.get("snr"))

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
        perr_o, snr_o = _pos(o.get("period_err")), _pos(o.get("snr"))

        if k == 1.0:
            if not np.isfinite(dphase):
                continue
            same_table = span_c is not None and o.get("span") is not None and span_c == o.get("span")
            # Phase uncertainty from projecting one epoch onto the other.  The difference
            # between the two periods is itself a sample of their error, so it is a floor.
            n_cyc = abs(t_o - t_c) / p_c
            sig_p = np.nanmax([np.hypot(np.nan_to_num(perr_c), np.nan_to_num(perr_o)), abs(p_o - p_c)])
            sig_phase = n_cyc * sig_p / p_c
            different_phase = abs(dphase) > same_event_win + 3.0 * sig_phase
            phase_ok = sig_phase <= max_phase_sigma
            info["phase_sigma"] = sig_phase
            if same_table:
                if not phase_ok:
                    info["phase_unreliable"] = True
                    continue
                if different_phase:
                    # Two distinct dips per orbit in the same data.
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
            elif dep_o > 3.0 * dep_c:
                # Much deeper at the same period in another table: the candidate is the
                # secondary of that eclipse, or a degraded detection of it.
                verdict.reject = True
                verdict.reason = (
                    f"EB_SIBLING: same period seen at {dep_o:.0f} ppm in {o.get('span')} "
                    f"(> 3x candidate {dep_c:.0f} ppm)"
                )
            elif not phase_ok:
                info["phase_unreliable"] = True
            elif different_phase and dep_o >= occultation_max_ratio * dep_c and not (0.5 <= dep_o / dep_c <= 2.0):
                verdict.reject = True
                role = "primary" if dep_o > dep_c else "secondary"
                verdict.reason = (
                    f"EB_SIBLING: same-period {role} eclipse {dep_o:.0f} ppm at phase "
                    f"{dphase:+.3f} in {o.get('span')} (candidate {dep_c:.0f} ppm)"
                )
        elif dep_o > alias_depth_ratio * dep_c and np.isfinite(t_o):
            # Noise alone makes depths differ; when both SNRs are known the excess must
            # be significant (depth error ~ depth / SNR).
            if np.isfinite(snr_c) and np.isfinite(snr_o):
                if (dep_o - dep_c) / np.hypot(dep_o / snr_o, dep_c / snr_c) < 3.0:
                    continue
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


@dataclass
class SecondaryRecurrence:
    """How the dip found by :func:`scan_secondary_eclipse` is spread over the orbits."""

    n_orbits: int = 0                     # orbits observed at the dip's phase
    n_orbits_dip: int = 0                 # of those, orbits whose own depth reaches half the stacked depth
    snr_without_deepest: float = np.nan   # stacked SNR with the orbit that contributes most left out
    snr_odd: float = np.nan               # stacked SNR of the odd-numbered orbits (NaN: none observed)
    snr_even: float = np.nan

    @property
    def recurs(self) -> bool:
        """A secondary eclipse shows in every orbit.

        A lone event (a flare dip, a momentum dump, one transit of another planet) lives
        in one orbit, and a planet in a 2:1 resonance transits in every other orbit: the
        first fails the leave-one-out test, the second the odd/even one.
        """
        if self.n_orbits < 2 or self.n_orbits_dip < max(2, int(np.ceil(0.5 * self.n_orbits))):
            return False
        if not (np.isfinite(self.snr_without_deepest) and self.snr_without_deepest >= 3.0):
            return False
        halves = [x for x in (self.snr_odd, self.snr_even) if np.isfinite(x)]
        return len(halves) < 2 or min(halves) >= 2.0


def secondary_recurrence(t: np.ndarray, flux: np.ndarray, period: float, t0: float, duration_d: float,
                         scan: SecondaryScan, good: np.ndarray | None = None) -> SecondaryRecurrence:
    """In which orbits does the dip found by :func:`scan_secondary_eclipse` show up?

    An orbit counts as observed when it has at least half as many points in the window
    as the best-covered orbit, and shows the dip when its own mean depth reaches half
    the stacked depth.
    """
    none = SecondaryRecurrence()
    if not (np.isfinite(scan.phase) and np.isfinite(scan.depth) and scan.depth > 0
            and np.isfinite(period) and period > 0 and np.isfinite(duration_d) and duration_d > 0):
        return none
    t = np.asarray(t, dtype=float)
    flux = np.asarray(flux, dtype=float)
    ok = np.isfinite(t) & np.isfinite(flux)
    if good is not None:
        ok &= np.asarray(good, dtype=bool)
    t, flux = t[ok], flux[ok]
    x = (t - t0) / period - scan.phase
    cyc = np.round(x)
    dur_ph = duration_d / period
    in_win = np.abs(x - cyc) <= 0.45 * dur_ph
    away = np.abs(_wrap_phase((t - t0) / period)) > 1.0 * dur_ph
    if np.sum(in_win) < 3 or np.sum(away) < 10:
        return none
    base = float(np.median(flux[away]))
    sigma = 1.4826 * float(np.median(np.abs(flux[away] - base)))
    orbit, inv = np.unique(cyc[in_win].astype(np.int64), return_inverse=True)
    count = np.bincount(inv).astype(float)
    total = np.bincount(inv, weights=base - flux[in_win])
    observed = count >= max(3.0, 0.5 * count.max())
    orbit, count, total = orbit[observed], count[observed], total[observed]

    def snr(keep: np.ndarray) -> float:
        if not np.any(keep) or not sigma > 0:
            return np.nan
        return float(np.sum(total[keep]) / (sigma * np.sqrt(np.sum(count[keep]))))

    others = np.ones(len(orbit), dtype=bool)
    others[int(np.argmax(total))] = False
    return SecondaryRecurrence(
        n_orbits=int(len(orbit)),
        n_orbits_dip=int(np.sum(total / count >= 0.5 * scan.depth)),
        snr_without_deepest=snr(others) if len(orbit) > 1 else 0.0,
        snr_odd=snr(orbit % 2 != 0),
        snr_even=snr(orbit % 2 == 0),
    )


def secondary_verdict(scan: SecondaryScan, recurrence: SecondaryRecurrence, max_planet_ppm: float = np.nan,
                      min_snr: float = 5.0, min_ratio: float = OCCULTATION_MAX_RATIO,
                      half_phase_min_snr: float = HALF_PHASE_MIN_SNR,
                      half_phase_window: float = HALF_PHASE_WINDOW) -> str:
    """Reject text for an off-primary dip that only a stellar companion explains, else ``""``.

    The dip must be significant, recur from orbit to orbit, and be either at least
    ``min_ratio`` of the primary or deeper, by 3 sigma, than any occultation the planet
    could produce (``max_planet_ppm``, from :func:`max_occultation_ppm`).

    Significant means ``min_snr`` for a dip anywhere in the orbit, because the scan keeps
    the best of hundreds of phases.  Within ``half_phase_window`` of phase 0.5, where the
    secondary eclipse of a circular binary must fall, the scan is one trial fixed in
    advance and ``half_phase_min_snr`` is enough.

    Measured 2026-12-13.  The lower threshold at phase 0.5 adds no rejection among 117
    confirmed planets (their strongest recurring dip there reaches 3.3 sigma and is small
    enough to be a hot Jupiter's occultation) and one among 46 TFOPWG false positives.  In
    the all-tables hunt it removes 3 of the 95 light-curve survivors, all three rejected
    by ExoMiner++ as well.  One of them, TIC 220479919, has a 773 ppm dip at 4.8 sigma
    where a planet could show 86 ppm and had slipped past the 5 sigma threshold; it is
    listed as a false positive by Lastovka et al. (arXiv:2610.28518).
    """
    at_half = np.isfinite(scan.phase) and abs(scan.phase - 0.5) <= half_phase_window
    need_snr = min(min_snr, half_phase_min_snr) if at_half else min_snr
    if not (np.isfinite(scan.snr) and np.isfinite(scan.depth) and scan.snr >= need_snr and recurrence.recurs):
        return ""
    where = f"phase={scan.phase:.3f},snr={scan.snr:.1f},{recurrence.n_orbits_dip}/{recurrence.n_orbits} orbits"
    if np.isfinite(scan.ratio) and scan.ratio >= min_ratio:
        return f"SECONDARY_ANY_PHASE({where},r={scan.ratio:.2f})"
    depth_ppm = scan.depth * 1e6
    if np.isfinite(max_planet_ppm) and (depth_ppm - max_planet_ppm) >= 3.0 * depth_ppm / scan.snr:
        return f"SECONDARY_TOO_DEEP({where},{depth_ppm:.0f}ppm > {max_planet_ppm:.0f}ppm a planet could show)"
    return ""


def lone_event_verdict(scan: SecondaryScan, recurrence: SecondaryRecurrence, min_snr: float = 5.0,
                       min_ratio: float = LONE_EVENT_MIN_RATIO) -> str:
    """Reject text when one isolated event elsewhere in the light curve rivals the transit, else ``""``.

    The uniqueness test of the Kepler Robovetter, reduced to the case measured here.  The
    deepest off-transit dip found by :func:`scan_secondary_eclipse` is significant, stacks
    to at least ``min_ratio`` of the transit depth, and shows in exactly one orbit.  A
    light curve that holds such an event (a momentum dump, a scattered-light ramp, one
    eclipse of something else) can supply two or three more at a "period" by chance, so
    the transits are not established as periodic.  A dip that recurs is an eclipsing
    binary's secondary and is judged by :func:`secondary_verdict` instead.

    Measured 2026-12-13.  Fired on 2 of 115 confirmed planets and 0 of 46 TFOPWG false
    positives; among signals that had passed every other light-curve test in the
    all-tables hunt, on 42 of the 109 that independent classifiers reject (ExoMiner++
    score < 0.1, or labelled not-a-transit) and on 0 of the 9 they accept.  Nearly all
    have two or three "transits".
    """
    if not (np.isfinite(scan.snr) and np.isfinite(scan.ratio) and scan.snr >= min_snr and scan.ratio >= min_ratio):
        return ""
    if recurrence.n_orbits_dip != 1:
        return ""
    return (f"NOT_UNIQUE(phase={scan.phase:.3f},snr={scan.snr:.1f},r={scan.ratio:.2f},"
            f"1/{recurrence.n_orbits} orbits)")


def max_occultation_ppm(depth_ppm: float, period_d: float, rstar_rsun: float, teff_k: float,
                        wavelength_um: float = 0.95) -> float:
    """Deepest occultation (ppm) a planet with this transit could show in the TESS band.

    Deliberately generous: all starlight reflected (geometric albedo 1) plus the thermal
    glow of a dayside that keeps all its heat (T_day = Teff * sqrt(R*/a) * (2/3)**0.25),
    taken at the red end of the band.  WASP-18 b gets ~1450 ppm (observed ~340) and
    KELT-9 b ~1950 (observed ~650).  A second dip deeper than this is light from a
    self-luminous companion: a star.  NaN when the host is unknown.
    """
    if not (np.isfinite(depth_ppm) and depth_ppm > 0 and np.isfinite(period_d) and period_d > 0
            and np.isfinite(rstar_rsun) and 0.08 < rstar_rsun < 4.0 and np.isfinite(teff_k) and teff_k > 2000):
        return np.nan
    a_over_r = (host_mass_msun(rstar_rsun) * (period_d / 365.25) ** 2) ** (1.0 / 3.0) * 215.032 / rstar_rsun
    a_over_r = max(a_over_r, 1.5)
    reflected = depth_ppm / a_over_r ** 2
    t_day = teff_k * np.sqrt(1.0 / a_over_r) * (2.0 / 3.0) ** 0.25
    x = 14387.77 / wavelength_um  # hc / (k lambda), in K
    thermal = depth_ppm * np.expm1(x / teff_k) / np.expm1(x / t_day)
    return float(reflected + thermal)


@dataclass
class OtherSectors:
    """What the sectors that do not confirm a signal show at its ephemeris, taken together."""

    n: int = 0
    depth_ppm: float = np.nan     # inverse-variance mean depth in those sectors
    err_ppm: float = np.nan
    missing_sig: float = np.nan   # (half the confirmed depth - depth_ppm) / err_ppm


def other_sectors_depth(depths_ppm, errs_ppm, confirmed_depth_ppm: float) -> OtherSectors:
    """Combine the transit depths measured in the sectors that did not confirm a signal.

    The confirming sectors are picked because they show the dip, so their depth says
    nothing about whether the signal persists.  The other examined sectors were not
    picked: if together they show less than half the confirmed depth, the "transit"
    belongs to a few sectors and not to the star's orbit.  ``missing_sig`` is how many
    of their own errors they fall short of half the confirmed depth (negative when they
    show more than half).  Sectors without a finite depth and a positive error are skipped.
    """
    d = np.asarray(depths_ppm, dtype=float)
    e = np.asarray(errs_ppm, dtype=float)
    ok = np.isfinite(d) & np.isfinite(e) & (e > 0)
    if not np.any(ok):
        return OtherSectors()
    w = 1.0 / e[ok] ** 2
    depth = float(np.sum(w * d[ok]) / np.sum(w))
    err = float(1.0 / np.sqrt(np.sum(w)))
    missing = (0.5 * confirmed_depth_ppm - depth) / err if np.isfinite(confirmed_depth_ppm) else np.nan
    return OtherSectors(n=int(np.sum(ok)), depth_ppm=depth, err_ppm=err, missing_sig=float(missing))


def persistence_verdict(other: OtherSectors, min_sig: float = NOT_PERSISTENT_MIN_SIG) -> str:
    """Reject text when the sectors that do not confirm rule the signal out, else ``""``.

    A transit is there in every sector that could show it.  ``other`` (from
    :func:`other_sectors_depth`) holds the depth of the examined sectors that did not
    confirm; when it falls ``min_sig`` of its own errors short of half the confirmed
    depth, the dip belongs to the sectors that were picked for showing it.

    The caller passes white-noise errors, which are two to three times too small on real
    light curves (TIC 143705205, no dip in two of five sectors: 15.9 with those errors,
    4.9 with errors from null epochs), hence a threshold of 8.  The caller must also leave
    out sectors where its ephemeris cannot be trusted, and must not search around the
    predicted time (VETTING_ROADMAP.md section 4.4, lesson 9).

    Measured 2026-12-13.  Benchmark: 5 of the 117 confirmed planets that reach the test
    have an examined sector that did not confirm, 3 of them near enough to judge; the
    largest value is 0.1.  Of 46 false positives one is rejected (TIC 357457104, 29).  That
    is little evidence, and the reason the threshold sits where only a plainly absent
    signal reaches it.
    """
    if other.n < 1 or not (np.isfinite(other.missing_sig) and other.missing_sig >= min_sig):
        return ""
    return (f"NOT_PERSISTENT({other.n} other sectors: {other.depth_ppm:.0f}+-{other.err_ppm:.0f}ppm,"
            f"{other.missing_sig:.1f}sig short of half the depth)")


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


@dataclass
class OddEvenTiming:
    offset_min: float = np.nan   # mean mid-time of the odd transits minus the even ones, minutes
    sig: float = np.nan          # that offset as a Gaussian-equivalent significance
    n_odd: int = 0
    n_even: int = 0


def per_transit_times(t: np.ndarray, flux: np.ndarray, period: float, t0: float, duration_d: float,
                      good: np.ndarray | None = None, window: float = 3.0, max_shift: float = 1.0,
                      n_shift: int = 61) -> tuple[np.ndarray, np.ndarray]:
    """Mid-time of every individual transit, as an offset from the ephemeris in days.

    The dip's shape comes from the fold of all transits (binned, so no model is assumed).
    Each transit is fitted with that shape, shifted in time, on its own straight-line
    baseline; the shift with the smallest residual is its offset.  A transit is left out
    when it lacks data on either side of mid-transit or of the dip, or when its best shift
    sits on the edge of the search range (+-``max_shift`` durations).

    Returns ``(epoch, offset_days)``; epochs are integer cycle numbers from ``t0``.
    """
    empty = (np.zeros(0, dtype=int), np.zeros(0, dtype=float))
    t = np.asarray(t, dtype=float)
    f = np.asarray(flux, dtype=float)
    ok = np.isfinite(t) & np.isfinite(f)
    if good is not None:
        ok &= np.asarray(good, dtype=bool)
    if not (np.isfinite(period) and np.isfinite(duration_d) and period > 0 and duration_d > 0):
        return empty
    t, f = t[ok], f[ok]
    ep = np.round((t - t0) / period)
    x = t - (t0 + ep * period)
    near = np.abs(x) <= window * duration_d
    f, ep, x = f[near], ep[near], x[near]
    outside = np.abs(x) > 1.25 * duration_d
    if x.size < 60 or outside.sum() < 20:
        return empty
    # Shape of the dip: binned fold, lightly smoothed, flat outside the dip.
    n_bins = int(np.clip(x.size // 20, 24, 96))
    edges = np.linspace(-window * duration_d, window * duration_d, n_bins + 1)
    idx = np.clip(np.digitize(x, edges) - 1, 0, n_bins - 1)
    cnt = np.bincount(idx, minlength=n_bins)
    have = cnt >= 3
    if have.sum() < 12:
        return empty
    centres = (0.5 * (edges[:-1] + edges[1:]))[have]
    prof = float(np.median(f[outside])) - np.bincount(idx, weights=f, minlength=n_bins)[have] / cnt[have]
    prof = np.convolve(np.pad(prof, 1, mode="edge"), np.ones(3) / 3.0, mode="valid")
    prof[np.abs(centres) > 1.25 * duration_d] = 0.0
    if not np.any(prof > 0):
        return empty
    shifts = np.linspace(-max_shift, max_shift, n_shift) * duration_d
    step = shifts[1] - shifts[0]
    epochs, offsets = [], []
    for e in np.unique(ep):
        m = ep == e
        xe, fe = x[m], f[m]
        inn = np.abs(xe) <= 0.5 * duration_d
        if (inn & (xe < 0)).sum() < 2 or (inn & (xe > 0)).sum() < 2:
            continue
        if (xe < -0.75 * duration_d).sum() < 4 or (xe > 0.75 * duration_d).sum() < 4:
            continue
        chi = np.full(n_shift, np.inf)
        ones = np.ones_like(xe)
        for i, sh in enumerate(shifts):
            a = np.column_stack([ones, xe, -np.interp(xe - sh, centres, prof, left=0.0, right=0.0)])
            coef = np.linalg.lstsq(a, fe, rcond=None)[0]
            if coef[2] > 0:   # a brightening is not a transit time
                r = fe - a @ coef
                chi[i] = float(r @ r)
        j = int(np.argmin(chi))
        if not np.isfinite(chi[j]) or j in (0, n_shift - 1):
            continue
        lo, mid, hi = chi[j - 1], chi[j], chi[j + 1]
        curv = lo - 2.0 * mid + hi
        frac = 0.5 * (lo - hi) / curv if (np.isfinite(lo) and np.isfinite(hi) and curv > 0) else 0.0
        epochs.append(int(e))
        offsets.append(float(shifts[j] + np.clip(frac, -0.5, 0.5) * step))
    return np.asarray(epochs, dtype=int), np.asarray(offsets, dtype=float)


def odd_even_timing_test(t, flux, period, t0, duration_d, good=None) -> OddEvenTiming:
    """Do the odd transits arrive early or late compared with the even ones?

    Two near-identical stars on a slightly eccentric orbit eclipse each other at intervals
    that alternate around half the orbital period.  Found at that half period, the two sets
    of eclipses have the same depth and the phase-0.5 window is empty, so the depth and
    secondary tests pass; only the timing gives the pair away.  A planet's transits cannot
    alternate like this.  (TIC 350021134, a 2.3% dip every 3.25 d on an M dwarf: even
    transits 4.4 min early, odd ones 5.0 min late, in 12 and 7 transits; true period 6.50 d.)

    The offset is compared with the transit-to-transit scatter of the mid-times (Welch's t),
    and ``sig`` is that statistic expressed as a Gaussian significance, so few transits do
    not overstate it.  NaN with fewer than 3 timed transits of either parity.
    """
    res = OddEvenTiming()
    ep, off = per_transit_times(t, flux, period, t0, duration_d, good=good)
    odd, even = off[ep % 2 == 1], off[ep % 2 == 0]
    res.n_odd, res.n_even = int(odd.size), int(even.size)
    if odd.size < 3 or even.size < 3:
        return res
    v_odd, v_even = np.var(odd, ddof=1) / odd.size, np.var(even, ddof=1) / even.size
    diff = float(np.mean(odd) - np.mean(even))
    res.offset_min = diff * 1440.0
    se2 = v_odd + v_even
    if not se2 > 0:
        return res
    from scipy import stats
    t_stat = abs(diff) / np.sqrt(se2)
    dof = se2 ** 2 / (v_odd ** 2 / (odd.size - 1) + v_even ** 2 / (even.size - 1))
    res.sig = float(min(stats.norm.isf(stats.t.sf(t_stat, dof)), t_stat))
    return res


# Median main sequence in Gaia DR3: absolute G magnitude against BP-RP colour, and the spread
# on its bright side (median minus 16th percentile).  Measured on DR3 stars within 50 pc with
# parallax_over_error > 50, RUWE < 1.2, non_single_star = 0 and ipd_frac_multi_peak <= 2, in
# 0.1-mag colour bins centred on MS_BP_RP (ESA archive, 2026-12-13; 318-1,048 stars a bin).
MS_BP_RP = np.round(np.arange(0.95, 3.46, 0.1), 2)
MS_ABS_G = np.array([5.361, 5.799, 6.133, 6.444, 6.728, 6.976, 7.248, 7.505, 7.770, 8.036, 8.342, 8.626, 8.956,
                     9.358, 9.790, 10.103, 10.424, 10.685, 11.010, 11.306, 11.573, 11.860, 12.120, 12.396,
                     12.606, 12.836])
MS_BRIGHT_SPREAD = np.array([0.251, 0.197, 0.160, 0.168, 0.143, 0.155, 0.152, 0.152, 0.173, 0.207, 0.192, 0.243,
                             0.307, 0.381, 0.528, 0.487, 0.455, 0.408, 0.421, 0.408, 0.376, 0.319, 0.291, 0.267,
                             0.212, 0.199])


@dataclass
class CmdExcess:
    mag: float = np.nan      # magnitudes brighter than the median main sequence (positive = too bright)
    sigma: float = np.nan    # the same in units of the sequence's bright-side spread at that colour
    dist_pc: float = np.nan


def cmd_excess(g_mag, bp_rp, parallax_mas) -> CmdExcess:
    """How far above the main sequence a K or M dwarf sits in Gaia's colour-magnitude diagram.

    Two equal stars seen as one are 0.75 mag too bright for their colour.  No light-curve
    test can show that: twin stars on a circular orbit, found at half their period, give
    equal, evenly spaced eclipses and nothing at phase 0.5.  (TIC 350021134, an eclipsing
    pair of M dwarfs that passed every other test but the odd/even timing: 1.2 mag too
    bright.)  Young stars that have not reached the main sequence are too bright as well.

    All fields are NaN outside 0.95 <= BP-RP <= 3.45 (hotter stars brighten as they age, so
    the excess means nothing there) and without a positive parallax.  Reddening is not
    corrected.  It adds about 1.4 mag of apparent excess per magnitude of E(BP-RP), so
    trust the value for nearby stars only.
    """
    res = CmdExcess()
    try:
        g, c, plx = float(g_mag), float(bp_rp), float(parallax_mas)
    except (TypeError, ValueError):
        return res
    if not (np.isfinite(g) and np.isfinite(c) and np.isfinite(plx)) or plx <= 0:
        return res
    res.dist_pc = 1000.0 / plx
    if not (MS_BP_RP[0] <= c <= MS_BP_RP[-1]):
        return res
    abs_g = g + 5.0 * np.log10(plx) - 10.0
    res.mag = float(np.interp(c, MS_BP_RP, MS_ABS_G) - abs_g)
    res.sigma = float(res.mag / np.interp(c, MS_BP_RP, MS_BRIGHT_SPREAD))
    return res


def host_mass_msun(rstar_rsun: float) -> float:
    """Rough host mass from its radius alone.

    Main sequence, M ~ R**1.25, below 1.5 Rsun.  Larger TESS targets are mostly stars
    leaving the main sequence, whose mass grows far more slowly with radius; the mass is
    capped at 2.5 Msun.  Good to ~20%, i.e. ~7% in transit duration.
    """
    if rstar_rsun < 1.5:
        return float(rstar_rsun ** 1.25)
    return float(min(1.5 ** 1.25 * (rstar_rsun / 1.5) ** 0.3, 2.5))


def max_transit_duration_hr(period_d: float, rstar_rsun: float, k: float = 0.1) -> float:
    """Duration (hours) of a central, circular transit across a host of radius ``rstar_rsun``.

    NaN outside 0.08-4 Rsun, where :func:`host_mass_msun` is not meaningful.  A blended
    binary on a larger star can run far longer (TIC 32068898: 4.0 h where 0.8 h is
    possible); a grazing eclipse runs far shorter (TIC 189349514: 0.7 h where 3.1 h is
    expected).
    """
    if not (np.isfinite(period_d) and np.isfinite(rstar_rsun)) or period_d <= 0 or not (0.08 < rstar_rsun < 4.0):
        return np.nan
    m = host_mass_msun(rstar_rsun)
    a_rsun = (m * (period_d / 365.25) ** 2) ** (1.0 / 3.0) * 215.032
    x = min(rstar_rsun * (1.0 + k) / a_rsun, 1.0)
    return float(period_d / np.pi * np.arcsin(x) * 24.0)


def central_transit_duration_hr(period_d, rstar_rsun, k: float = 0.1) -> np.ndarray:
    """:func:`max_transit_duration_hr` for arrays (NaN where it does not apply)."""
    p = np.asarray(period_d, dtype=float)
    r = np.asarray(rstar_rsun, dtype=float)
    ok = np.isfinite(p) & np.isfinite(r) & (p > 0) & (r > 0.08) & (r < 4.0)
    p_ok, r_ok = np.where(ok, p, 1.0), np.where(ok, r, 1.0)
    m = np.where(r_ok < 1.5, r_ok ** 1.25, np.minimum(1.5 ** 1.25 * (r_ok / 1.5) ** 0.3, 2.5))
    a_rsun = np.cbrt(m * (p_ok / 365.25) ** 2) * 215.032
    out = p_ok / np.pi * np.arcsin(np.minimum(r_ok * (1.0 + k) / a_rsun, 1.0)) * 24.0
    return np.where(ok, out, np.nan)


# Observed duration / central-transit duration.  Measured on SPOC TCEs of TFOPWG
# dispositioned TOIs (2026-12-13, one value per signal): confirmed planets span
# 0.36-1.14 (1st-99th percentile); 0.6% lie below 0.30 against 7.8% of false positives,
# and none above 1.50 against 11.7% of false positives.
DURATION_RATIO_MIN = 0.30
DURATION_RATIO_MAX = 1.50


def duration_ratio(duration_hr: float, period_d: float, rstar_rsun: float) -> float:
    """Observed transit duration over that of a central transit of the same host (NaN if unknown)."""
    t_max = max_transit_duration_hr(period_d, rstar_rsun)
    if not (np.isfinite(t_max) and t_max > 0 and np.isfinite(duration_hr) and duration_hr > 0):
        return np.nan
    return float(duration_hr / t_max)


def duration_reject_reason(duration_hr: float, period_d: float, rstar_rsun: float,
                           lo: float = DURATION_RATIO_MIN, hi: float = DURATION_RATIO_MAX) -> str:
    """Reject text when the duration does not fit a transit of this host, else ``""``.

    Too long: the eclipse of a larger star blended in.  Too short: a grazing eclipse,
    whose depth says nothing about the size of the eclipsing body (most are stars).
    """
    ratio = duration_ratio(duration_hr, period_d, rstar_rsun)
    if not np.isfinite(ratio):
        return ""
    t_max = duration_hr / ratio
    if ratio > hi:
        return f"DURATION_TOO_LONG({duration_hr:.2f}h = {ratio:.2f}x central {t_max:.2f}h for R*={rstar_rsun:.2f})"
    if ratio < lo:
        return f"DURATION_TOO_SHORT({duration_hr:.2f}h = {ratio:.2f}x central {t_max:.2f}h for R*={rstar_rsun:.2f}; grazing)"
    return ""


# ---------------------------------------------------------------------------
# Gaia DR3 epoch radial velocities: is the target itself a spectroscopic binary?
# ---------------------------------------------------------------------------

# Katz et al. 2023 (Gaia DR3 radial velocities): a star is RV-variable when
# rv_chisq_pvalue <= 0.01 and rv_renormalised_gof > 4 with rv_nb_transits >= 10, for
# templates of 3900-8000 K.  A transiting planet moves its host by < 1 km/s and a brown
# dwarf by < ~10 km/s peak to peak, so a variable star whose robust peak-to-peak
# amplitude reaches 20 km/s has a stellar companion.  Measured on ExoFOP TOI hosts with
# at least 10 Gaia RV visits (2026-12-13): the rule flags 9 of 761 hosts of confirmed
# planets (4 of them brown-dwarf or circumbinary systems), 170 of 744 hosts of TFOPWG
# false positives, and 22 of the 29 false positives whose ExoFOP comment names a
# spectroscopic binary.  65 of those 170 pass the RUWE and non_single_star gates.
# RV-variable stars below 20 km/s are only flagged: among hosts that pass the RUWE and
# non_single_star gates they are 2.8% of the planet hosts and 6.7% of the false positives.
GAIA_RV_MIN_TRANSITS = 10
GAIA_RV_MAX_PVALUE = 0.01
GAIA_RV_MIN_GOF = 4.0
GAIA_RV_SB_AMPLITUDE_KMS = 20.0
GAIA_RV_TEMPLATE_TEFF = (3900.0, 8000.0)


@dataclass
class GaiaRVVerdict:
    """``status`` is ``SB`` (reject), ``RV_VARIABLE`` (flag), ``OK`` or ``NO_DATA``."""

    status: str
    detail: str = ""

    @property
    def reject(self) -> bool:
        return self.status == "SB"


def gaia_rv_binary_flag(rv_amplitude_robust, rv_chisq_pvalue, rv_renormalised_gof, rv_nb_transits,
                        rv_template_teff=np.nan) -> GaiaRVVerdict:
    """Classify a star from its Gaia DR3 epoch-RV statistics (see the constants above).

    ``NO_DATA`` means Gaia publishes no usable statistics (fainter than G_RVS = 12, or
    fewer than 10 visits): the test could not be made, which is not the same as passing it.
    """
    def num(v) -> float:
        try:
            v = float(v)
        except (TypeError, ValueError):
            return np.nan
        return v if np.isfinite(v) else np.nan

    amp, pval, gof, n, teff = (num(v) for v in (rv_amplitude_robust, rv_chisq_pvalue, rv_renormalised_gof,
                                                rv_nb_transits, rv_template_teff))
    if not (np.isfinite(amp) and np.isfinite(pval) and np.isfinite(gof)):
        return GaiaRVVerdict("NO_DATA", "no Gaia epoch-RV statistics")
    if not (np.isfinite(n) and n >= GAIA_RV_MIN_TRANSITS):
        return GaiaRVVerdict("NO_DATA", f"only {0 if not np.isfinite(n) else int(n)} Gaia RV visits")
    detail = f"amp={amp:.1f}km/s,p={pval:.1e},gof={gof:.1f},n={int(n)}"
    if not (pval <= GAIA_RV_MAX_PVALUE and gof > GAIA_RV_MIN_GOF):
        return GaiaRVVerdict("OK", detail)
    in_range = np.isfinite(teff) and GAIA_RV_TEMPLATE_TEFF[0] <= teff <= GAIA_RV_TEMPLATE_TEFF[1]
    if amp >= GAIA_RV_SB_AMPLITUDE_KMS and in_range:
        return GaiaRVVerdict("SB", detail)
    return GaiaRVVerdict("RV_VARIABLE", detail)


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
    peak_snr: float = np.nan     # significance of the difference-image peak (stack only)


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


FFI_FAINT_PERCENTILE = 30.0   # share of a cutout's pixels that are read as sky
FFI_NOISE_CUT = 2.0           # a transit this many times noisier than the median one is left out


def subtract_frame_sky(flux_cube: np.ndarray, faint_percentile: float = FFI_FAINT_PERCENTILE) -> np.ndarray:
    """A cutout that is not background-subtracted, minus the change of its sky in each frame.

    The sky of a frame is a plane (a level and two slopes) through the pixels that are
    faintest on average, fitted to their change from their own median: star light in
    those pixels is the same in every frame and stays out of the fit.  The median image is
    left as it is; only what varies from frame to frame is removed.  A frame with a
    missing value among those pixels loses its median level only.
    """
    cube = np.asarray(flux_cube, dtype=float)
    n, ny, nx = cube.shape
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        med = np.nanmedian(cube, axis=0)
        faint = (np.isfinite(med) & (med <= np.nanpercentile(med, faint_percentile))).ravel()
        if faint.sum() < 6:
            return cube.copy()
        yy, xx = np.mgrid[0:ny, 0:nx]
        design = np.column_stack([np.ones(ny * nx), (yy - (ny - 1) / 2.0).ravel(), (xx - (nx - 1) / 2.0).ravel()])
        flat = cube.reshape(n, -1)
        change = flat[:, faint] - med.ravel()[faint]
        whole = np.isfinite(change).all(axis=1)
        sky = np.repeat(np.nanmedian(change, axis=1)[:, None], ny * nx, axis=1)
        if whole.any():
            coef, *_ = np.linalg.lstsq(design[faint], change[whole].T, rcond=None)
            sky[whole] = (design @ coef).T
    return (flat - np.nan_to_num(sky, nan=0.0)).reshape(cube.shape)


def remove_plane(img: np.ndarray, clip_sigma: float = 3.0) -> np.ndarray:
    """An image minus the plane (a level and two slopes) fitted to it; NaN pixels stay NaN.

    Two rounds of clipping keep a point source out of the fit, so its position and
    brightness are left alone wherever it sits in the image.
    """
    z = np.asarray(img, dtype=float)
    ny, nx = z.shape
    yy, xx = np.mgrid[0:ny, 0:nx]
    design = np.column_stack([np.ones(z.size), (yy - (ny - 1) / 2.0).ravel(), (xx - (nx - 1) / 2.0).ravel()])
    flat = z.ravel()
    finite = np.isfinite(flat)
    if finite.sum() < 6:
        return z - np.nanmedian(z) if finite.any() else z.copy()
    ok = finite.copy()
    coef = np.zeros(3)
    for _ in range(3):
        coef, *_ = np.linalg.lstsq(design[ok], flat[ok], rcond=None)
        res = flat - design @ coef
        scatter = _robust_sigma(res[ok])
        if not (np.isfinite(scatter) and scatter > 0):
            break
        keep = finite & (np.abs(res) < clip_sigma * scatter)
        if keep.sum() < 6 or np.array_equal(keep, ok):
            break
        ok = keep
    return (flat - design @ coef).reshape(z.shape)


def ffi_transit_diff_stack(flux_cube: np.ndarray, t: np.ndarray, period: float, t0: float, duration_d: float,
                           **kwargs) -> tuple[np.ndarray, np.ndarray]:
    """Per-transit difference images of a full-frame-image cutout, and the noise of each.

    A full-frame-image cutout (TESSCut) is calibrated but its sky is not subtracted, and
    scattered light changes that sky by far more than a shallow transit changes the star.
    Fed to ``transit_diff_stack`` as it comes, TIC 394278368 (a 280 ppm dip, 0.7 e-/s in
    the peak pixel) gave a stack whose every pixel was negative and a "centroid" 134
    arcsec from the star: one sector's images scattered by 260 e-/s.  Two steps fix that:

    * the sky of each frame, a level and a slope across the image, is taken off before
      differencing (``subtract_frame_sky``);
    * a plane is taken off each difference image (``remove_plane``), which removes what is
      left of a sky that changed during the transit.

    The same data then gave a single peak on the star, 5.4 sigma, 0.05 px from it.

    Returns ``(stack, noise)``: the images as ``transit_diff_stack`` returns them and the
    robust pixel scatter of each.  ``quiet_transits`` uses the second to leave out the
    transits that are still noisy (a momentum dump or the Moon in the field: the quality
    flags of a cutout do not mark every bad frame).
    """
    cube = np.asarray(flux_cube, dtype=float)
    stack = transit_diff_stack(subtract_frame_sky(cube), t, period, t0, duration_d, **kwargs)
    if not stack.shape[0]:
        return stack, np.empty(0)
    stack = np.stack([remove_plane(img) for img in stack])
    return stack, np.array([_robust_sigma(img.ravel()) for img in stack])


def quiet_transits(noise_by_part: list, cut: float = FFI_NOISE_CUT) -> list:
    """For each part (sector), the mask of transits no noisier than ``cut`` times the median.

    The median is taken over the transits of all parts together, so a sector that is bad
    throughout is left out as a whole instead of setting its own standard.  The noise is
    the scatter of a whole image, which a point source in one or two of its pixels barely
    changes: the choice does not depend on where the dip comes from.
    """
    parts = [np.asarray(n, dtype=float) for n in noise_by_part]
    pooled = np.concatenate(parts) if parts else np.empty(0)
    pooled = pooled[np.isfinite(pooled)]
    if not pooled.size:
        return [np.zeros(n.shape, dtype=bool) for n in parts]
    limit = cut * float(np.median(pooled))
    return [np.isfinite(n) & (n <= limit) for n in parts]


STACK_PRIOR_DOF = 4.0        # weight of the image-wide noise level in each pixel's variance
STACK_MIN_COVER_FRAC = 0.6   # share of the transits (and at least 3) that must cover the peak pixel


def stack_mean_and_snr(stack: np.ndarray, prior_var: float | None = None) -> tuple[np.ndarray, np.ndarray, float]:
    """Mean of a stack of per-transit difference images and the significance of each pixel.

    Returns ``(mean, snr, prior_var)``.  The significance is the mean over its standard
    error, with two safeguards that a handful of transits needs:

    * the pixel's variance is pulled toward the image-wide median variance
      (``STACK_PRIOR_DOF`` degrees of freedom).  A variance from three or four values is
      sometimes tiny by chance, and a pixel where the transits happen to agree would
      outrank the real source;
    * a pixel covered by fewer than ``STACK_MIN_COVER_FRAC`` of the transits (and by fewer
      than three) gets ``-inf``.  On a sky-grid stack of several sectors the corners are
      seen by one or two transits only.

    Before 2026-12-13 neither existed and an edge pixel seen by two transits could score
    a significance in the thousands and capture the centroid (TIC 150098860: 15 transits,
    difference image centred within 0.05 px of the star, reported 4.6 px away).
    """
    st = np.asarray(stack, dtype=float)
    n = st.shape[0]
    count = np.isfinite(st).sum(axis=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)   # pixels that no transit covers
        mean = np.nanmean(st, axis=0)
        var = np.nanvar(st, axis=0, ddof=1)
    covered = count >= max(3, int(np.ceil(STACK_MIN_COVER_FRAC * n)))
    if prior_var is None:
        usable = covered & np.isfinite(var) & (var > 0)
        prior_var = float(np.median(var[usable])) if usable.any() else 0.0
    dof = np.maximum(count - 1, 0)
    var_mod = (STACK_PRIOR_DOF * prior_var + dof * np.where(np.isfinite(var), var, 0.0)) / (STACK_PRIOR_DOF + dof)
    with np.errstate(divide="ignore", invalid="ignore"):
        snr = mean / np.sqrt(var_mod / np.maximum(count, 1))
    return mean, np.where(covered & np.isfinite(snr), snr, -np.inf), prior_var


# Significance the difference-image peak needs before the centroid means anything.  The
# peak is the brightest of 121 pixels, so pure noise reaches about 3 (median of 1,200
# simulated source-free stacks: 3.0; one reached 5).  A rejection needs a source found
# blind, anywhere in the image; a pass needs less, because the peak then sits at the one
# place where a source was expected.
STACK_MIN_PEAK_SNR = 5.0             # to call the source off target
STACK_MIN_PEAK_SNR_ON_TARGET = 3.5   # to call it on target


def offset_significance(dr: float, dc: float, boot_row: float, boot_col: float, n_units: int,
                        floor_px: float = 0.15) -> tuple[float, float, float]:
    """Per-axis errors and the Gaussian-equivalent significance of a centroid offset.

    ``boot_row`` and ``boot_col`` are the spreads of the centroid over resamples of
    ``n_units`` transits.  Returns ``(sigma_row, sigma_col, significance)``, where a
    significance of 3 means what "3 sigma" says: an offset this large arises by chance
    once in 370 times.  Three corrections make that true for a handful of transits:

    * resampling n units understates the error of their mean by sqrt((n - 1) / n);
    * an error estimated from n units is itself uncertain, so each axis is read against
      Student's t.  Its degrees of freedom follow Welch-Satterthwaite: n - 1 for the
      resampled part, unlimited for the fixed floor;
    * the offset has two axes, so the two are combined as a chi-square with two degrees
      of freedom (a plain quadrature sum reaches "3" by chance 1.1% of the time).

    Simulation (a smaller copy runs in tests/test_eb_guards.py::TestOffsetSignificance): a
    source exactly on the target, 400 stacks per case.  With a single-transit peak
    signal-to-noise of 2, the plain quadrature sum exceeded 3 in 11.0%, 7.5% and 5.2% of
    stacks of 3, 4 and 5 transits, this function in 2.8%, 3.0% and 1.5%, and
    ``tpf_verdict`` (which also asks for a detected peak) said NEB in 0.3% of each.  With
    a signal-to-noise of 1 the three figures are 33.8%, 9.0% and 0.3% for 3 transits.
    """
    from scipy import stats

    n = max(int(n_units), 2)
    inflate = np.sqrt(n / (n - 1.0))
    sigmas, zs = [], []
    for d, boot in ((dr, boot_row), (dc, boot_col)):
        if not (np.isfinite(d) and np.isfinite(boot)):
            return np.nan, np.nan, np.nan
        b = float(boot) * inflate
        sigma = float(np.hypot(b, floor_px))
        if sigma <= 0:
            return np.nan, np.nan, np.nan
        dof = np.inf if b <= 0 else (n - 1.0) * (sigma * sigma / (b * b)) ** 2
        t = abs(float(d)) / sigma
        tail = stats.norm.sf(t) if dof > 1e6 else stats.t.sf(t, dof)
        zs.append(float(stats.norm.isf(max(float(tail), 1e-300))))
        sigmas.append(sigma)
    p_two_axes = float(np.exp(-0.5 * (zs[0] ** 2 + zs[1] ** 2)))
    significance = float(max(stats.norm.isf(min(0.5 * p_two_axes, 0.5)), 0.0))
    return sigmas[0], sigmas[1], significance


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
    systematics; ``offset_significance`` turns it into a significance that holds for
    few transits.  ``peak_snr`` is the significance of the peak itself.  Needs at least
    three transits.
    """
    res = CentroidResult(method="stack")
    st = np.asarray(stack, dtype=float)
    n = st.shape[0]
    res.n_transits = int(n)
    if n < 3:
        return res

    mean, snr, prior_var = stack_mean_and_snr(st)
    res.cent_row, res.cent_col = diff_image_centroid(mean, snr)
    finite_snr = snr[np.isfinite(snr)]
    res.peak_snr = float(finite_snr.max()) if finite_snr.size else np.nan
    rng = np.random.default_rng(seed)
    rows, cols = [], []
    for _ in range(n_boot):
        # The same noise prior for every resample: one that drew a transit three times
        # would otherwise see zero variance everywhere.
        m, sn, _ = stack_mean_and_snr(st[rng.integers(0, n, n)], prior_var)
        r, c = diff_image_centroid(m, sn)
        rows.append(r)
        cols.append(c)
    # Robust spread: with few transits an occasional resample's peak jumps to a noise
    # pixel, which would blow up a plain standard deviation.
    # Floor added in quadrature: calibrated on 61 confirmed planets re-detected by the
    # sweeps (WCS and PSF-shape systematics of ~0.15 px per axis; 48 ON-TARGET, 3 NEB).
    dr, dc = res.cent_row - tgt_row, res.cent_col - tgt_col
    res.offset_px = float(np.hypot(dr, dc))
    res.sigma_row, res.sigma_col, res.offset_sigma = offset_significance(
        dr, dc, _robust_sigma(rows), _robust_sigma(cols), n, sigma_floor_px)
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


def resample_to_sky_grid(img: np.ndarray, world2pix, ra0: float, dec0: float, half: int = 5,
                         scale_arcsec: float = TESS_PIXEL_ARCSEC) -> np.ndarray:
    """One image resampled onto a square grid on the sky centred on ``(ra0, dec0)``.

    Rows run north and columns east, ``scale_arcsec`` apart; the centre is element
    ``[half, half]``.  ``world2pix(ra, dec)`` returns the (column, row) of each sky
    position in ``img``.  Bilinear; anything outside the image is NaN.

    Difference images of one star from different sectors lie on different pixel grids
    at different roll angles.  On this grid they can be stacked, which is what lets a
    signal with one or two transits per sector reach the three transits that
    ``centroid_from_stack`` needs for an honest error.
    """
    from scipy.ndimage import map_coordinates

    off = (np.arange(2 * half + 1) - half) * scale_arcsec / 3600.0
    ddec, dra = np.meshgrid(off, off, indexing="ij")
    ra = ra0 + dra / np.cos(np.radians(dec0))
    dec = dec0 + ddec
    col, row = world2pix(ra.ravel(), dec.ravel())
    out = map_coordinates(np.asarray(img, dtype=float), [np.asarray(row, dtype=float), np.asarray(col, dtype=float)],
                          order=1, mode="constant", cval=np.nan)
    return out.reshape(ra.shape)


def sky_grid_offset_arcsec(cent_row: float, cent_col: float, half: int = 5,
                           scale_arcsec: float = TESS_PIXEL_ARCSEC) -> tuple[float, float]:
    """(east, north) offset in arcsec of a position on the ``resample_to_sky_grid`` grid."""
    return float((cent_col - half) * scale_arcsec), float((cent_row - half) * scale_arcsec)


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


def viable_neighbours(gaia_df: pd.DataFrame, target_ra: float, target_dec: float, target_gmag: float,
                      depth_ppm: float) -> pd.DataFrame:
    """Gaia sources other than the target that could make ``depth_ppm`` with a total eclipse.

    ``_sep_tgt`` is their distance from the target in arcsec.  Without a target magnitude
    every neighbour counts.
    """
    cosd = np.cos(np.radians(target_dec))
    nb = gaia_df.copy()
    nb["_sep_tgt"] = np.hypot((nb["ra"] - target_ra) * cosd, nb["dec"] - target_dec) * 3600.0
    nb = nb[nb["_sep_tgt"] > 2.0]  # drop the target itself
    if np.isfinite(target_gmag):
        nb = nb[(nb["phot_g_mean_mag"] - target_gmag) <= max_dilution_dmag(depth_ppm)]
    return nb


NEIGHBOUR_EXCLUDED_SIGMA = 3.0   # a neighbour closer to the centroid than this many errors is not ruled out


def least_excluded_neighbour(
    cent_ra: float,
    cent_dec: float,
    err_arcsec: float,
    target_ra: float,
    target_dec: float,
    target_gmag: float,
    gaia_df: pd.DataFrame | None,
    depth_ppm: float,
) -> dict:
    """The neighbour that the position of the dip rules out least.

    ``ON-TARGET`` says the centroid fits the star.  It does not say the centroid rules out
    the star next to it: a dip injected 12" from TIC 394278368 (0.6 TESS pixel) was called
    ``ON-TARGET`` in 18 of 54 trials, each time with the centroid part of the way to
    the neighbour (tools/pixel_injection_test.py; VETTING_ROADMAP.md 4.4).  This is the number
    that tells the two cases apart: the distance of the centroid from each neighbour that
    could make the dip, in units of the centroid's error along one axis (``err_arcsec``).

    Returns ``{"sigma", "sep_arcsec", "gmag"}`` for the neighbour with the smallest
    ``sigma`` (``sep_arcsec`` is its distance from the target), or ``{}`` when no
    neighbour is bright enough or there is no Gaia table.  ``sigma`` is NaN without a
    usable error: such a neighbour is not ruled out.
    """
    if gaia_df is None or gaia_df.empty or not np.isfinite(cent_ra):
        return {}
    nb = viable_neighbours(gaia_df, target_ra, target_dec, target_gmag, depth_ppm)
    if nb.empty:
        return {}
    cosd = np.cos(np.radians(target_dec))
    dist = np.hypot((nb["ra"] - cent_ra) * cosd, nb["dec"] - cent_dec) * 3600.0
    best = nb.loc[dist.idxmin()]
    usable = np.isfinite(err_arcsec) and err_arcsec > 0
    return {"sigma": float(dist.min() / err_arcsec) if usable else np.nan,
            "sep_arcsec": float(best["_sep_tgt"]), "gmag": float(best["phot_g_mean_mag"])}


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
    nb = viable_neighbours(gaia_df, target_ra, target_dec, target_gmag, depth_ppm)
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
                max_err_px: float = 0.5, min_peak_snr: float = STACK_MIN_PEAK_SNR,
                min_peak_snr_on_target: float = STACK_MIN_PEAK_SNR_ON_TARGET) -> str:
    """Combine size, significance and neighbour tests into one TPF flag.

    ``NEB``: the offset is significant (>= ``max_sigma``) and not negligible, or a
    neighbour that could host the signal fits the centroid better than the target
    and the offset is at least marginal (>= ``clear_sigma``).
    ``ON-TARGET``: the offset is small (< ``max_px``), not even marginal
    (< ``clear_sigma``, or below ``tiny_px``), measured to within ``max_err_px``
    (when an error is available), and no neighbour fits better.
    ``INCONCLUSIVE``: anything else, e.g. a large offset measured too noisily to
    mean anything.  It is not a pass.

    Two limits apply when the measurement itself is weak (benchmark numbers in
    VETTING_ROADMAP.md section 4.4):

    * a stack whose peak (``cres.peak_snr``) is fainter than ``min_peak_snr`` cannot
      say ``NEB`` and one fainter than ``min_peak_snr_on_target`` cannot say
      ``ON-TARGET``: without a detected source the brightest pixel is noise.  Every
      far-off centroid the stack gave for a confirmed planet had a peak below 5;
    * a phase-folded estimate from fewer than three transits cannot say ``NEB``: its
      error comes from resampling single frames and is too small.  On 24 confirmed
      planets with one or two transits in their best sector it said ``NEB`` six times.
    """
    if not np.isfinite(cres.offset_px):
        return "NO_CENTROID"
    sig = cres.offset_sigma if np.isfinite(cres.offset_sigma) else np.inf
    err = float(np.hypot(cres.sigma_row, cres.sigma_col))
    has_peak = np.isfinite(cres.peak_snr)
    frame_errors = cres.method == "folded" and cres.n_transits < 3
    if not frame_errors and (not has_peak or cres.peak_snr >= min_peak_snr):
        if cres.offset_px >= tiny_px and sig >= max_sigma:
            return "NEB"
        if host_flag == "NEIGHBOUR_CLOSER" and sig >= clear_sigma:
            return "NEB"
    # A pass also needs a measurement precise enough to mean something: with a
    # positional error of a pixel or more, "no significant offset" excludes nothing.
    precise = not np.isfinite(err) or err <= max_err_px
    detected = not has_peak or cres.peak_snr >= min_peak_snr_on_target
    if (detected and host_flag != "NEIGHBOUR_CLOSER" and precise and cres.offset_px < max_px
            and (sig < clear_sigma or cres.offset_px < tiny_px)):
        return "ON-TARGET"
    return "INCONCLUSIVE"
