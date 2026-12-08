#!/usr/bin/env python3
"""Measure catalog-stage TCE cuts against ExoFOP TOIs with known answers.

Every SPOC TCE whose period matches (within 1%) a TOI that TFOPWG dispositioned
as a confirmed/known planet (CP/KP) or a false positive (FP) is a labelled
example.  The script applies the Wave 3 multi-sector cuts step by step and
reports how many labelled *stars* survive each step, so a change to the cuts
can be judged by what it costs in real planets and what it saves in false
positives.

Usage (downloads ~260 MB of SPOC tables on first run):

    python tools/benchmark_tce_vetting.py --cache /tmp/tce_cache

Result on 2026-12-08 with the 23 multi-sector releases used by Wave 3:

    old cuts                planets kept 534/534  FPs kept 64/64   FP share 10.7%
    + DV centroid signif.   planets kept 527/534  FPs kept 55/64   FP share  9.5%
    + weak secondary        planets kept 527/534  FPs kept 53/64   FP share  9.1%
    + sibling check (new)   planets kept 525/534  FPs kept 37/64   FP share  6.6%
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))
from discovery_pipeline.common import eb_guards as g  # noqa: E402

TCE_BASE = "https://archive.stsci.edu/missions/tess/catalogs/tce/"
TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"
SUMMARY = REPO_ROOT / "swarm_tess_planets/wave3_multisector_tce/multisector_tce_summary.json"


def fetch(url: str, dest: Path) -> Path:
    if not dest.exists() or dest.stat().st_size < 1000:
        r = requests.get(url, timeout=(15, 300))
        r.raise_for_status()
        dest.write_bytes(r.content)
    return dest


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cache", type=Path, required=True, help="Directory for downloaded SPOC/ExoFOP tables")
    args = ap.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)

    files = json.loads(SUMMARY.read_text())["files_loaded"]
    toi = pd.read_csv(fetch(TOI_URL, args.cache / "toi.csv"))
    toi = toi.rename(columns={"TIC ID": "tic", "TFOPWG Disposition": "disp", "Period (days)": "p"})
    toi = toi[toi["disp"].isin(["CP", "KP", "FP"])]
    labels: dict[int, list[tuple[float, str]]] = {}
    for _, r in toi.iterrows():
        labels.setdefault(int(r["tic"]), []).append((r["p"], "planet" if r["disp"] in ("CP", "KP") else "FP"))

    frames, raws = [], []
    for fname in files:
        span = "-".join(fname.split("-")[1:3]).split("_")[0]
        d = pd.read_csv(fetch(TCE_BASE + fname, args.cache / fname), comment="#", low_memory=False)
        d = d[d["ticid"].isin(labels)].copy()
        d["span"] = span
        raws.append(g.normalize_spoc_tce_table(d, span))
        frames.append(d)
    raw = pd.concat(raws, ignore_index=True)
    D = pd.concat(frames, ignore_index=True)

    def label(r):
        for p, lab in labels[int(r["ticid"])]:
            if np.isfinite(p) and p > 0 and abs(r["tce_period"] / p - 1) < 0.01:
                return lab
        return None

    D["label"] = D.apply(label, axis=1)
    D = D[D["label"].notna()].reset_index(drop=True)

    def num(c):
        return pd.to_numeric(D[c], errors="coerce") if c in D.columns else pd.Series(np.nan, index=D.index)

    dep, snr, per, dur = num("tce_depth"), num("tce_model_snr"), num("tce_period"), num("tce_duration")
    prad, srad, ntr = num("tce_prad"), num("tce_sradius"), num("tce_num_transits")
    phys = (
        (snr >= 10) & dep.between(200, 25000) & per.between(0.5, 50) & dur.between(0.5, 14)
        & (prad.isna() | ((prad > 0.5) & (prad < 14))) & (srad.isna() | ((srad > 0.05) & (srad < 1.5)))
        & (ntr.isna() | (ntr >= 3))
    )
    rob, oe, dic, dit = num("tce_robstat"), num("tce_bin_oedp_stat"), num("tce_dicco_msky"), num("tce_ditco_msky")
    imp, fap, alb = num("tce_impact"), num("boot_fap"), num("tce_albedo_stat")
    old_dv = (
        (rob.isna() | (rob <= 0) | (rob >= 8)) & (oe.isna() | (oe <= -900) | (oe.abs() < 3))
        & (dic.isna() | (dic < 0) | (dic < 12)) & (dit.isna() | (dit < 0) | (dit < 12))
        & (imp.isna() | (imp < 0) | (imp < 0.9)) & (fap.isna() | (fap < 0) | (fap < 1e-4))
        & (alb.isna() | (alb <= -900) | (alb == -1) | (alb < 3))
    )
    old = phys & old_dv
    cent_bad = np.array([
        bool(g.dv_centroid_flag(o, e)) or bool(g.dv_centroid_flag(o2, e2))
        for o, e, o2, e2 in zip(dic, num("tce_dicco_msky_err"), dit, num("tce_ditco_msky_err"))
    ])
    wst_bad = np.array([bool(g.weak_secondary_flag(a, b, c)) for a, b, c in zip(dep, num("wst_depth"), num("wst_robstat"))])
    cand = pd.DataFrame({
        "tic": D["ticid"], "span": D["span"], "plnt_num": D["tce_plnt_num"], "period": per,
        "epoch": num("tce_time0bt"), "duration_hr": dur, "depth_ppm": dep,
    })
    sib_bad = (g.sibling_reject_reasons(cand, raw) != "").to_numpy()

    pl, fp = D["label"] == "planet", D["label"] == "FP"
    n_pl, n_fp = D.loc[pl & old, "ticid"].nunique(), D.loc[fp & old, "ticid"].nunique()
    print(f"labelled stars with a matching TCE: planets {D.loc[pl, 'ticid'].nunique()}, FPs {D.loc[fp, 'ticid'].nunique()}")
    steps = [
        ("old cuts", old),
        ("+ DV centroid signif.", old & ~cent_bad),
        ("+ weak secondary", old & ~cent_bad & ~wst_bad),
        ("+ sibling check (new)", old & ~cent_bad & ~wst_bad & ~sib_bad),
    ]
    for name, m in steps:
        k_pl, k_fp = D.loc[pl & m, "ticid"].nunique(), D.loc[fp & m, "ticid"].nunique()
        share = k_fp / max(k_pl + k_fp, 1)
        print(f"{name:24s} planets kept {k_pl:4d}/{n_pl}  FPs kept {k_fp:4d}/{n_fp}  FP share of survivors {share:.1%}")


if __name__ == "__main__":
    main()
