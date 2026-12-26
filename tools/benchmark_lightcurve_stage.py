#!/usr/bin/env python3
"""Run the hunter's Gaia and light-curve stages on TOIs with known answers.

``tools/benchmark_catalog_cuts.py`` measures the catalog cuts.  This script takes what
survives them (confirmed planets and TFOPWG false positives with a matching SPOC TCE),
draws a random sample, and puts each star through the same code the hunter runs next:
the Gaia DR3 single-star gates and the >= 2-sector light-curve vetting of
``swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py``.  It reports which
gate stops how many real planets and how many false positives, and writes every star's
verdict and measurements to a CSV so that a new gate can be tried on real numbers first.

The SIMBAD gate and the ExoFOP / Exoplanet Archive novelty checks are skipped: they exist
to remove known objects, which is what this sample is made of.  The pixel-level centroid
test has its own benchmark, which reads this script's CSV
(``tools/benchmark_pixel_centroid.py``).

    python tools/benchmark_lightcurve_stage.py --cache /path/to/tce_cache --per-class 150

Needs network access (MAST, ESA Gaia archive); ~10 minutes for 300 stars.
"""

from __future__ import annotations

import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "tools"))
sys.path.insert(0, str(REPO_ROOT / "swarm_tess_planets" / "wave3_multisector_tce"))
from discovery_pipeline.common import eb_guards, tce_cuts  # noqa: E402


def labelled_survivors(cache: Path, cuts: tce_cuts.CatalogCuts) -> pd.DataFrame:
    """One row per labelled star that passes the catalog cuts and the sibling check."""
    from benchmark_catalog_cuts import load_labelled

    every, raw = load_labelled(cache, "all")
    ok = tce_cuts.evaluate(every, cuts).all(axis=1).to_numpy() & every["label"].notna().to_numpy()
    surv = every[ok]
    bad = eb_guards.sibling_reject_reasons(tce_cuts.sibling_view(surv).set_index(surv.index), raw) != ""
    surv = surv[~surv["tic"].isin(set(surv.loc[bad.to_numpy(), "tic"]))]
    # As in the hunter, one TCE per star: here the highest-SNR one of the labelled signal.
    return surv.sort_values("tce_model_snr", ascending=False).drop_duplicates("tic").reset_index(drop=True)


def judge(m, sess, row: pd.Series, bulk: dict) -> dict:
    """Gaia gates, sector lookup and light-curve vetting for one star."""
    tic = int(row["tic"])
    out = {"tic": tic, "label": row["label"], "tce_period": row["tce_period"], "tce_depth_ppm": row["tce_depth_ppm"],
           "tce_model_snr": row["tce_model_snr"], "tce_prad": row["tce_prad"], "tce_sradius": row["tce_sradius"]}
    sectors, ra, dec, status = m.query_mast_spoc_sectors(sess, tic)
    if status != "OK":
        return {**out, "stage": "service", "result": f"MAST_ERR({status})"}
    if not sectors:
        return {**out, "stage": "sectors", "result": "MAST_SECTORS(0)"}
    pre = bulk.get(tic)
    if pre is not None:
        reason, fields = m.gaia_single_star_gate(pre["gaia_row"])
    else:
        _, _, _, n_bright, nb_str, gdf = m.query_gaia_dr3(sess, ra, dec)
        if gdf.empty:
            return {**out, "stage": "service" if n_bright == -1 else "gaia", "result": f"GAIA_NO_ROW({nb_str})"}
        reason, fields = m.gaia_single_star_gate(gdf.iloc[0], rv_columns=gdf.attrs.get("rv_columns", False))
    out.update(fields)
    if reason:
        return {**out, "stage": "gaia", "result": reason}
    two_min = {sec for sec, _ in sectors}
    try:
        ffi = {sec: v for sec, v in m.query_mast_ffi_sectors(sess, tic).items() if sec not in two_min}
    except Exception as e:
        return {**out, "stage": "service", "result": f"MAST_ERR(ffi:{str(e)[:30]})"}
    if len(two_min) + len(ffi) < 2:
        return {**out, "stage": "sectors", "result": f"MAST_SECTORS({len(two_min)}+{len(ffi)}ffi)"}
    tic_row = (pre or {}).get("tic_row") or {}
    rec = {**row.to_dict(), **fields, "ra": ra, "dec": dec, "spoc_sectors_list": sectors, "ffi_sectors": ffi,
           "tic_contratio": m._flt(tic_row.get("contratio")), "tic_lumclass": str(tic_row.get("lumclass") or ""),
           "gaia_bright_nb": np.nan, "gaia_worst_nb": "", "simbad": "", "simbad_otype": "", "_gaia_df": None}
    # return_failed: every test is evaluated and listed in fail_reasons, not only the first.
    cand, reason = m.vet_multisector_candidate(sess, rec, return_failed=True)
    if cand is None:
        return {**out, "stage": "lightcurve", "result": reason, "fail_reasons": reason, "all_tests_run": False}
    out.update({k: v for k, v in cand.items() if not k.startswith("_")})
    out["all_tests_run"] = True
    if cand["fail_reasons"]:
        return {**out, "stage": "lightcurve", "result": reason}
    return {**out, "stage": "passed", "result": "PASS"}


def reason_key(reason: str) -> str:
    """'MOM_CENTR=5.1s(...)' -> 'MOM_CENTR'."""
    return str(reason).split("(")[0].split("=")[0].strip()


