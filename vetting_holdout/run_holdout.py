#!/usr/bin/env python3
"""Run the frozen gates on the star sets of TEST_PLAN.md.  Verdicts only; analyse_holdout.py does the statistics.

    python vetting_holdout/run_holdout.py catalog    --set EB --tces DIR --out DIR
    python vetting_holdout/run_holdout.py lightcurve --set EB --tces DIR --out DIR     # run again to retry service errors
    python vetting_holdout/run_holdout.py neighbours --set H1 --tces DIR --out DIR
    python vetting_holdout/run_holdout.py upside-down --set D1 --tces DIR --out DIR    # about 4 h on 4 cores

Sets: ``used-FP`` and ``used-planet`` (TOIs the gates were tuned on, for testing this script), ``H1``, ``EB``,
``NTP``, ``PC`` and ``D1``.  The last five stop unless lock.json says the plan is frozen.  Code, inputs and manifest are
checked against the hashes in lock.json before every run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
for p in (REPO, REPO / "tools", REPO / "swarm_tess_planets/wave3_multisector_tce"):
    sys.path.insert(0, str(p))
from discovery_pipeline.common import eb_guards, tce_cuts  # noqa: E402

SEED = 20261225
USED = ("used-FP", "used-planet")
HELD_OUT = ("H1", "EB", "NTP", "PC", "D1")
LIGHTCURVE_CAP = {"EB": 400}
FACTORS = {"EB": (1.0, 0.5, 2.0)}          # SPOC period / catalogue period
OVERRIDES = ("TPF_USE_FFI", "MAST_STATIC_FALLBACK", "EXOFOP_TOI_CSV", "EXOFOP_CTOI_CSV")
N_NEIGHBOUR_STARS, PER_BAND, TRIALS = 40, 14, 60
EXCLUDED_H4 = {394278368}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_lock(lock: dict, which: str, tces: Path | None, repo: Path = REPO, here: Path = HERE, env=os.environ) -> None:
    """Raise SystemExit when anything differs from what was frozen, or a held-out set is asked for too early."""
    bad = [f for f, h in lock["code_sha256"].items() if not (repo / f).exists() or sha(repo / f) != h]
    if sha(here / "holdout_manifest.csv") != lock["manifest_sha256"]:
        bad.append("holdout_manifest.csv")
    if "d1_stars_sha256" in lock and sha(here / "d1_stars.csv.gz") != lock["d1_stars_sha256"]:
        bad.append("d1_stars.csv.gz")
    if "toi_labels_sha256" in lock and sha(here / "toi_labels.csv") != lock["toi_labels_sha256"]:
        bad.append("toi_labels.csv")
    if tces is not None:
        names = [n for n in lock["input_sha256"] if n.endswith("_dvr-tcestats.csv")]
        bad += [n for n in names if not (tces / n).exists() or sha(tces / n) != lock["input_sha256"][n]]
    if bad:
        raise SystemExit(f"differs from lock.json, nothing run: {bad[:5]} ({len(bad)} in all)")
    if set_vars := [v for v in OVERRIDES if env.get(v)]:
        raise SystemExit(f"environment overrides must be unset: {set_vars}")
    if which in HELD_OUT:
        frozen = lock.get("frozen") or {}
        if not (frozen.get("archive_doi") and frozen.get("date")):
            raise SystemExit(f"{which} is held out and the plan is not frozen (TEST_PLAN.md section 8): nothing run")
        if which == "H1" and "h1_exclude" not in lock:
            raise SystemExit("H1 needs 'h1_exclude' in lock.json: the stars already used, or [] if that list is lost")


def star_periods(which: str, lock: dict, here: Path = HERE) -> dict[int, list[float]]:
    """Star -> catalogue periods of its labelled signal(s)."""
    if which in ("EB", "NTP", "PC"):
        m = pd.read_csv(here / "holdout_manifest.csv")
        m = m[m.cls == which].sort_values("run_order")
        return {int(t): [float(p)] for t, p in zip(m.tic, m.period)}
    toi = pd.read_csv(here / "toi_labels.csv")            # ExoFOP changes daily, so its labels are kept with the plan
    disp = toi["TFOPWG Disposition"]
    want = toi[disp == "FP"] if which == "used-FP" else toi[disp.isin(["CP", "KP"])]
    used = set(lock.get("h1_exclude", ()))
    out: dict[int, list[float]] = {}
    for t, p in zip(want["TIC ID"], want["Period (days)"]):
        # "used-planet" is only the stars left out of H1: every other planet is held out.
        if p > 0 and (which == "used-FP" or (int(t) in used) == (which == "used-planet")):
            out.setdefault(int(t), []).append(float(p))
    return out


def load_tces(tces: Path, stars) -> pd.DataFrame:
    files = sorted(tces.glob("*_dvr-tcestats.csv"))

    def one(f: Path):
        a, b = map(int, re.search(r"-s(\d{4})-s(\d{4})_", f.name).groups())
        d = pd.read_csv(f, comment="#", low_memory=False)
        return tce_cuts.normalize_tce_table(d[d["ticid"].isin(stars)], a, b)

    with ThreadPoolExecutor(4) as ex:
        subs = [s for s in ex.map(one, files) if s is not None and len(s)]
    return pd.concat(subs, ignore_index=True)


def catalog_verdicts(tces: pd.DataFrame, periods: dict[int, list[float]], factors=(1.0,)) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(one verdict row per star, the TCE each surviving star goes on with), by the rules of labelled_survivors."""
    cut = tce_cuts.evaluate(tces, tce_cuts.DEFAULT_CUTS)
    match = np.array([any(abs(q / (p * k) - 1) < 0.01 for p in periods[int(t)] for k in factors)
                      for t, q in zip(tces.tic, tces.tce_period)], dtype=bool)
    ok = cut.all(axis=1).to_numpy()
    surv = tces[ok & match]
    if len(surv):
        why = eb_guards.sibling_reject_reasons(tce_cuts.sibling_view(surv).set_index(surv.index), tce_cuts.sibling_view(tces))
        sib = set(surv.loc[(why != "").to_numpy(), "tic"])
    else:
        sib = set()
    failed = (~cut[match]).assign(tic=tces.tic[match])
    rows = []
    for tic, g in failed.groupby("tic"):
        f = g.drop(columns="tic")
        best = f.loc[f.sum(axis=1).idxmin()]             # the signal's most successful TCE
        cuts = [c for c in f.columns if best[c]]
        rows.append({"tic": int(tic), "failed_cuts": "|".join(cuts), "sibling_reject": tic in sib,
                     "catalog_pass": not cuts and tic not in sib})
    res = pd.DataFrame(rows)
    go = surv[~surv.tic.isin(sib)].sort_values("tce_model_snr", ascending=False).drop_duplicates("tic")
    return res, go


