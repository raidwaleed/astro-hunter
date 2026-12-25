#!/usr/bin/env python3
"""Recover which planets the 2026-12-13 light-curve benchmark sampled, and list all that H1 must leave out.

The benchmark's own list was lost.  Its draw is a seeded permutation of the planets that pass the catalog stage, so
it can be repeated if that pool is known.  TOI 6105 (TIC 182405015) became a confirmed planet only on 2026-12-21;
without it the draw contains all eight planets that VETTING_ROADMAP.md section 4 names from that benchmark.  The
roadmap's total (1,213 labelled planets) leaves room for one star that has since lost its label, so every pool with
one unknown star added anywhere is tried too, and any star drawn by a pool that still contains all eight is excluded.

    python vetting_holdout/recover_used_planets.py --tces DIR      # writes used_planets.csv, updates lock.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "tools")]

SEED, SAMPLE = 20261213, 150              # defaults of tools/benchmark_lightcurve_stage.py
LABELLED_LATER = 182405015                # TOI 6105
NAMED = {142276270, 150098860, 40292751, 53498154, 55652896, 119292328, 197643976, 366484980}


def draw(pool: np.ndarray) -> set[int]:
    return set(pool[np.random.default_rng(SEED).permutation(len(pool))[:SAMPLE]].tolist())


def recover(today: np.ndarray, named=NAMED, later=LABELLED_LATER) -> tuple[set[int], set[int]]:
    """(the most likely draw, every star that some draw consistent with ``named`` contains)."""
    pool = today[today != later]
    likely = draw(pool)
    if not named <= likely:
        raise SystemExit(f"the redrawn sample lacks {sorted(named - likely)}: not recovered")
    union = set(likely) | draw(today)
    for r in range(len(pool) + 1):
        d = draw(np.insert(pool, r, -1))
        if named <= d:
            union |= d
    return likely, union - {-1, later}


def main() -> None:
    from benchmark_lightcurve_stage import labelled_survivors, tce_cuts

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tces", type=Path, required=True)
    a = ap.parse_args()
    s = labelled_survivors(a.tces, tce_cuts.DEFAULT_CUTS)
    pool = s.loc[s.label == "planet", "tic"].to_numpy(np.int64)
    likely, exclude = recover(pool)
    out = HERE / "used_planets.csv"
    pd.DataFrame({"tic": sorted(exclude)}).assign(in_recovered_draw=lambda d: d.tic.isin(likely)).to_csv(out, index=False)
    lock = json.loads((HERE / "lock.json").read_text())
    lock["h1_exclude"] = sorted(exclude)
    lock["used_planets_sha256"] = hashlib.sha256(out.read_bytes()).hexdigest()
    (HERE / "lock.json").write_text(json.dumps(lock, indent=1) + "\n")
    print(f"pool {len(pool)}, recovered draw {len(likely)}, left out of H1 {len(exclude)}, left for H1 {len(set(pool) - exclude)}")


if __name__ == "__main__":
    main()
