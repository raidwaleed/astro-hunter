#!/usr/bin/env python3
"""Run the hunter's pixel-level centroid test on stars with known answers.

Takes the per-star CSV of ``tools/benchmark_lightcurve_stage.py`` and, for every star that
passed the Gaia and light-curve stages (confirmed planets and TFOPWG false positives), runs
``compute_tpf_diff`` of ``swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py``
twice: on the best sector alone, and the way the hunter runs it, with the star's other
2-minute sectors on hand.  It prints how many planets and false positives each way calls
ON-TARGET, INCONCLUSIVE and NEB, lists every star called NEB, and writes all measurements
to a CSV.

How to read it: a confirmed planet called NEB is an error of the test.  A false positive
called ON-TARGET is not: most false positives that get this far are binaries on the target
itself or blends inside the same TESS pixel, which a 21-arcsecond pixel cannot separate.

    python tools/benchmark_pixel_centroid.py <cache>/lightcurve_stage_benchmark.csv
    python tools/benchmark_pixel_centroid.py <cache>/lightcurve_stage_benchmark.csv --ffi

With ``--ffi`` a third run adds full-frame-image cutouts of the sectors without 2-minute
data, the way the hunter does with ``--ffi-pixels``, and the verdicts that the cutouts
changed are listed.  A cutout of a 200-second sector is about 40 MB: keep ``--workers`` low.

Needs network access (MAST, ESA Gaia archive); about 6 minutes for 156 stars.  Results of
2026-12-13 (115 planets, 41 false positives) are in VETTING_ROADMAP.md section 4.4.
"""

from __future__ import annotations

import argparse
import functools
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "swarm_tess_planets" / "wave3_multisector_tce"))

VERDICTS = ("ON-TARGET", "INCONCLUSIVE", "NEB")
RUNS = (("single", "best sector only"), ("all", "all 2-min sectors"))
FFI_RUN = ("ffi", "2-min sectors + FFI cutouts")


def judge(m, sess, row: pd.Series, ffi: bool = False) -> dict:
    """The centroid runs for one star.  A failure is recorded, never turned into a verdict."""
    out = {"tic": int(row["tic"]), "label": row["label"], "period_d": row["period_d"],
           "depth_ppm": row["pdc_depth_ppm"], "tmag": row["tmag"]}
    try:
        sectors, _, _, status = m.query_mast_spoc_sectors(sess, int(row["tic"]))
        if status != "OK":
            raise RuntimeError(f"sector lookup: {status}")
        gaia = m.query_gaia_dr3(sess, row["ra"], row["dec"])
        cand = {"tic": int(row["tic"]), "period_d": row["period_d"], "epoch_btjd": row["epoch_btjd"],
                "duration_hr": row["duration_hr"], "ra": row["ra"], "dec": row["dec"],
                "_gaia_df": gaia[5], "gaia_gmag": gaia[2], "pdc_depth_ppm": row["pdc_depth_ppm"]}
        runs = [("single", {}), ("all", {"_spoc_sectors": sectors})]
        if ffi:
            two_min = {sec for sec, _ in sectors}
            cutouts = sorted(sec for sec in m.query_mast_ffi_sectors(sess, int(row["tic"])) if sec not in two_min)
            runs.append(("ffi", {"_spoc_sectors": sectors, "_ffi_sectors": cutouts}))
            out["n_ffi_sectors"] = len(cutouts)
        for tag, extra in runs:
            res = m.compute_tpf_diff(sess, row["best_lc_uri"], dict(cand, **extra))
            out.update({f"{tag}_flag": res.get("flag"), f"{tag}_offset_px": res.get("offset_px"),
                        f"{tag}_offset_sigma": res.get("offset_sigma"), f"{tag}_err_px": res.get("offset_err_px"),
                        f"{tag}_peak_snr": res.get("peak_snr"), f"{tag}_method": res.get("centroid_method"),
                        f"{tag}_host": res.get("host_flag")})
        out["n_2min_sectors"] = len(sectors)
    except Exception as exc:
        out["error"] = f"{type(exc).__name__}: {str(exc)[:80]}"
    return out