def is_service_error(stage, result, keys) -> bool:
    return stage == "service" or str(result).startswith(tuple(keys))


def run_catalog(a, lock) -> None:
    periods = star_periods(a.set, lock)
    tces = load_tces(a.tces, periods)
    res, go = catalog_verdicts(tces, periods, FACTORS.get(a.set, (1.0,)))
    if a.set in ("EB", "NTP", "PC"):                     # keep the order the manifest fixed
        rank = {t: i for i, t in enumerate(periods)}
        go = go.sort_values("tic", key=lambda s: s.map(rank))
    else:
        go = go.sort_values("tic").sample(frac=1, random_state=SEED)
    res.to_csv(a.out / f"{a.set}_catalog.csv", index=False)
    go.assign(label=a.set).to_csv(a.out / f"{a.set}_go.csv", index=False)
    print(f"{a.set}: {len(res)} stars, {int(res.catalog_pass.sum())} pass the catalog stage and sibling check")


def run_lightcurve(a, lock) -> None:
    os.environ["W3_MSTCE_OUT_DIR"] = str(a.out / "hunter_out")
    os.makedirs(os.environ["W3_MSTCE_OUT_DIR"], exist_ok=True)
    import multisector_tce_rescue as m
    from benchmark_lightcurve_stage import judge

    go = pd.read_csv(a.out / f"{a.set}_go.csv")
    if strays := set(go.tic) - set(star_periods(a.set, lock)):
        raise SystemExit(f"{len(strays)} stars in {a.set}_go.csv do not belong to this set: rerun the catalog stage")
    if cap := LIGHTCURVE_CAP.get(a.set):
        go = go.head(cap)
    out = a.out / f"{a.set}_lightcurve.csv"
    done = pd.read_csv(out, low_memory=False) if out.exists() else pd.DataFrame(columns=["tic", "stage"])
    keep = done[done.stage != "service"]
    todo = go[~go.tic.isin(keep.tic)]
    print(f"{a.set}: {len(go)} stars, {len(keep)} already judged, {len(todo)} to run", flush=True)
    sess = m.make_session(pool_size=a.workers + 6)
    m.ACTIVE_CUTS = tce_cuts.DEFAULT_CUTS
    bulk = m.bulk_star_prescreen(sess, todo["tic"]) if len(todo) else {}
    rows = []
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(judge, m, sess, r, bulk): int(r["tic"]) for _, r in todo.iterrows()}
        for n, fut in enumerate(as_completed(futs), 1):
            try:
                r = fut.result()
            except Exception as e:  # a crash is not a verdict
                r = {"tic": futs[fut], "stage": "service", "result": f"WORKER_ERR({type(e).__name__}: {str(e)[:80]})"}
            if is_service_error(r.get("stage"), r.get("result"), m.SERVICE_ERROR_KEYS):
                r["stage"] = "service"
            rows.append(r)
            if n % 25 == 0 or n == len(futs):
                pd.concat([keep, pd.DataFrame(rows)]).to_csv(out, index=False)
                print(f"  {n}/{len(futs)}", flush=True)
    res = pd.read_csv(out, low_memory=False)
    print(res.stage.value_counts().to_string())


