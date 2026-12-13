#!/usr/bin/env python3
"""Can the pixel test tell a star from its neighbours?  An injection test on the star's own pixels.

"ON-TARGET" from the hunter's difference-image test says the dip was found at the star.
It does not say how often a dip on the star next to it would have been given the same
verdict: that depends on how deep the dip is, how many transits there are and how far
away the neighbour sits, and it is different for every candidate.  This tool measures it.

A box-shaped dip with the candidate's depth is taken out of the star's own pixel data at
a place of choice -- the star itself, or a Gaia neighbour bright enough to make the dip --
at times when the real light curve is flat, and the hunter's own pixel test
(compute_tpf_diff, with the same sectors and the same rules) is run on the result.  One
run with nothing injected at each of those times shows what the test says about noise.

    python3 tools/pixel_injection_test.py TIC PERIOD_D T0_BTJD DURATION_HR DEPTH_PPM [--ffi]

Read the result as rates, per place of injection:

* nothing injected, verdict other than INCONCLUSIVE: the test invents a source;
* at the star, ON-TARGET: the share of real planets of this depth that the test can pass;
* at a neighbour, ON-TARGET: the share of eclipsing neighbours it would pass.  This is
  the number that says what an ON-TARGET verdict for this star is worth.

The injected image is the star's own median image moved to the place of injection, so the
test knows nothing the data do not.  Times: other phases of the candidate's period where
the real transit is outside both the fake transit and its baseline, then nearby periods.
"""
from __future__ import annotations

import argparse
import functools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import shift as nd_shift

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "swarm_tess_planets" / "wave3_multisector_tce"))

from discovery_pipeline.common import eb_guards  # noqa: E402

PSF_RADIUS_PX = 2.5        # the star's image is taken from the pixels this close to it
BASELINE_REACH = 3.0       # durations from mid-transit that the hunter's baseline reaches
NEARBY_PERIODS = (0.953, 1.047, 0.907, 1.093, 0.861, 1.139, 0.815, 1.185,
                  0.977, 1.023, 0.930, 1.070, 0.884, 1.116, 0.838, 1.162)
TESS_MID_YEAR = 2022.5     # epoch at which neighbours are placed relative to the star
VERDICTS = ("ON-TARGET", "INCONCLUSIVE", "NEB")


def star_image(cube: np.ndarray, row: float, col: float, radius: float = PSF_RADIUS_PX) -> np.ndarray:
    """Median image of the pixels within ``radius`` of (row, col), sky level removed; 0 elsewhere."""
    med = np.nanmedian(np.asarray(cube, dtype=float), axis=0)
    img = np.clip(np.nan_to_num(med - np.nanpercentile(med, 20)), 0.0, None)
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    img[np.hypot(yy - row, xx - col) > radius] = 0.0
    return img


def inject_dip(cube, t, wcs, ra_star, dec_star, east, north, period, t0, dur_d, depth_ppm):
    """``cube`` with a dip of ``depth_ppm`` of the star's light, ``east``/``north`` arcsec from it.

    The light that goes missing has the shape of the star's own image, moved to that place;
    it is missing in every frame within half a duration of a mid-transit time.
    """
    ra2 = ra_star + east / 3600.0 / np.cos(np.radians(dec_star))
    dec2 = dec_star + north / 3600.0
    (col_s, row_s), (col_i, row_i) = wcs.all_world2pix([[ra_star, dec_star], [ra2, dec2]], 0)
    lost = depth_ppm * 1e-6 * nd_shift(star_image(cube, row_s, col_s), (row_i - row_s, col_i - col_s),
                                       order=1, mode="constant", cval=0.0)
    t = np.asarray(t, dtype=float)
    dt = ((t - t0 + 0.5 * period) % period) - 0.5 * period
    out = np.array(cube, dtype=float, copy=True)
    out[np.abs(dt) <= 0.5 * dur_d] -= lost
    return out


def trial_ephemerides(period: float, t0: float, dur_d: float, n: int) -> list[tuple[float, float]]:
    """Up to ``n`` (period, t0) pairs at which to look for a dip that is not there.

    First the candidate's own period at phases where the real transit is clear of the fake
    one and of its baseline; when those do not make ``n``, periods a few per cent away,
    where the real transits fall on every phase alike and cancel.  Mid-transit times of two
    trials with one period are at least two durations apart, around the end of the orbit
    as well, so no frame is in transit for both.

    When all of those are used up a second set follows, one duration away from the first.
    Still no frame is in transit for two trials (in-transit frames reach 0.45 durations
    from a mid-time), but neighbours share more of their baselines, so the trials of a long
    list are less independent than those of a short one.  Fewer than ``n`` come back when
    the orbit has no room for more.
    """
    out: list[tuple[float, float]] = []
    guard = (BASELINE_REACH + 1.0) * dur_d / period
    step = 2.0 * dur_d / period
    for shift in (0.0, 0.5):                  # the second set sits half a step from the first
        if guard < 0.5:
            phases = np.arange(guard + shift * step, 1.0 - guard + 1e-9, step)
            need = n - len(out)
            if len(phases) > need:
                phases = phases[np.round(np.linspace(0, len(phases) - 1, need)).astype(int)]
            out += [(period, t0 + ph * period) for ph in phases]
        for factor in NEARBY_PERIODS:
            if len(out) >= n:
                break
            p2 = period * factor
            if (2 * BASELINE_REACH + 1.0) * dur_d >= p2:
                continue        # the baseline would not fit between two transits
            step2 = 2.0 * dur_d / p2
            whole = int(np.floor(1.0 / step2 + 1e-9))       # steps that fit in one orbit
            out += [(p2, t0 + (i + shift) * step2 * p2) for i in range(whole)]
        if len(out) >= n:
            break
    return out[:n]