def gate_table(res: pd.DataFrame) -> pd.DataFrame:
    """Per light-curve test: stars it flags, and what it decides alone.

    Only stars on which every test ran are counted (a star stopped earlier, e.g. for
    crowding, never reached the tests).  For a test that rejects, "alone" is the stars
    it alone rejects, i.e. what dropping it would win back.  For a warning-only test,
    "alone" is the stars that pass today and would be rejected if it became a gate.
    """
    full = res[res.get("all_tests_run", False) == True]  # noqa: E712

    def keys(col: str) -> pd.Series:
        if col not in full.columns:
            return pd.Series([set()] * len(full), index=full.index)
        return full[col].fillna("").map(lambda s: {reason_key(r) for r in str(s).split(" | ") if r})

    fails, warns = keys("fail_reasons"), keys("warnings")
    rows: dict[str, dict] = {}
    for lab in ("planet", "FP"):
        sel = full["label"] == lab
        for fs, ws in zip(fails[sel], warns[sel]):
            for k in fs:
                r = rows.setdefault(k, {"role": "rejects"})
                r[f"{lab}_flagged"] = r.get(f"{lab}_flagged", 0) + 1
                r[f"{lab}_alone"] = r.get(f"{lab}_alone", 0) + (len(fs) == 1)
            for k in ws:
                r = rows.setdefault(k, {"role": "warning"})
                r[f"{lab}_flagged"] = r.get(f"{lab}_flagged", 0) + 1
                r[f"{lab}_alone"] = r.get(f"{lab}_alone", 0) + (not fs)
        rows.setdefault("(stars with every test run)", {"role": ""})[f"{lab}_flagged"] = int(sel.sum())
        rows.setdefault("(rejected by no test)", {"role": ""})[f"{lab}_flagged"] = int((fails[sel].map(len) == 0).sum())
    cols = ["role", "planet_flagged", "planet_alone", "FP_flagged", "FP_alone"]
    out = pd.DataFrame(rows).T.reindex(columns=cols)
    out[cols[1:]] = out[cols[1:]].fillna(0).astype(int)
    return out.sort_values(["role", "planet_flagged"], ascending=[True, False])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cache", type=Path, required=True, help="Directory with the SPOC/ExoFOP tables (see benchmark_catalog_cuts.py)")
    ap.add_argument("--per-class", type=int, default=150, help="Planets and false positives to sample (each)")
    ap.add_argument("--seed", type=int, default=20261213)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--legacy-cuts", action="store_true")
    ap.add_argument("--out", type=Path, default=None, help="CSV of per-star results (default: <cache>/lightcurve_stage_benchmark.csv)")
    args = ap.parse_args()
    os.environ.setdefault("W3_MSTCE_OUT_DIR", str(args.cache / "lightcurve_benchmark_out"))
    os.makedirs(os.environ["W3_MSTCE_OUT_DIR"], exist_ok=True)
    import multisector_tce_rescue as m

    cuts = tce_cuts.LEGACY_CUTS if args.legacy_cuts else tce_cuts.DEFAULT_CUTS
    m.ACTIVE_CUTS = cuts
    stars = labelled_survivors(args.cache, cuts)
    rng = np.random.default_rng(args.seed)
    picks = []
    for lab in ("planet", "FP"):
        pool = stars[stars["label"] == lab]
        picks.append(pool.iloc[rng.permutation(len(pool))[:args.per_class]])
        print(f"{lab}: {len(pool)} stars survive the catalog stage; sampling {len(picks[-1])}", flush=True)
    sample = pd.concat(picks, ignore_index=True)

    sess = m.make_session(pool_size=args.workers + 6)
    bulk = m.bulk_star_prescreen(sess, sample["tic"])
    print(f"bulk TIC + Gaia match: {len(bulk)} of {len(sample)} stars", flush=True)
    rows = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(judge, m, sess, row, bulk): int(row["tic"]) for _, row in sample.iterrows()}
        for n, fut in enumerate(as_completed(futs), 1):
            try:
                rows.append(fut.result())
            except Exception as e:
                rows.append({"tic": futs[fut], "stage": "service", "result": f"WORKER_ERR({type(e).__name__}: {str(e)[:60]})"})
            if n % 50 == 0:
                print(f"  ...{n}/{len(sample)}", flush=True)
    res = pd.DataFrame(rows)
    res = res.merge(sample[["tic", "label"]].rename(columns={"label": "_label"}), on="tic", how="left")
    res["label"] = res["label"].fillna(res["_label"]) if "label" in res.columns else res["_label"]
    res = res.drop(columns=["_label"])
    out = args.out or (args.cache / "lightcurve_stage_benchmark.csv")
    res.to_csv(out, index=False)

    res["key"] = res["result"].str.split("(").str[0].str.split("=").str[0]
    for lab in ("planet", "FP"):
        d = res[res["label"] == lab]
        judged = d[d["stage"] != "service"]
        print(f"\n== {lab}: {len(d)} sampled, {len(d) - len(judged)} not judged (service errors) ==")
        print(f"passed every gate: {int((judged['stage'] == 'passed').sum())}/{len(judged)} "
              f"({(judged['stage'] == 'passed').mean():.1%})")
        for stage in ("gaia", "sectors", "lightcurve"):
            sub = judged[judged["stage"] == stage]
            print(f"  stopped at {stage}: {len(sub)} ({len(sub) / max(len(judged), 1):.1%})")
            for key, n in sub["key"].value_counts().items():
                print(f"      {key:28s} {n:4d}")
    print("\n== light-curve tests, on stars where every test ran ==")
    print(gate_table(res).to_string())
    print(f"\nper-star results: {out}")


if __name__ == "__main__":
    main()
