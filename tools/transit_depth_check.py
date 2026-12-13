#!/usr/bin/env python3
"""Per-transit depths of one signal, with errors measured on the star's own light curve.

For a candidate (TIC, period, epoch, duration) this downloads every SPOC 2-minute, TESS-SPOC
and QLP light curve the hunter would use, detrends each sector the way the hunter does, and
prints the depth of every transit next to the scatter of the same measurement at epochs
without a transit (``lc_detrend.null_depths``).  It answers what a folded light curve cannot:
is the dip there every time, is it the same depth every time, and do odd and even transits
agree.

    python tools/transit_depth_check.py 322705950 10.866540 2400.80124 2.78
    python tools/transit_depth_check.py 198241258 0.7753195 3453.11133 2.68 --scan-period

``--scan-period`` answers a fourth question for a signal found in one or two sectors of
many: is it in the other sectors as well?  A planet does not switch off, but a period
known from two sectors predicts transits hours wrong a few years away, so the depth is
measured for every period that the given one cannot be told from (``period_scan``).

After the per-sector depths it names every sector that lacks the dip
(``sectors_without_dip``); read that line before the mean.

``measure_sector``, ``summarise``, ``sectors_without_dip`` and ``period_scan`` work on arrays
and need no network.
"""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
from discovery_pipeline.common import lc_detrend  # noqa: E402

MIN_NULL_EPOCHS = 8


def sector_error(t, f, period_d, t0, dur_d, pts_per_day):
    """Error of one transit's depth in this sector: ``(sigma, where it comes from, null depths)``.

    The robust scatter of the depths at epochs without a transit; with fewer than
    ``MIN_NULL_EPOCHS`` of those, the white-noise value of the detrended light curve.
    """
    null = lc_detrend.null_depths(t, f, period_d, t0, dur_d, pts_per_day)
    sigma = lc_detrend.robust_sigma(null)
    if len(null) >= MIN_NULL_EPOCHS and np.isfinite(sigma) and sigma > 0:
        return float(sigma), "null epochs", null
    flat = lc_detrend.detrend_transit_masked(t, f, period_d, t0, dur_d, pts_per_day)
    quiet = ~lc_detrend.transit_mask(t, period_d, t0, dur_d)
    scatter = lc_detrend.robust_sigma(flat[quiet])
    n_in = max(1.0, 2 * lc_detrend.BOX_IN * dur_d * pts_per_day)
    return float(scatter / np.sqrt(n_in)), "white noise", null


def measure_sector(t, f, period_d, t0, dur_d, pts_per_day, sector=0):
    """Depth of every transit in one sector and the error of such a depth.

    The error is the robust scatter of the depths at fake epochs (``null_depths``); with
    fewer than ``MIN_NULL_EPOCHS`` of those it falls back to the white-noise value and the
    row says so.  Returns a list of dicts, one per covered transit.
    """
    t = np.asarray(t, dtype=float)
    cycles, mids, depths = lc_detrend.transit_depths(t, f, period_d, t0, dur_d, pts_per_day)
    if not len(cycles):
        return []
    sigma, source, null = sector_error(t, f, period_d, t0, dur_d, pts_per_day)
    rows = []
    for c, tc, d in zip(cycles, mids, depths):
        deeper = float(np.mean(null >= d)) if len(null) >= MIN_NULL_EPOCHS else float("nan")
        rows.append({"sector": int(sector), "cycle": int(c), "mid_btjd": float(tc), "depth_ppm": 1e6 * float(d),
                     "err_ppm": 1e6 * float(sigma), "err_from": source, "n_null": int(len(null)),
                     "null_frac_as_deep": deeper})
    return rows


def _weighted(depth, err):
    w = 1.0 / err ** 2
    return float(np.sum(w * depth) / np.sum(w)), float(1.0 / np.sqrt(np.sum(w)))


def summarise(rows):
    """Weighted mean depth, its significance, the scatter between transits and odd against even."""
    if not rows:
        return {"n_transits": 0}
    depth = np.array([r["depth_ppm"] for r in rows])
    err = np.array([r["err_ppm"] for r in rows])
    cyc = np.array([r["cycle"] for r in rows])
    mean, mean_err = _weighted(depth, err)
    out = {"n_transits": int(len(rows)), "mean_depth_ppm": mean, "mean_err_ppm": mean_err, "snr": mean / mean_err,
           "chi2": float(np.sum(((depth - mean) / err) ** 2)), "dof": int(len(rows) - 1),
           "n_seen_2sigma": int(np.sum(depth / err > 2.0)),
           "n_missing_3sigma": int(np.sum((mean - depth) / err > 3.0))}
    odd, even = cyc % 2 != 0, cyc % 2 == 0
    if odd.sum() and even.sum():
        mo, eo = _weighted(depth[odd], err[odd])
        me, ee = _weighted(depth[even], err[even])
        out.update({"odd_ppm": mo, "odd_err_ppm": eo, "n_odd": int(odd.sum()), "even_ppm": me, "even_err_ppm": ee,
                    "n_even": int(even.sum()), "odd_even_sigma": abs(mo - me) / float(np.hypot(eo, ee))})
    return out


