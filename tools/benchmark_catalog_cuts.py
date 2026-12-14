#!/usr/bin/env python3
"""Measure every catalog-stage TCE cut against ExoFOP TOIs with known answers.

A SPOC TCE whose period matches (within 1%) a TOI that TFOPWG dispositioned as a
confirmed/known planet (CP/KP) or as a false positive (FP) is a labelled example.  The
script applies the hunters' own cut table (``discovery_pipeline/common/tce_cuts.py``)
and reports, for each cut:

* how many labelled planets and false positives fail it,
* how many fail *only* that cut (what dropping the cut would win back), and
* the effect of the eclipsing-binary sibling check on what survives.

Recall is counted per star: a planet is "kept" if at least one of its TCEs (in any
sector table) passes.  Use it before changing a threshold:

    python tools/benchmark_catalog_cuts.py --cache /path/to/tce_cache
    python tools/benchmark_catalog_cuts.py --cache /path/to/tce_cache --set max_impact=None min_snr=8

Caveat: TOIs were already screened by the TESS vetting teams, so the false-positive
share among *unpromoted* TCEs (what the hunters search) is far higher than measured
here.  Treat the planet recall as a measurement and the FP numbers as a lower bound.
"""

from __future__ import annotations

import argparse
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
from discovery_pipeline.common import eb_guards, tce_cuts  # noqa: E402

TCE_BASE = "https://archive.stsci.edu/missions/tess/catalogs/tce/"
TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"


def fetch(url: str, dest: Path) -> Path:
    if not dest.exists() or dest.stat().st_size < 1000:
        r = requests.get(url, timeout=(15, 300))
        r.raise_for_status()
        tmp = dest.with_suffix(dest.suffix + ".part")
        tmp.write_bytes(r.content)
        tmp.replace(dest)
    return dest


def list_tce_tables(kind: str) -> list[tuple[str, int, int]]:
    """Newest ``*_dvr-tcestats.csv`` per sector span at MAST: (file name, first, last sector)."""
    r = requests.get(TCE_BASE, timeout=(15, 60))
    r.raise_for_status()
    best: dict[tuple[int, int], str] = {}
    for fname in set(re.findall(r"(tess\d+-s\d{4}-s\d{4}_dvr-tcestats\.csv)", r.text)):
        m = re.search(r"-s(\d{4})-s(\d{4})_", fname)
        a, b = int(m.group(1)), int(m.group(2))
        if (kind == "single") != (a == b) and kind != "all":
            continue
        if (a, b) not in best or fname > best[(a, b)]:
            best[(a, b)] = fname
    return [(f, a, b) for (a, b), f in sorted(best.items())]