def usable_neighbours(inj, gaia: pd.DataFrame, ra: float, dec: float, gmag: float, depth_ppm: float) -> pd.DataFrame:
    """The neighbours pixel_injection_test.py will use: positions moved to the TESS epoch first, as its main() does."""
    now, label = eb_guards.gaia_at_epoch(gaia, ra, dec, inj.TESS_MID_YEAR)
    if label is None:
        return inj.neighbours_to_try(gaia, ra, dec, gmag, depth_ppm, 42.0, 2)
    return inj.neighbours_to_try(now, float(now.loc[label, "ra"]), float(now.loc[label, "dec"]), gmag, depth_ppm, 42.0, 2)


def run_neighbours(a, lock) -> None:
    import multisector_tce_rescue as m
    import pixel_injection_test as inj

    lc = pd.read_csv(a.out / f"{a.set}_lightcurve.csv", low_memory=False)
    lc = lc[(lc.stage == "passed") & ~lc.tic.isin(EXCLUDED_H4)].sort_values("tic").sample(frac=1, random_state=SEED)
    folder = a.out / "neighbours"
    folder.mkdir(exist_ok=True)
    sess, chosen, band_n = m.requests.Session(), [], {}
    for r in lc.itertuples():
        if len(chosen) == a.stars:
            break
        band = int(np.searchsorted([500, 2000], r.pdc_depth_ppm, side="right"))
        if band_n.get(band, 0) == PER_BAND:
            continue
        for wait in (0, 20, 60, 120):                    # an outage must not skip a star, nor end the run at once
            time.sleep(wait)
            gaia = m.query_gaia_dr3(sess, r.ra, r.dec)
            if not gaia[5].empty:
                break
        if gaia[5].empty:
            raise SystemExit(f"Gaia did not answer for TIC {r.tic}: stopped, so that no star is skipped in silence")
        if usable_neighbours(inj, gaia[5], r.ra, r.dec, gaia[2], r.pdc_depth_ppm).empty:
            continue
        chosen.append(r)
        band_n[band] = band_n.get(band, 0) + 1
    print(f"{len(chosen)} stars, per depth band {band_n}", flush=True)
    pd.DataFrame({"tic": [r.tic for r in chosen]}).to_csv(a.out / "neighbour_stars.csv", index=False)

    def one(r):
        csv = folder / f"{r.tic}.csv"
        if csv.exists():
            return r.tic, 0
        cmd = [sys.executable, str(REPO / "tools/pixel_injection_test.py"), str(r.tic), str(r.period_d), str(r.epoch_btjd),
               str(r.duration_hr), str(r.pdc_depth_ppm), "--ffi", "--trials", str(a.trials), "--out", str(csv)]
        return r.tic, subprocess.run(cmd, stdout=subprocess.DEVNULL).returncode

    with ThreadPoolExecutor(min(a.workers, 3)) as ex:
        failed = [t for t, code in ex.map(one, chosen) if code]
    print("not finished, run again:", failed)