def sector_means(rows):
    """Weighted depth per sector: [(sector, depth_ppm, err_ppm, n_transits)]."""
    out = []
    for sec in sorted({r["sector"] for r in rows}):
        sel = [r for r in rows if r["sector"] == sec]
        mean, err = _weighted(np.array([r["depth_ppm"] for r in sel]), np.array([r["err_ppm"] for r in sel]))
        out.append((sec, mean, err, len(sel)))
    return out


def sectors_without_dip(rows, min_sigma=3.0):
    """Sectors that do not show the signal: [(sector, depth_ppm, err_ppm, shortfall_sigma)].

    A sector is listed when its depth falls ``min_sigma`` of its own error short of half the
    weighted depth of all the other sectors.  The sector itself is left out of that
    reference, and half the depth is asked for, so that noise or a modest change of depth
    does not list it.  The mean over all transits cannot show this: quiet sectors with the
    dip outweigh noisy ones without it (TIC 143705205, 2026-12-13: 314 +- 18 ppm over 77
    transits, and no dip in two of its five sectors).
    """
    out = []
    for sec, mean, err, _n in sector_means(rows):
        rest = [r for r in rows if r["sector"] != sec]
        if not rest or not (np.isfinite(err) and err > 0):
            continue
        ref, _ = _weighted(np.array([r["depth_ppm"] for r in rest]), np.array([r["err_ppm"] for r in rest]))
        short = (0.5 * ref - mean) / err
        if ref > 0 and short >= min_sigma:
            out.append((sec, float(mean), float(err), float(short)))
    return out


SCAN_MAX_SHIFT = 1.5   # trial periods move the far-end prediction by up to this many durations
SCAN_STEP = 0.1        # ... in steps of this many durations


def period_scan(sectors, period_d, t0, dur_d, max_shift=SCAN_MAX_SHIFT, step=SCAN_STEP):
    """Mean depth over all sectors for trial periods around ``period_d``, the transit at ``t0`` held fixed.

    A period measured in one or two sectors is off by minutes per hundred orbits.  Years
    away the predicted transits miss the real ones and a real signal measures as nothing.
    The scan covers every period whose prediction, at the end of the data farthest from
    ``t0``, stays within ``max_shift`` transit durations of the given one.  A signal that is
    there in every sector shows its full depth at one of them; one that is confined to the
    sectors it was found in stays shallow at all of them.

    ``sectors`` is a list of ``(t, flux, pts_per_day)``.  Each sector's error is measured
    once, at the given ephemeris.  Returns one dict per trial period, in order of period:
    ``period_d``, ``far_shift_d`` (change of the prediction at the far end),
    ``mean_depth_ppm``, ``mean_err_ppm``, ``snr`` and ``n_transits``.  The best of many
    trials is biased high by about one standard error; read it against the depth in the
    discovery sectors, not as a detection of its own.
    """
    sectors = [(np.asarray(t, dtype=float), np.asarray(f, dtype=float), ppd) for t, f, ppd in sectors]
    sigmas = [sector_error(t, f, period_d, t0, dur_d, ppd)[0] for t, f, ppd in sectors]
    keep = [i for i, sg in enumerate(sigmas) if np.isfinite(sg) and sg > 0]
    if not keep:
        return []
    far_cycles = max(max(abs(sectors[i][0].max() - t0), abs(sectors[i][0].min() - t0)) for i in keep) / period_d
    if far_cycles < 1.0:
        shifts = np.array([0.0])
    else:
        n = int(round(max_shift / step))
        shifts = step * dur_d * np.arange(-n, n + 1)
    out = []
    for shift in shifts:
        trial = period_d + (shift / far_cycles if far_cycles >= 1.0 else 0.0)
        depths, errs = [], []
        for i in keep:
            t, f, ppd = sectors[i]
            d = lc_detrend.transit_depths(t, f, trial, t0, dur_d, ppd)[2]
            depths += list(d)
            errs += [sigmas[i]] * len(d)
        if not depths:
            continue
        mean, err = _weighted(np.array(depths), np.array(errs))
        out.append({"period_d": float(trial), "far_shift_d": float(shift), "mean_depth_ppm": 1e6 * mean,
                    "mean_err_ppm": 1e6 * err, "snr": mean / err, "n_transits": len(depths)})
    return out


