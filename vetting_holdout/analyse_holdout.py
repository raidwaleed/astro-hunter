#!/usr/bin/env python3
"""Statistics of TEST_PLAN.md section 4, from the CSVs run_holdout.py wrote.  Prints one line per claim.

    python vetting_holdout/analyse_holdout.py --out DIR
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta

ALPHA = 0.0125            # one-sided, four claims at 5% together
MAX_UNKNOWN = 0.05
ICC_FLOOR = 0.05          # H4: trials on one star are at least this correlated
LIMITS = {"H1": 0.70, "H2": 0.08, "H3": 0.01, "H4": 0.05}
BOOT, SEED = 10_000, 20261225
HERE = Path(__file__).resolve().parent


def lower(k: float, n: float, a: float = ALPHA) -> float:
    return 0.0 if k <= 0 else float(beta.ppf(a, k, n - k + 1))


def upper(k: float, n: float, a: float = ALPHA) -> float:
    return 1.0 if k >= n else float(beta.ppf(1 - a, k + 1, n - k))


def verdict(ok: bool, unknown: float) -> str:
    if unknown > MAX_UNKNOWN:
        return "NOT FINISHED (too many unknown)"
    return "HOLDS" if ok else "FAILS"


def planets_kept(lc: pd.DataFrame, n_go: int) -> dict:
    """H1.  A star never reached counts as unknown; in the adverse reading an unknown planet is a lost one."""
    known = lc[lc.stage != "service"]
    k, n = int((known.stage == "passed").sum()), len(known)
    lo, adverse = lower(k, n), lower(k, n_go)
    return {"claim": "H1", "k": k, "n": n, "rate": k / n, "low": lo, "high": upper(k, n), "adverse_limit": adverse,
            "unknown": 1 - n / n_go, "verdict": verdict(adverse >= LIMITS["H1"], 1 - n / n_go)}


def leak(claim: str, n_all: int, n_go: int, lc: pd.DataFrame, extra_pass=frozenset()) -> dict:
    """H2 and H3: share of all stars of a class that pass everything.

    ``lc`` holds the ``len(lc)`` of ``n_go`` catalog survivors that were run.  When that is all of them the interval is
    exact; otherwise the limits of the two stages, each at half the error rate, are multiplied (conservative).
    ``extra_pass``: stars counted as passing whatever the result (the worst case of section 3), also those that an
    earlier stage rejected or that the cap left out.
    """
    unknown = lc.stage == "service"
    good = (lc.stage == "passed") | lc.tic.isin(extra_pass)
    absent = len(set(extra_pass) - set(lc.tic))

    def limits(k, n):
        if n_go == len(lc):
            k += absent
            return k / n_all, lower(k, n_all), upper(k, n_all)
        h = ALPHA / 2
        lo, hi = lower(n_go, n_all, h) * lower(k, n, h), upper(n_go, n_all, h) * upper(k, n, h)
        return tuple(min(1.0, v + absent / n_all) for v in ((n_go / n_all) * k / n, lo, hi))

    n_run = max(len(lc), 1)
    rate, lo, hi = limits(int(good.sum()), n_run)
    adverse = limits(int((good | unknown).sum()), n_run)[2]
    share = float(unknown.mean()) if len(lc) else 0.0
    return {"claim": claim, "k": int(good.sum()) + absent, "n": n_all, "rate": rate, "low": lo, "high": hi, "adverse_limit": adverse,
            "unknown": share, "verdict": verdict(adverse <= LIMITS[claim], share)}


def neighbour_leak(per_star: pd.DataFrame) -> dict:
    """H4 from columns ``k`` (false ON-TARGET without the warning) and ``n`` (trials), one row per star.

    The larger of a bootstrap over stars and an exact limit at the effective number of independent trials.  The
    bootstrap alone gives zero when nothing fails.
    """
    if (per_star.n == 0).any():
        raise SystemExit(f"no neighbour trials for {per_star[per_star.n == 0].to_dict('records')}: not a result")
    k, n = per_star.k.to_numpy(float), per_star.n.to_numpy(float)
    rate = k.sum() / n.sum()
    rng = np.random.default_rng(SEED)
    pick = rng.integers(0, len(k), (BOOT, len(k)))
    boot = np.quantile(k[pick].sum(1) / n[pick].sum(1), [ALPHA, 1 - ALPHA])
    if 0 < rate < 1 and len(k) > 1:                       # one-way ANOVA estimate of the within-star correlation
        m0 = (n.sum() - (n**2).sum() / n.sum()) / (len(k) - 1)
        msb = (n * (k / n - rate) ** 2).sum() / (len(k) - 1)
        msw = (k * (1 - k / n)).sum() / (n.sum() - len(k))
        icc = (msb - msw) / (msb + (m0 - 1) * msw)
    else:
        icc = 0.0
    icc = float(np.clip(icc, ICC_FLOOR, 1.0))
    n_eff = n.sum() / (1 + ((n**2).sum() / n.sum() - 1) * icc)
    hi = max(float(boot[1]), upper(rate * n_eff, n_eff))
    return {"claim": "H4", "k": int(k.sum()), "n": int(n.sum()), "rate": rate, "low": float(boot[0]), "high": hi,
            "adverse_limit": hi, "unknown": 0.0, "verdict": verdict(hi <= LIMITS["H4"], 0.0), "stars": len(k), "icc": icc}


def neighbour_counts(folder: Path, chosen: Path) -> tuple[pd.DataFrame, float]:
    if missing := set(pd.read_csv(chosen).tic.astype(str)) - {f.stem for f in folder.glob("*.csv")}:
        raise SystemExit(f"H4 is not finished, no trials yet for {sorted(missing)}")
    rows, own_k, own_n = [], 0, 0
    for f in sorted(folder.glob("*.csv")):
        d = pd.read_csv(f)
        clean = (d.flag == "ON-TARGET") & (d.warning.fillna("") == "")
        nb, own = d.place.str.startswith("neighbour"), d.place == "the star"
        rows.append({"tic": f.stem, "k": int((clean & nb).sum()), "n": int(nb.sum())})
        own_k, own_n = own_k + int((clean & own).sum()), own_n + int(own.sum())
    return pd.DataFrame(rows), own_k / max(own_n, 1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    seen = pd.read_csv(HERE / "holdout_manifest.csv")
    seen = {c: frozenset(seen.loc[seen.w5_first_survivor & (seen.cls == c), "tic"]) for c in ("EB", "NTP")}
    rows = []

    def read(s):
        paths = [a.out / f"{s}_{x}.csv" for x in ("catalog", "go", "lightcurve")]
        return [pd.read_csv(p, low_memory=False) for p in paths] if all(p.exists() for p in paths) else None

    if d := read("H1"):
        rows.append(planets_kept(d[2], len(d[1])))
    for claim, s in (("H2", "EB"), ("H3", "NTP")):
        if d := read(s):
            rows.append(leak(claim, len(d[0]), len(d[1]), d[2]))
            worst = {**leak(claim, len(d[0]), len(d[1]), d[2], seen[s]), "reading": "Wave 5 survivors counted as passing"}
            if claim == "H3":                             # 89 such stars, and at most 88 passes are allowed: section 3
                worst["verdict"] = "REPORTED ONLY"
            rows.append(worst)
    if (a.out / "neighbours").is_dir():
        per_star, own = neighbour_counts(a.out / "neighbours", a.out / "neighbour_stars.csv")
        rows.append({**neighbour_leak(per_star), "reading": f"dips on the star itself, ON-TARGET without warning: {own:.1%}"})
    if not rows:
        raise SystemExit("no finished result files in " + str(a.out))
    res = pd.DataFrame(rows)
    res.to_csv(a.out / "claims.csv", index=False)
    print(res.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print("A claim holds only if every row of it holds, apart from rows marked REPORTED ONLY.  adverse_limit counts unknown stars against us.")


if __name__ == "__main__":
    main()