def summarise(res: pd.DataFrame, runs: tuple = RUNS) -> pd.DataFrame:
    """Verdict counts per label and run.  A star without a verdict is counted as ``NO_RESULT``."""
    rows = []
    for label in sorted(res["label"].dropna().unique()):
        part = res[res["label"] == label]
        for tag, name in runs:
            col = f"{tag}_flag"
            flags = part[col] if col in part else pd.Series([None] * len(part), index=part.index)
            flags = flags.where(flags.isin(VERDICTS), "NO_RESULT")
            counts = flags.value_counts()
            rows.append({"label": label, "run": name, "stars": len(part),
                         **{v: int(counts.get(v, 0)) for v in VERDICTS + ("NO_RESULT",)}})
    return pd.DataFrame(rows)


def verdict_changes(res: pd.DataFrame, before: str = "all", after: str = "ffi") -> pd.DataFrame:
    """Stars whose verdict differs between two runs, one row each; a missing verdict is ``NO_RESULT``."""
    a = res[f"{before}_flag"].where(res[f"{before}_flag"].isin(VERDICTS), "NO_RESULT")
    b = res[f"{after}_flag"].where(res[f"{after}_flag"].isin(VERDICTS), "NO_RESULT")
    changed = res[a != b].copy()
    changed["change"] = a[a != b] + " -> " + b[a != b]
    return changed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("benchmark_csv", type=Path, help="Per-star CSV written by benchmark_lightcurve_stage.py")
    ap.add_argument("--out", type=Path, default=None, help="CSV of per-star results (default: next to the input)")
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--max-stars", type=int, default=None, help="Only the first N stars (for a quick trial)")
    ap.add_argument("--ffi", action="store_true",
                    help="Third run: add full-frame-image cutouts of the sectors without 2-minute data")
    args = ap.parse_args()

    stars = pd.read_csv(args.benchmark_csv, low_memory=False)
    stars = stars[stars["stage"] == "passed"]
    has_tpf = stars["best_lc_uri"].astype(str).str.endswith("_lc.fits")
    if (~has_tpf).any():
        print(f"{int((~has_tpf).sum())} stars skipped: their best sector is not a 2-minute target (no pixel file).")
    stars = stars[has_tpf].head(args.max_stars) if args.max_stars else stars[has_tpf]
    print(f"{len(stars)} stars: {stars['label'].value_counts().to_dict()}", flush=True)

    import multisector_tce_rescue as m

    runs = RUNS + ((FFI_RUN,) if args.ffi else ())
    if args.ffi:
        m.USE_FFI_PIXELS = True     # only a run that names FFI sectors uses them
    # Each run reads the same pixel files again: keep the last few in memory.
    m._read_tpf = functools.lru_cache(maxsize=8 * args.workers)(m._read_tpf)
    sess = m.make_session(12)
    done = []

    def one(row):
        result = judge(m, sess, row, args.ffi)
        done.append(1)
        if len(done) % 20 == 0:
            print(f"  {len(done)}/{len(stars)} stars", flush=True)
        return result

    with ThreadPoolExecutor(args.workers) as pool:
        res = pd.DataFrame(list(pool.map(one, [r for _, r in stars.iterrows()])))
    out = args.out or args.benchmark_csv.with_name("pixel_centroid_benchmark.csv")
    res.to_csv(out, index=False)

    pd.set_option("display.width", 250)
    print("\n" + summarise(res, runs).to_string(index=False))
    if args.ffi and "ffi_flag" in res and "all_flag" in res:
        changed = verdict_changes(res)
        print(f"\nVerdicts that the cutouts changed ({len(changed)}):")
        if len(changed):
            print(changed.groupby(["label", "change"]).size().to_string())
            cols = ["tic", "label", "change", "period_d", "depth_ppm", "all_offset_px", "all_err_px", "all_peak_snr",
                    "ffi_offset_px", "ffi_offset_sigma", "ffi_err_px", "ffi_peak_snr", "ffi_method", "ffi_host"]
            print(changed[cols].round(2).to_string(index=False))
    if "all_flag" in res:
        neb = res[res["all_flag"] == "NEB"]
        cols = ["tic", "label", "period_d", "depth_ppm", "tmag", "all_offset_px", "all_offset_sigma",
                "all_err_px", "all_peak_snr", "all_method", "all_host"]
        print(f"\nCalled NEB with all sectors ({len(neb)}):")
        if len(neb):
            print(neb[cols].round(2).to_string(index=False))
    if "error" in res and res["error"].notna().any():
        print(f"\n{int(res['error'].notna().sum())} stars without a result:")
        print(res.loc[res["error"].notna(), ["tic", "label", "error"]].to_string(index=False))
    print(f"\nPer-star results: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