def download_sectors(tic):
    """[(sector, kind, cadence_s, t, flux)] for every light curve the hunter would use."""
    os.environ.setdefault("W3_MSTCE_OUT_DIR", tempfile.mkdtemp(prefix="transit_depth_check_"))
    sys.path.insert(0, str(REPO_ROOT / "swarm_tess_planets" / "wave3_multisector_tce"))
    import multisector_tce_rescue as m

    sess = m.make_session()
    two_min, _, _, status = m.query_mast_spoc_sectors(sess, tic)
    if status != "OK":
        raise RuntimeError(f"MAST did not answer for TIC {tic}: {status}")
    ffi = m.query_mast_ffi_sectors(sess, tic)
    have = dict(two_min)
    todo = [(s, u, "SPOC") for s, u in two_min] + [(s, v[0], v[1]) for s, v in sorted(ffi.items()) if s not in have]
    out = []
    for sec, uri, kind in sorted(todo):
        try:
            lc = m._read_lc(sess, uri, kind)
        except Exception as exc:  # one sector missing must not hide the others, but must be visible
            print(f"  S{sec} {kind}: download failed ({str(exc)[:60]})")
            continue
        t, flux, q = lc["t"], lc["pdc"], lc["q"]
        good = np.isfinite(t) & np.isfinite(flux) & (q == 0) & (flux > 0)
        if good.sum() >= 500:
            out.append((int(sec), kind, float(lc["cadence_s"]), t[good], flux[good]))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("tic", type=int)
    ap.add_argument("period_d", type=float)
    ap.add_argument("t0_btjd", type=float)
    ap.add_argument("duration_hr", type=float)
    ap.add_argument("--csv", help="write the per-transit table here")
    ap.add_argument("--scan-period", action="store_true",
                    help="also measure the all-sector depth at every period the given one cannot be told from")
    ap.add_argument("--scan-shift-hours", type=float, default=None,
                    help="how far the scan may move the prediction at the far end of the data "
                         f"(default: {SCAN_MAX_SHIFT} transit durations; widen it for a period known from one sector)")
    args = ap.parse_args(argv)
    dur_d = args.duration_hr / 24.0
    rows = []
    downloaded = download_sectors(args.tic)
    for sec, kind, cadence_s, t, flux in downloaded:
        got = measure_sector(t, flux, args.period_d, args.t0_btjd, dur_d, 86400.0 / max(cadence_s, 1.0), sector=sec)
        for r in got:
            r.update({"kind": kind, "cadence_s": cadence_s})
        rows += got
    if not rows:
        print("no transit covered by any light curve")
        return 1
    print("sector kind       cycle   mid (BTJD)  depth ppm   err ppm  depth/err  null epochs as deep  (error from)")
    for r in rows:
        frac = "      -" if not np.isfinite(r["null_frac_as_deep"]) else f"{r['null_frac_as_deep']:7.3f}"
        print(f"S{r['sector']:<4d}  {r['kind']:9s} {r['cycle']:6d} {r['mid_btjd']:11.3f} {r['depth_ppm']:10.0f} {r['err_ppm']:9.0f} "
              f"{r['depth_ppm'] / r['err_ppm']:9.1f}  {frac}  of {r['n_null']:<4d}      ({r['err_from']})")
    s = summarise(rows)
    print(f"\n{s['n_transits']} transits: mean depth {s['mean_depth_ppm']:.0f} +- {s['mean_err_ppm']:.0f} ppm ({s['snr']:.1f} sigma); "
          f"chi2 = {s['chi2']:.1f} for {s['dof']} dof; seen at > 2 sigma: {s['n_seen_2sigma']}; "
          f"more than 3 sigma shallower than the mean: {s['n_missing_3sigma']}")
    if "odd_ppm" in s:
        print(f"odd {s['odd_ppm']:.0f} +- {s['odd_err_ppm']:.0f} ppm ({s['n_odd']}), even {s['even_ppm']:.0f} +- {s['even_err_ppm']:.0f} ppm "
              f"({s['n_even']}): {s['odd_even_sigma']:.1f} sigma apart")
    means = sector_means(rows)
    for sec, mean, err, n in means:
        print(f"  S{sec}: {mean:.0f} +- {err:.0f} ppm from {n} transit(s)")
    gone = sectors_without_dip(rows)
    if gone:
        print("sectors WITHOUT the dip (3 sigma or more short of half the depth of the other sectors): "
              + ", ".join(f"S{sec} ({mean:.0f} +- {err:.0f} ppm)" for sec, mean, err, _ in gone))
    elif len(means) > 1:
        print("no sector is 3 sigma short of half the depth of the other sectors")
    if args.scan_period:
        max_shift = SCAN_MAX_SHIFT if args.scan_shift_hours is None else args.scan_shift_hours / args.duration_hr
        scan = period_scan([(t, flux, 86400.0 / max(cadence_s, 1.0)) for _, _, cadence_s, t, flux in downloaded],
                           args.period_d, args.t0_btjd, dur_d, max_shift=max_shift)
        if scan:
            best = max(scan, key=lambda r: r["snr"])
            given = min(scan, key=lambda r: abs(r["far_shift_d"]))
            print(f"\nperiod scan, {len(scan)} trial periods, transit at BTJD {args.t0_btjd:.4f} held fixed:")
            for name, r in (("given", given), ("best ", best)):
                print(f"  {name} P = {r['period_d']:.7f} d (prediction at the far end moved by {24 * r['far_shift_d']:+.2f} h): "
                      f"{r['mean_depth_ppm']:.0f} +- {r['mean_err_ppm']:.0f} ppm ({r['snr']:.1f} sigma) from {r['n_transits']} transits")
    if args.csv:
        import pandas as pd

        pd.DataFrame(rows).to_csv(args.csv, index=False)
        print("wrote", args.csv)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