class Injector:
    """Hands the hunter pixel data with a dip put in on the way (None: data as they are)."""

    def __init__(self, m, gaia_df, ra, dec, dur_d, depth_ppm):
        self.gaia_df, self.ra, self.dec, self.dur_d, self.depth_ppm = gaia_df, ra, dec, dur_d, depth_ppm
        self.spec = None    # (east, north, period, t0) of the dip to put in
        self._tpf = functools.lru_cache(maxsize=16)(m._read_tpf)
        self._cutout = functools.lru_cache(maxsize=16)(m._read_ffi_cutout)

    def _with_dip(self, t, cube, wcs):
        if self.spec is None:
            return cube
        east, north, period, t0 = self.spec
        now, label = eb_guards.gaia_at_epoch(self.gaia_df, self.ra, self.dec, eb_guards.btjd_to_year(float(np.nanmedian(t))))
        ra_s, dec_s = (float(now.loc[label, "ra"]), float(now.loc[label, "dec"])) if label is not None else (self.ra, self.dec)
        return inject_dip(cube, t, wcs, ra_s, dec_s, east, north, period, t0, self.dur_d, self.depth_ppm)

    def read_tpf(self, sess, uri):
        t, cube, aperture, wcs = self._tpf(sess, uri)
        return t, self._with_dip(t, cube, wcs), aperture, wcs

    def read_cutout(self, sess, ra, dec, sector, *args, **kwargs):
        t, cube, wcs = self._cutout(sess, ra, dec, sector, *args, **kwargs)
        return t, self._with_dip(t, cube, wcs), wcs


def neighbours_to_try(gaia_df: pd.DataFrame, ra: float, dec: float, gmag: float, depth_ppm: float,
                      radius: float, limit: int) -> pd.DataFrame:
    """Gaia stars within ``radius`` arcsec that are bright enough to make the dip, nearest first."""
    nb = eb_guards.viable_neighbours(gaia_df, ra, dec, gmag, depth_ppm)
    nb["east"] = (nb["ra"] - ra) * np.cos(np.radians(dec)) * 3600.0
    nb["north"] = (nb["dec"] - dec) * 3600.0
    nb = nb.rename(columns={"_sep_tgt": "sep"})
    return nb[nb["sep"] <= radius].sort_values("sep").head(limit)