def upside_down(stars: pd.DataFrame, out: Path, cache: Path, workers: int) -> pd.DataFrame:
    """D1: Wave 6's own search and gates on flipped and shifted light curves.  Finished jobs are not run again."""
    sys.path.insert(0, str(REPO / "swarm_tess_planets/wave6_hunt_2026_12"))
    import false_alarms
    import gates

    cache.mkdir(parents=True, exist_ok=True)
    old = [json.loads(line) for line in out.read_text().splitlines()] if out.exists() else []
    done = {(o["tic"], o["kind"]) for o in old if o["status"] != "ERROR"}
    jobs = [(int(r.tic), list(r.sec), r.rad, r.mass, str(cache), 5000 + i, k)
            for i, r in enumerate(stars.itertuples()) for k in ("flip", "shift") if (int(r.tic), k) not in done]
    print(f"{len(stars)} stars, {len(done)} jobs done, {len(jobs)} to run", flush=True)
    with ProcessPoolExecutor(workers) as ex, open(out, "a") as f:
        for n, o in enumerate(ex.map(false_alarms.one, jobs, chunksize=4), 1):
            f.write(json.dumps(o) + "\n")
            if n % 500 == 0:
                f.flush()
                print(f"  {n}/{len(jobs)}", flush=True)
    d = pd.DataFrame([json.loads(line) for line in out.read_text().splitlines()]).drop_duplicates(["tic", "kind"], keep="last")
    good = gates.apply(d[d.status == "OK"])
    good["passed"] = good.fail.str.len() == 0
    good["passed_under_10d"] = good.passed & (good.p < 10)
    print(d.groupby("kind").status.value_counts().to_string())
    print(good.groupby("kind")[["passed", "passed_under_10d"]].agg(["sum", "count"]).to_string())
    return good


def run_upside_down(a, lock) -> None:
    stars = pd.read_csv(HERE / "d1_stars.csv.gz")
    stars["sec"] = stars.sec.map(lambda v: [int(x) for x in v.split()])
    upside_down(stars, a.out / "D1.jsonl", a.out / "qlp_cache", a.workers).to_csv(a.out / "D1_results.csv", index=False)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("stage", choices=["catalog", "lightcurve", "neighbours", "upside-down"])
    ap.add_argument("--set", required=True, choices=USED + HELD_OUT)
    ap.add_argument("--tces", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--stars", type=int, default=N_NEIGHBOUR_STARS, help="neighbours stage, used stars only")
    ap.add_argument("--trials", type=int, default=TRIALS, help="neighbours stage, used stars only")
    a = ap.parse_args()
    if (a.stage == "upside-down") != (a.set == "D1"):
        ap.error("the upside-down stage and the set D1 go together")
    if a.set in HELD_OUT and (a.stars, a.trials) != (N_NEIGHBOUR_STARS, TRIALS):
        ap.error("--stars and --trials are fixed by the plan for held-out sets")
    lock = json.loads((HERE / "lock.json").read_text())
    check_lock(lock, a.set, a.tces)
    a.out.mkdir(parents=True, exist_ok=True)
    {"catalog": run_catalog, "lightcurve": run_lightcurve, "neighbours": run_neighbours,
     "upside-down": run_upside_down}[a.stage](a, lock)


if __name__ == "__main__":
    main()