def load_labelled(cache: Path, kind: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """All TCEs on labelled TOI hosts, normalised, with a ``label`` column, plus the sibling view."""
    toi = pd.read_csv(fetch(TOI_URL, cache / "toi.csv"))
    toi = toi.rename(columns={"TIC ID": "tic", "TFOPWG Disposition": "disp", "Period (days)": "p"})
    toi = toi[toi["disp"].isin(["CP", "KP", "FP"])]
    labels: dict[int, list[tuple[float, str]]] = {}
    for tic, p, disp in zip(toi["tic"], toi["p"], toi["disp"]):
        labels.setdefault(int(tic), []).append((float(p), "planet" if disp in ("CP", "KP") else "FP"))

    tables = list_tce_tables(kind)

    def one(item):
        fname, a, b = item
        d = pd.read_csv(fetch(TCE_BASE + fname, cache / fname), comment="#", low_memory=False)
        return tce_cuts.normalize_tce_table(d[d["ticid"].isin(labels)], a, b)

    with ThreadPoolExecutor(max_workers=6) as ex:
        subs = [s for s in ex.map(one, tables) if s is not None and len(s)]
    sub = pd.concat(subs, ignore_index=True)

    def label(tic, per):
        for p, lab in labels[int(tic)]:
            if np.isfinite(p) and p > 0 and abs(per / p - 1.0) < 0.01:
                return lab
        return None

    # Every TCE of the labelled stars is kept (the sibling check and the votes need them);
    # only those matching a TOI period carry a label.
    sub["label"] = [label(t, p) for t, p in zip(sub["tic"], sub["tce_period"])]
    return sub.reset_index(drop=True), tce_cuts.sibling_view(sub)


def parse_overrides(pairs: list[str]) -> dict:
    out = {}
    for pair in pairs:
        key, _, val = pair.partition("=")
        if key not in tce_cuts.CatalogCuts.__dataclass_fields__:
            raise SystemExit(f"unknown cut '{key}'; choose from {sorted(tce_cuts.CatalogCuts.__dataclass_fields__)}")
        if key in ("vote_cuts", "centroid_columns"):
            out[key] = tuple(v for v in val.split(",") if v)
        else:
            out[key] = None if val == "None" else (val == "True" if val in ("True", "False") else float(val))
    return out


def stars(sub: pd.DataFrame, mask, label: str) -> int:
    return int(sub.loc[np.asarray(mask) & (sub["label"] == label).to_numpy(), "tic"].nunique())


def report(every: pd.DataFrame, raw: pd.DataFrame, cuts: tce_cuts.CatalogCuts, title: str) -> dict:
    labelled = every["label"].notna().to_numpy()
    ct = tce_cuts.evaluate(every, cuts)[labelled].reset_index(drop=True)
    sub = every[labelled].reset_index(drop=True)
    all_ok = ct.all(axis=1).to_numpy()
    n_pl, n_fp = stars(sub, np.ones(len(sub), bool), "planet"), stars(sub, np.ones(len(sub), bool), "FP")
    print(f"\n== {title} ==")
    print(f"labelled stars with a matching TCE: {n_pl} planets, {n_fp} false positives ({len(sub)} TCEs)")
    print(f"{'cut':16s} {'planets failing':>16s} {'FPs failing':>12s}   {'won back if dropped':>22s}")
    for name in ct.columns:
        # A star "fails" a cut when none of its TCEs passes it.
        keep_pl, keep_fp = stars(sub, ct[name].to_numpy(), "planet"), stars(sub, ct[name].to_numpy(), "FP")
        others = ct.drop(columns=[name]).all(axis=1).to_numpy()
        win_pl, win_fp = stars(sub, others, "planet") - stars(sub, all_ok, "planet"), stars(sub, others, "FP") - stars(sub, all_ok, "FP")
        print(f"{name:16s} {n_pl - keep_pl:8d} ({(n_pl - keep_pl) / max(n_pl, 1):5.1%}) {n_fp - keep_fp:5d} ({(n_fp - keep_fp) / max(n_fp, 1):5.1%})"
              f"   +{win_pl:4d} planets, +{win_fp:4d} FPs")
    k_pl, k_fp = stars(sub, all_ok, "planet"), stars(sub, all_ok, "FP")
    survivors = sub[all_ok]
    sib_bad = (eb_guards.sibling_reject_reasons(tce_cuts.sibling_view(survivors).set_index(survivors.index), raw) != "")
    bad_tics = set(survivors.loc[sib_bad.to_numpy(), "tic"])
    final = all_ok & ~sub["tic"].isin(bad_tics).to_numpy()
    f_pl, f_fp = stars(sub, final, "planet"), stars(sub, final, "FP")
    print(f"all cuts:          planets kept {k_pl:4d}/{n_pl} ({k_pl / max(n_pl, 1):5.1%})   FPs kept {k_fp:4d}/{n_fp} ({k_fp / max(n_fp, 1):5.1%})")
    print(f"+ sibling check:   planets kept {f_pl:4d}/{n_pl} ({f_pl / max(n_pl, 1):5.1%})   FPs kept {f_fp:4d}/{n_fp} ({f_fp / max(n_fp, 1):5.1%})"
          f"   FP share of survivors {f_fp / max(f_pl + f_fp, 1):5.1%}")
    return {"planets": n_pl, "fps": n_fp, "planets_kept": f_pl, "fps_kept": f_fp}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cache", type=Path, required=True, help="Directory for downloaded SPOC/ExoFOP tables")
    ap.add_argument("--tables", choices=["single", "multi", "all"], default="all")
    ap.add_argument("--set", nargs="*", default=[], metavar="CUT=VALUE",
                    help="Also report a variant, e.g. --set max_impact=None min_snr=8")
    args = ap.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    sub, raw = load_labelled(args.cache, args.tables)
    report(sub, raw, tce_cuts.LEGACY_CUTS, "cuts used up to 2026-12-08 (LEGACY_CUTS)")
    if tce_cuts.DEFAULT_CUTS != tce_cuts.LEGACY_CUTS:
        report(sub, raw, tce_cuts.DEFAULT_CUTS, "current hunter cuts (DEFAULT_CUTS)")
    if args.set:
        report(sub, raw, tce_cuts.DEFAULT_CUTS.with_(**parse_overrides(args.set)), "variant: " + " ".join(args.set))


if __name__ == "__main__":
    main()