def summarise(res: pd.DataFrame, real_offset_arcsec: float = np.nan) -> pd.DataFrame:
    """One row per place of injection: verdict counts and how far the dip was found from it."""
    rows = []
    for place, grp in res.groupby("place", sort=False):
        row = {"place": place, "trials": len(grp)}
        row.update({v: int((grp["flag"] == v).sum()) for v in VERDICTS})
        row["other"] = len(grp) - sum(row[v] for v in VERDICTS)
        row["ON-TARGET, no warning"] = int(((grp["flag"] == "ON-TARGET") & (grp["warning"].fillna("") == "")).sum())
        if place != "nothing":
            row["median_miss_arcsec"] = float(np.nanmedian(grp["miss_arcsec"]))
        if np.isfinite(real_offset_arcsec):
            row["on_target_as_close_as_real"] = int(((grp["flag"] == "ON-TARGET")
                                                     & (grp["offset_arcsec"] <= real_offset_arcsec)).sum())
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("tic", type=int)
    ap.add_argument("period_d", type=float)
    ap.add_argument("t0_btjd", type=float)
    ap.add_argument("duration_hr", type=float)
    ap.add_argument("depth_ppm", type=float)
    ap.add_argument("--ffi", action="store_true", help="add full-frame-image cutouts, as the hunter does with --ffi-pixels")
    ap.add_argument("--trials", type=int, default=30, help="times at which each dip is injected (default 30)")
    ap.add_argument("--radius", type=float, default=42.0, help="neighbours this close are tried, arcsec (default 42)")
    ap.add_argument("--max-neighbours", type=int, default=2)
    ap.add_argument("--sector", type=int, default=None, help="2-min sector to start from (default: the latest)")
    ap.add_argument("--out", default=None, help="CSV of every run")
    args = ap.parse_args()

    import multisector_tce_rescue as m
    sess = m.requests.Session()
    sectors, ra, dec, status = m.query_mast_spoc_sectors(sess, args.tic)
    if status != "OK" or not sectors:
        print(f"No 2-min pixel data to start from (sector lookup: {status}).")
        return 1
    gaia = m.query_gaia_dr3(sess, ra, dec)
    gaia_df, gmag = gaia[5], gaia[2]
    by_sector = dict(sectors)
    start = args.sector if args.sector is not None else max(by_sector)
    cand = {"tic": args.tic, "period_d": args.period_d, "epoch_btjd": args.t0_btjd, "duration_hr": args.duration_hr,
            "ra": ra, "dec": dec, "_gaia_df": gaia_df, "gaia_gmag": gmag, "pdc_depth_ppm": args.depth_ppm,
            "_spoc_sectors": sectors}
    if args.ffi:
        m.USE_FFI_PIXELS = True
        cand["_ffi_sectors"] = sorted(s for s in m.query_mast_ffi_sectors(sess, args.tic) if s not in by_sector)
    inj = Injector(m, gaia_df, ra, dec, args.duration_hr / 24.0, args.depth_ppm)
    m._read_tpf, m._read_ffi_cutout = inj.read_tpf, inj.read_cutout

    def run(place, east, north, period, t0):
        inj.spec = None if east is None else (east, north, period, t0)
        res = m.compute_tpf_diff(sess, by_sector[start], dict(cand, period_d=period, epoch_btjd=t0))
        e, n = res.get("cent_east_arcsec", np.nan), res.get("cent_north_arcsec", np.nan)
        return {"place": place, "period_d": period, "t0_btjd": t0, "flag": res.get("flag"),
                "peak_snr": res.get("peak_snr"), "offset_arcsec": res.get("offset_arcsec"),
                "offset_sigma": res.get("offset_sigma"), "err_px": res.get("offset_err_px"),
                "cent_east_arcsec": e, "cent_north_arcsec": n,
                "miss_arcsec": np.nan if east is None else float(np.hypot(e - east, n - north)),
                "method": res.get("centroid_method"), "host": res.get("host_flag"),
                "neighbour_sigma": res.get("neighbour_sigma"), "warning": m.neighbour_warning(res)}

    real = run("real signal", None, None, args.period_d, args.t0_btjd)
    print(f"TIC {args.tic}: real signal -> {real['flag']} (peak S/N {real['peak_snr']:.2f}, "
          f"{real['offset_arcsec']:.1f}\" from the star, {real['method']})")
    # Neighbours are placed relative to the star with every position moved to one epoch.
    now, label = eb_guards.gaia_at_epoch(gaia_df, ra, dec, TESS_MID_YEAR)
    ra_s, dec_s = (float(now.loc[label, "ra"]), float(now.loc[label, "dec"])) if label is not None else (ra, dec)
    nbs = neighbours_to_try(now if label is not None else gaia_df, ra_s, dec_s, gmag, args.depth_ppm,
                            args.radius, args.max_neighbours)
    places = [("nothing", None, None), ("the star", 0.0, 0.0)]
    places += [(f"neighbour {r.sep:.1f}\" (G {r.phot_g_mean_mag:.1f})", float(r.east), float(r.north))
               for r in nbs.itertuples()]
    trials = trial_ephemerides(args.period_d, args.t0_btjd, args.duration_hr / 24.0, args.trials)
    print(f"{len(trials)} trial times x {len(places)} places; dip {args.depth_ppm:.0f} ppm, {args.duration_hr:.2f} h")
    rows = []
    for i, (period, t0) in enumerate(trials):
        rows += [run(place, east, north, period, t0) for place, east, north in places]
        if (i + 1) % 5 == 0:
            print(f"  {i + 1}/{len(trials)} trial times done", flush=True)
    res = pd.DataFrame(rows)
    if args.out:
        pd.concat([pd.DataFrame([real]), res]).to_csv(args.out, index=False)
    summary = summarise(res, real["offset_arcsec"])
    print()
    print(summary.to_string(index=False, float_format=lambda v: f"{v:.1f}"))
    print("\nAt a neighbour, ON-TARGET is a false pass.  'ON-TARGET, no warning' leaves out the passes that carry")
    print("NEIGHBOUR_NOT_EXCLUDED (a neighbour within 3 errors of where the dip was found); 'on_target_as_close_as_real'")
    print(f"counts the passes that put the dip as close to the star as the real one is ({real['offset_arcsec']:.1f}\").")
    print(f"Real signal: {real['warning'] or 'no warning'}"
          + (f"; nearest neighbour that could make the dip is {real['neighbour_sigma']:.1f} errors from it" if np.isfinite(real["neighbour_sigma"] or np.nan) else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
