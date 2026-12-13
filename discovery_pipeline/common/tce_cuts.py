"""Catalog-stage cuts on SPOC TCE tables, shared by the hunters and their benchmark.

The hunters used to spell these cuts out inline, and the benchmark re-typed them, so
the two could drift apart and nobody could say what a cut cost in real planets.  Here
every cut is a named column of one boolean table, so that

* the hunter applies exactly what the benchmark measures, and
* ``tools/benchmark_catalog_cuts.py`` can report, cut by cut, how many confirmed
  planets and how many known false positives each one removes.

Everything is pure numpy/pandas so it can be tested offline.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

from . import eb_guards

# Normalised column -> candidate names in a raw ``*_dvr-tcestats.csv`` table.
_RAW_COLUMNS: dict[str, tuple[str, ...]] = {
    "tic": ("ticid", "tic_id", "tic"),
    "tce_plnt_num": ("tce_plnt_num", "plnt_num"),
    "tce_period": ("tce_period", "period"),
    "tce_period_err": ("tce_period_err",),
    "tce_time0bt": ("tce_time0bt", "tce_time0bk", "tce_time0"),
    "tce_duration_hr": ("tce_duration", "duration"),
    "tce_depth_ppm": ("tce_depth", "depth"),
    "tce_model_snr": ("tce_model_snr", "tce_max_mult_ev"),
    "tce_prad": ("tce_prad", "prad"),
    "tce_sradius": ("tce_sradius", "sradius"),
    "tce_steff": ("tce_steff", "steff"),
    "tce_robstat": ("tce_robstat", "robstat"),
    "tce_oedp_stat": ("tce_bin_oedp_stat", "oedp_stat"),
    "tce_dicco_msky": ("tce_dicco_msky",),
    "tce_ditco_msky": ("tce_ditco_msky", "tce_dikco_msky"),
    "tce_dicco_msky_err": ("tce_dicco_msky_err",),
    "tce_ditco_msky_err": ("tce_ditco_msky_err", "tce_dikco_msky_err"),
    "wst_depth": ("wst_depth",),
    "wst_robstat": ("wst_robstat",),
    "tce_impact": ("tce_impact", "impact"),
    "boot_fap": ("boot_fap", "tce_boot_fap"),
    "tce_albedo_stat": ("tce_albedo_stat", "albedo_stat"),
    "tce_num_transits": ("tce_num_transits", "num_transits"),
}
_CORE = ("tic", "tce_period", "tce_time0bt", "tce_duration_hr", "tce_depth_ppm", "tce_model_snr")


def pick_col(columns, candidates):
    """First matching column name: case-insensitive exact, then token/substring."""
    lower_map = {c.lower().strip(): c for c in columns}
    for cand in candidates:
        cl = cand.lower()
        if cl in lower_map:
            return lower_map[cl]
    for cand in candidates:
        cl = cand.lower()
        if len(cl) <= 3:
            pat = rf"(?:^|_){re.escape(cl)}(?:$|_)"
            for col_l, orig in lower_map.items():
                if re.search(pat, col_l):
                    return orig
        else:
            for col_l, orig in lower_map.items():
                if cl in col_l:
                    return orig
    return None


def normalize_tce_table(df: pd.DataFrame, s_start: int, s_end: int) -> pd.DataFrame | None:
    """Reduce a raw SPOC TCE table to the columns the cuts use, in fixed units.

    Depth in ppm, epoch in BTJD, duration in hours.  Returns ``None`` when a core
    column is missing.  Rows without a TIC, period, epoch, duration, depth or SNR are
    dropped.
    """
    cols = list(df.columns)
    found = {norm: pick_col(cols, cands) for norm, cands in _RAW_COLUMNS.items()}
    if not all(found[c] for c in _CORE):
        return None

    def num(norm: str) -> pd.Series:
        name = found.get(norm)
        if name and name in df.columns:
            return pd.to_numeric(df[name], errors="coerce")
        return pd.Series(np.nan, index=df.index)

    c_secstr = pick_col(cols, ["tce_sectors"])
    sub = pd.DataFrame({"tic": num("tic"), "ms_span": f"s{s_start:04d}-s{s_end:04d}",
                        "ms_s_start": s_start, "ms_s_end": s_end})
    sub["tce_plnt_num"] = num("tce_plnt_num").fillna(1).astype(int)
    for norm in _RAW_COLUMNS:
        if norm not in ("tic", "tce_plnt_num"):
            sub[norm] = num(norm)
    sub["tce_sectors_mask"] = df[c_secstr].astype(str) if (c_secstr and c_secstr in df.columns) else ""

    # Unit safeguards: fractional depths and full Julian dates appear in some releases.
    med_dep = sub["tce_depth_ppm"].median()
    if np.isfinite(med_dep) and 0 < med_dep < 1.0:
        sub["tce_depth_ppm"] = sub["tce_depth_ppm"] * 1e6
    med_t0 = sub["tce_time0bt"].median()
    if np.isfinite(med_t0) and med_t0 > 2400000.0:
        sub["tce_time0bt"] = sub["tce_time0bt"] - 2457000.0

    need_prad = sub["tce_prad"].isna() & sub["tce_sradius"].notna() & (sub["tce_depth_ppm"] > 0)
    sub.loc[need_prad, "tce_prad"] = (
        sub.loc[need_prad, "tce_sradius"] * np.sqrt(sub.loc[need_prad, "tce_depth_ppm"] * 1e-6) * 109.076
    )
    sub = sub.dropna(subset=list(_CORE))
    sub["tic"] = sub["tic"].astype(np.int64)
    return sub


def sibling_view(sub: pd.DataFrame) -> pd.DataFrame:
    """The columns :func:`eb_guards.sibling_reject_reasons` needs, from a normalised table."""
    return pd.DataFrame({
        "tic": sub["tic"].to_numpy(),
        "span": sub["ms_span"].to_numpy(),
        "plnt_num": sub["tce_plnt_num"].to_numpy(),
        "period": sub["tce_period"].to_numpy(),
        "epoch": sub["tce_time0bt"].to_numpy(),
        "duration_hr": sub["tce_duration_hr"].to_numpy(),
        "depth_ppm": sub["tce_depth_ppm"].to_numpy(),
        "period_err": sub["tce_period_err"].to_numpy(),
        "snr": sub["tce_model_snr"].to_numpy(),
    })


@dataclass(frozen=True)
class CatalogCuts:
    """Thresholds of the catalog-stage cuts.  ``None`` switches a cut off."""

    min_snr: float | None = 10.0
    min_depth_ppm: float | None = 200.0
    max_depth_ppm: float | None = 25000.0
    min_period_d: float | None = 0.5
    max_period_d: float | None = 50.0
    min_duration_hr: float | None = 0.5
    max_duration_hr: float | None = 14.0
    min_prad: float | None = 0.5
    max_prad: float | None = 14.0
    min_sradius: float | None = 0.05
    max_sradius: float | None = 1.5
    min_transits: int | None = 3
    min_robstat: float | None = 8.0
    max_abs_oedp: float | None = 3.0
    centroid_max_sigma: float | None = 3.0
    centroid_max_arcsec: float | None = 12.0
    weak_secondary: bool = True
    max_impact: float | None = 0.90
    max_boot_fap: float | None = 1e-4
    max_albedo_stat: float | None = 3.0
    # Duration over that of a central transit of the host (eb_guards.duration_ratio):
    # far below 1 is a grazing eclipse, far above 1 an eclipse of some larger star.
    min_duration_ratio: float | None = None
    max_duration_ratio: float | None = None
    # DV difference-image offsets used by the centroid cut.  ``dicco`` is measured from
    # the out-of-transit centroid, which neighbours drag around in crowded fields;
    # ``ditco`` is measured from the catalogue position of the target.
    centroid_columns: tuple[str, ...] = ("tce_dicco_msky", "tce_ditco_msky")
    # Cuts decided by majority vote over all TCEs of the same signal (same star, same
    # period, any sector table) instead of TCE by TCE.  A real planet has one noisy
    # sector now and then; a real off-target binary is off target every time.
    vote_cuts: tuple[str, ...] = ()
    vote_max_fail_frac: float = 0.5

    def with_(self, **changes) -> "CatalogCuts":
        return replace(self, **changes)


# The cuts every sweep up to 2026-12-08 used.  Measured on 2026-12-13 against ExoFOP
# dispositions (all 109 single-sector and 25 multi-sector SPOC tables; 1,213 stars with a
# confirmed planet and 911 with a TFOPWG false positive that have a matching TCE): 53.1%
# of the planets survive them and 9.2% of the false positives.  The sibling check as it
# then was took the planets down to 47.9%.
LEGACY_CUTS = CatalogCuts()

# What the hunters apply now: 89.2% of the confirmed planets survive (87.6% after the
# sibling check) and 19.1% of the false positives (14.2% after it), which the Gaia,
# light-curve and pixel stages then have to remove.  Changes against LEGACY_CUTS:
#   * host radius up to 2.5 Rsun (was 1.5) and planet radius up to 22 Re (was 14, which
#     excluded most inflated hot Jupiters): the two largest losses of real planets;
#   * centroid from the catalogue position only, by majority vote over the signal's
#     TCEs (98% of planets pass, was 92%, for the same false-positive rejection);
#   * impact parameter and weak secondary by majority vote as well (removes 166 more
#     false positives for 24 planets);
#   * SNR >= 8, robust statistic >= 7, two transits, depths 100-40,000 ppm, periods to
#     120 d and |odd-even statistic| < 5;
#   * new: duration within 0.30-1.50 of a central transit of the host, by vote (removes
#     23 more false positives for 1 planet).
# Change only with tools/benchmark_catalog_cuts.py numbers in hand.
DEFAULT_CUTS = CatalogCuts(
    min_snr=8.0,
    min_depth_ppm=100.0,
    max_depth_ppm=40000.0,
    max_period_d=120.0,
    max_prad=22.0,
    max_sradius=2.5,
    min_transits=2,
    min_robstat=7.0,
    max_abs_oedp=5.0,
    centroid_columns=("tce_ditco_msky",),
    min_duration_ratio=eb_guards.DURATION_RATIO_MIN,
    max_duration_ratio=eb_guards.DURATION_RATIO_MAX,
    vote_cuts=("centroid", "impact", "weak_secondary", "duration_ratio"),
)

PHYSICAL = ("snr", "depth", "period", "duration", "prad", "sradius", "n_transits")
DV = ("robstat", "odd_even", "centroid", "weak_secondary", "impact", "boot_fap", "albedo", "duration_ratio")


def cut_table(sub: pd.DataFrame, cuts: CatalogCuts = DEFAULT_CUTS) -> pd.DataFrame:
    """One boolean column per cut (``True`` = the TCE passes it), indexed like ``sub``.

    Missing values and SPOC's sentinels (``-1``, ``-999``) mean "not measured" and pass,
    as they did when the cuts were inline.
    """
    def col(name: str) -> pd.Series:
        return sub[name] if name in sub.columns else pd.Series(np.nan, index=sub.index)

    def lo(s: pd.Series, v, strict=False) -> pd.Series:
        if v is None:
            return pd.Series(True, index=sub.index)
        return (s > v) if strict else (s >= v)

    def hi(s: pd.Series, v, strict=False) -> pd.Series:
        if v is None:
            return pd.Series(True, index=sub.index)
        return (s < v) if strict else (s <= v)

    t = pd.DataFrame(index=sub.index)
    t["snr"] = lo(col("tce_model_snr"), cuts.min_snr)
    dep = col("tce_depth_ppm")
    t["depth"] = lo(dep, cuts.min_depth_ppm) & hi(dep, cuts.max_depth_ppm)
    per = col("tce_period")
    t["period"] = lo(per, cuts.min_period_d) & hi(per, cuts.max_period_d)
    dur = col("tce_duration_hr")
    t["duration"] = lo(dur, cuts.min_duration_hr) & hi(dur, cuts.max_duration_hr)
    prad = col("tce_prad")
    t["prad"] = prad.isna() | (lo(prad, cuts.min_prad, strict=True) & hi(prad, cuts.max_prad, strict=True))
    srad = col("tce_sradius")
    t["sradius"] = srad.isna() | (lo(srad, cuts.min_sradius, strict=True) & hi(srad, cuts.max_sradius, strict=True))
    ntr = col("tce_num_transits")
    t["n_transits"] = ntr.isna() | lo(ntr, cuts.min_transits)

    rob = col("tce_robstat")
    t["robstat"] = ~(rob.notna() & (rob > 0)) | lo(rob, cuts.min_robstat)
    oe = col("tce_oedp_stat")
    t["odd_even"] = ~(oe.notna() & (oe > -900)) | hi(oe.abs(), cuts.max_abs_oedp, strict=True)

    cent_ok = np.ones(len(sub), dtype=bool)
    if cuts.centroid_max_sigma is not None or cuts.centroid_max_arcsec is not None:
        max_sigma = cuts.centroid_max_sigma if cuts.centroid_max_sigma is not None else np.inf
        max_arcsec = cuts.centroid_max_arcsec if cuts.centroid_max_arcsec is not None else np.inf
        for c_off in cuts.centroid_columns:
            c_err = c_off + "_err"
            cent_ok &= ~np.array([
                bool(eb_guards.dv_centroid_flag(o, e, max_sigma=max_sigma, max_arcsec=max_arcsec))
                for o, e in zip(col(c_off).to_numpy(), col(c_err).to_numpy())
            ], dtype=bool)
    t["centroid"] = cent_ok

    if cuts.weak_secondary:
        t["weak_secondary"] = ~np.array([
            bool(eb_guards.weak_secondary_flag(d, w, r))
            for d, w, r in zip(dep.to_numpy(), col("wst_depth").to_numpy(), col("wst_robstat").to_numpy())
        ], dtype=bool)
    else:
        t["weak_secondary"] = True

    imp = col("tce_impact")
    t["impact"] = ~(imp.notna() & (imp >= 0)) | hi(imp, cuts.max_impact, strict=True)
    fap = col("boot_fap")
    t["boot_fap"] = ~(fap.notna() & (fap >= 0)) | hi(fap, cuts.max_boot_fap, strict=True)
    alb = col("tce_albedo_stat")
    t["albedo"] = ~(alb.notna() & (alb > -900) & (alb != -1)) | hi(alb, cuts.max_albedo_stat, strict=True)
    ratio = duration_ratios(sub)
    t["duration_ratio"] = ratio.isna() | (lo(ratio, cuts.min_duration_ratio) & hi(ratio, cuts.max_duration_ratio))
    return t.astype(bool)


def duration_ratios(sub: pd.DataFrame) -> pd.Series:
    """Duration over the central-transit duration of the host, per TCE (NaN if no host radius)."""
    if not {"tce_duration_hr", "tce_period", "tce_sradius"} <= set(sub.columns):
        return pd.Series(np.nan, index=sub.index)
    t_max = eb_guards.central_transit_duration_hr(sub["tce_period"].to_numpy(dtype=float),
                                                  sub["tce_sradius"].to_numpy(dtype=float))
    dur = sub["tce_duration_hr"].to_numpy(dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = np.where(np.isfinite(t_max) & (t_max > 0) & (dur > 0), dur / t_max, np.nan)
    return pd.Series(ratio, index=sub.index)


def signal_ids(tces: pd.DataFrame, period_tol: float = 0.01) -> np.ndarray:
    """Number the signals: TCEs of one star whose periods chain within ``period_tol``."""
    tic, per = tces["tic"].to_numpy(), tces["tce_period"].to_numpy(dtype=float)
    order = np.lexsort((per, tic))
    t_s, p_s = tic[order], per[order]
    new = np.ones(len(tces), dtype=bool)
    if len(tces) > 1:
        new[1:] = (t_s[1:] != t_s[:-1]) | ~(p_s[1:] / p_s[:-1] - 1.0 <= period_tol)
    ids = np.empty(len(tces), dtype=np.int64)
    ids[order] = np.cumsum(new) - 1
    return ids


def _measured(tces: pd.DataFrame, name: str, cuts: CatalogCuts) -> np.ndarray:
    """Rows where the quantity behind a cut was actually measured by SPOC."""
    def fin(col: str) -> np.ndarray:
        return np.isfinite(tces[col].to_numpy(dtype=float)) if col in tces.columns else np.zeros(len(tces), bool)

    if name == "centroid":
        out = np.zeros(len(tces), dtype=bool)
        for c in cuts.centroid_columns:
            out |= fin(c) & (tces[c].to_numpy(dtype=float) >= 0)
        return out
    if name == "impact":
        return fin("tce_impact") & (tces["tce_impact"].to_numpy(dtype=float) >= 0)
    if name == "weak_secondary":
        return fin("wst_depth") & fin("wst_robstat") & (tces["tce_depth_ppm"].to_numpy(dtype=float) > 0)
    if name == "odd_even":
        return fin("tce_oedp_stat") & (tces["tce_oedp_stat"].to_numpy(dtype=float) > -900)
    if name == "albedo":
        alb = tces["tce_albedo_stat"].to_numpy(dtype=float) if "tce_albedo_stat" in tces.columns else np.full(len(tces), np.nan)
        return np.isfinite(alb) & (alb > -900) & (alb != -1)
    if name == "duration_ratio":
        return duration_ratios(tces).notna().to_numpy()
    raise ValueError(f"cut '{name}' cannot be voted on")


def evaluate(tces: pd.DataFrame, cuts: CatalogCuts = DEFAULT_CUTS) -> pd.DataFrame:
    """:func:`cut_table`, with ``cuts.vote_cuts`` decided per signal by majority vote.

    ``tces`` must hold every TCE of the stars of interest from every table loaded (hunted
    or context, TOI or not, planet-like or not): the vote counts them all.  A signal
    fails a voted cut when more than ``vote_max_fail_frac`` of its TCEs with a
    measurement fail it.
    """
    t = cut_table(tces, cuts)
    if not cuts.vote_cuts or tces.empty:
        return t
    ids = signal_ids(tces)
    n_groups = int(ids.max()) + 1
    for name in cuts.vote_cuts:
        meas = _measured(tces, name, cuts)
        fail = meas & ~t[name].to_numpy()
        n_meas = np.bincount(ids, weights=meas, minlength=n_groups)
        n_fail = np.bincount(ids, weights=fail, minlength=n_groups)
        frac = np.divide(n_fail, n_meas, out=np.zeros(n_groups), where=n_meas > 0)
        t[name] = (frac <= cuts.vote_max_fail_frac)[ids]
    return t
