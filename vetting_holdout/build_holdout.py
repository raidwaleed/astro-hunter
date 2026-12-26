#!/usr/bin/env python3
"""Draw the star lists of vetting_holdout/TEST_PLAN.md.  Labels and periods only: no gate is evaluated.

    python vetting_holdout/build_holdout.py --tces DIR --labels DIR

``--tces``   the 134 SPOC ``*_dvr-tcestats.csv`` tables and ``toi.csv`` (see tools/benchmark_catalog_cuts.py)
``--labels`` ``ebs.csv`` (Prsa et al. 2022), ``kostov_ebs.tsv`` and ``exominer1_labeled.csv``
             (URLs: SOURCES in tools/crossmatch_candidates.py)

A label is attached to a star only when a SPOC TCE has its period (1%), or half or twice it for eclipsing
binaries.  A star with a disposition as a TOI, or with labels of both classes, is left out.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))
from discovery_pipeline.common import tce_cuts  # noqa: E402

SEED = 20261225
W5 = REPO / "swarm_tess_planets/wave5_hunt_2026_12"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tces", type=Path, required=True)
    ap.add_argument("--labels", type=Path, required=True)
    a = ap.parse_args()

    files = sorted(a.tces.glob("*_dvr-tcestats.csv"))
    parts = []
    for f in files:
        s0, s1 = map(int, re.search(r"-s(\d{4})-s(\d{4})_", f.name).groups())
        n = tce_cuts.normalize_tce_table(pd.read_csv(f, comment="#", low_memory=False), s0, s1)
        parts.append(n[["tic", "tce_period"]])
    periods = {t: np.unique(g.to_numpy()) for t, g in pd.concat(parts).groupby("tic")["tce_period"]}

    def relation(tic: int, p: float, factors) -> str:
        for name, k in factors:
            if tic in periods and (np.abs(periods[tic] / (p * k) - 1) < 0.01).any():
                return name
        return ""

    toi = pd.read_csv(a.tces / "toi.csv").rename(
        columns={"TIC ID": "tic", "TFOPWG Disposition": "disp", "Period (days)": "period"})
    judged_toi = set(toi.loc[toi.disp.isin(["CP", "KP", "FP", "APC", "FA"]), "tic"])

    eb1 = pd.read_csv(a.labels / "ebs.csv").rename(columns={"tess_id": "tic"})[["tic", "period"]].assign(source="Prsa2022")
    k = pd.read_csv(a.labels / "kostov_ebs.tsv", sep="\t", comment="#")
    k = k[pd.to_numeric(k["TIC"], errors="coerce").notna()]
    eb2 = pd.DataFrame({"tic": k["TIC"].astype("int64"), "period": pd.to_numeric(k["Per"], errors="coerce"), "source": "Kostov2025"})
    em = pd.read_csv(a.labels / "exominer1_labeled.csv", comment="#").rename(columns={"target_id": "tic", "tce_period": "period"})
    eb = pd.concat([eb1, eb2]).assign(cls="EB")
    ntp = em.loc[em.label == "NTP", ["tic", "period"]].assign(source="ExoMiner++1 NTP", cls="NTP")
    pc = toi.loc[toi.disp == "PC", ["tic", "period"]].assign(source="TOI PC", cls="PC")

    factors = {"EB": (("same", 1.0), ("half", 0.5), ("double", 2.0)), "NTP": (("same", 1.0),), "PC": (("same", 1.0),)}
    lab = pd.concat([eb, ntp, pc]).dropna().query("period > 0").copy()
    lab["tic"] = lab["tic"].astype("int64")
    lab["tce_relation"] = [relation(t, p, factors[c]) for t, p, c in zip(lab.tic, lab.period, lab.cls)]
    lab = lab[(lab.tce_relation != "") & ~lab.tic.isin(judged_toi)]
    # Labels in conflict: a listed binary is not "noise"; a TOI PC is neither until it is judged.
    other_label = set(em.loc[em.label != "NTP", "tic"])
    pcs, ebs = (set(lab.loc[lab.cls == c, "tic"]) for c in ("PC", "EB"))
    noise: dict[int, list[float]] = {}
    for t, p in zip(ntp.tic, ntp.period):
        noise.setdefault(int(t), []).append(p)
    # A binary's star often has further TCEs labelled NTP; only the same signal called both is a conflict.
    clash = np.array([c == "EB" and any(abs(q / p - 1) < 0.01 for q in noise.get(t, []))
                      for c, t, p in zip(lab.cls, lab.tic, lab.period)])
    print("binaries whose own signal is labelled NTP elsewhere (left out):", lab.loc[clash, "tic"].nunique())
    drop = ((lab.cls == "NTP") & lab.tic.isin(ebs | pcs | other_label)) | ((lab.cls == "EB") & lab.tic.isin(pcs)) | clash
    lab = lab[~drop]

    rng = np.random.default_rng(SEED)
    lab = lab.sort_values(["cls", "tic", "source", "period"]).reset_index(drop=True)
    lab = lab.iloc[rng.permutation(len(lab))].drop_duplicates(["cls", "tic"])   # one signal per star, at random
    lab["run_order"] = lab.groupby("cls").cumcount() + 1

    # What earlier work already saw.  Flags, not exclusions: see TEST_PLAN.md section 3.
    fp = pd.read_csv(W5 / "first_pass/lightcurve_results.csv", low_memory=False)
    lab["w5_judged"] = lab.tic.isin(fp.tic)
    lab["w5_first_survivor"] = lab.tic.isin(fp.loc[fp.result.astype(str).str.startswith("MULTISEC_PASS"), "tic"])
    text = subprocess.run(["git", "-C", str(REPO), "grep", "-hoIE", r"\b[0-9]{5,11}\b", "--", "*.md", "*.py", ":!vetting_holdout"],
                          capture_output=True, text=True, check=True).stdout
    lab["named_in_docs"] = lab.tic.isin(set(map(int, text.split())))

    out = HERE / "holdout_manifest.csv"
    lab.sort_values(["cls", "run_order"])[["cls", "run_order", "tic", "period", "tce_relation", "source", "w5_judged",
                                            "w5_first_survivor", "named_in_docs"]].to_csv(out, index=False)
    code = [REPO / p for p in ("discovery_pipeline/common/tce_cuts.py", "discovery_pipeline/common/eb_guards.py",
                               "discovery_pipeline/common/lc_detrend.py",
                               "swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py",
                               "tools/benchmark_lightcurve_stage.py", "tools/benchmark_pixel_centroid.py", "tools/pixel_injection_test.py",
                               *(f"swarm_tess_planets/wave6_hunt_2026_12/{f}.py" for f in
                                 ("gates", "search", "measure", "lc", "survey", "false_alarms")))]
    lock = {"seed": SEED, "commit": subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
            "manifest_sha256": sha(out), "counts": lab.cls.value_counts().to_dict(),
            "code_sha256": {str(p.relative_to(REPO)): sha(p) for p in code},
            "input_sha256": {p.name: sha(p) for p in [*files, a.tces / "toi.csv", *(a.labels / n for n in
                             ("ebs.csv", "kostov_ebs.tsv", "exominer1_labeled.csv"))]}}
    (HERE / "lock.json").write_text(json.dumps(lock, indent=1) + "\n")
    print(lab.groupby("cls")[["w5_judged", "w5_first_survivor", "named_in_docs"]].sum().assign(n=lab.cls.value_counts()))
    print(lab.groupby(["cls", "source", "tce_relation"]).size()); print("manifest", lock["manifest_sha256"])


if __name__ == "__main__":
    main()
