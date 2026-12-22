#!/usr/bin/env python3
"""Look up candidate signals (TIC + period) in independent public catalogues.

A signal that survives this repository's own tests has usually been seen by other
people's software as well.  This tool reports what that software concluded, so that the
final list can be ranked by agreement between independent vetters instead of by our
tests alone:

  ExoMiner++ 2.0 (Zenodo 17707413)   planet-likeness score (0-1) of every SPOC 2-minute
                                      TCE of sectors 1-88, from a neural network trained
                                      on TOI dispositions (5-fold cross-validated).
  ExoMiner++ labelled set (Zenodo 15466293)
                                      the labels it was trained on: KP/CP planets, EB,
                                      NEB, FP, NTP (non-transiting phenomenon), ...
  TESS-ExoClass triage (tev.mit.edu)  how the TESS Science Office's triage software ranked
                                      the TCE (tier 1 = passed every test, tier 2 = named
                                      failures, tier 3 = probable eclipsing binary), for
                                      the runs that TEV publishes.
  TESS Eclipsing Binary catalogue (MAST HLSP tess-ebs, Prsa et al. 2022)
  Ten Thousand Eclipsing Binaries (VizieR J/ApJS/279/50, Kostov et al. 2025)

Measured on TOI hosts that pass this repository's catalog cuts (2026-12-13; 150 with a
confirmed planet, 128 with a false-positive disposition):
  - ExoMiner++ 2.0 score >= 0.5: 45 of 51 planets with a score, 17 of 47 false positives.
    Score < 0.1: no planet, 12 false positives.
  - TESS-ExoClass: tier 1 holds 61 planets and 24 false positives, tier 2 17 and 30,
    tier 3 none and 4.
  - The TESS EB catalogue lists 9 of the 150 planets (hot Jupiters) and 12 of the 128
    false positives: a listing there is a flag, not proof of a binary.
  - The ``second_opinion`` column on the 155 of those stars that pass this repository's
    light-curve stage (115 planets, 40 false positives): "agrees" holds 37 planets and 5
    false positives, "mixed" 4 and 8, "alias" 6 and 2, "none" 68 and 14, "against" no planet
    and 11 false positives (for TOI stars the FP and NEB labels are the dispositions
    themselves, so that last number flatters the column; on un-vetted stars it rests on the
    score, the EB and NTP labels and the triage tier).
  - A score at an alias of the period and none at the period itself (``em2_alias_score``):
    7 planets and 4 false positives of the 278.  It is >= 0.5 for 2 of the planets and for
    no false positive, and below 0.1 for 1 planet and 2 false positives: a high alias score
    supports a signal, a low one says little.
A missing entry means "not covered", never "clean": the ExoMiner++ table holds only about
half of those stars.

Usage:
    python tools/crossmatch_candidates.py candidates.csv annotated.csv --cache DIR --download

``candidates.csv`` needs the columns ``tic`` and ``period_d``.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys

import numpy as np
import pandas as pd

USER_AGENT = "tce-crossmatch/1.0"   # generic on purpose: names the tool, not the project or its user
SOURCES = {
    "exominer2_2min.csv": "https://zenodo.org/api/records/17707413/files/vetting_catalog_2-min.csv/content",
    "exominer1_labeled.csv": ("https://zenodo.org/api/records/15466293/files/"
                              "exominerplusplus_catalog_labeled_tces_s1-s67_tess-spoc-2min_complete_1-14-2025_1039.csv/content"),
    "tess_ebs.csv": "https://archive.stsci.edu/hlsps/tess-ebs/hlsp_tess-ebs_tess_lcf-ffi_s0001-s0026_tess_v1.0_cat.csv",
    "kostov_ebs.tsv": ("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJS/279/50/table3"
                       "&-out.max=unlimited&-out=TIC,Per,T0-pri,Depth-pri"),
}
TEV_INDEX = "https://tev.mit.edu/api/collections/"
TEV_DOWNLOAD = "https://tev.mit.edu/api/collections/{pk}/download/"
# A catalogue period counts as the candidate's own, or as one of its aliases, within 1 %.
PERIOD_TOLERANCE = 0.01
ALIASES = (("same", 1.0), ("2x", 2.0), ("half", 0.5), ("3x", 3.0), ("third", 1.0 / 3.0))


def period_relation(p: float, q: float) -> str:
    """How a catalogue period ``q`` relates to the candidate period ``p`` ('' = unrelated)."""
    if not (np.isfinite(p) and np.isfinite(q) and p > 0 and q > 0):
        return ""
    for name, k in ALIASES:
        if abs(q / (p * k) - 1.0) < PERIOD_TOLERANCE:
            return name
    return ""


def download_catalogs(cache: str, timeout: int = 900) -> None:
    """Fetch every catalogue that is not in ``cache`` yet."""
    import requests

    os.makedirs(cache, exist_ok=True)
    sess = requests.Session()
    sess.headers["User-Agent"] = USER_AGENT

    def fetch(url: str, path: str) -> None:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return
        r = sess.get(url, timeout=(20, timeout))
        r.raise_for_status()
        with open(path + ".part", "wb") as fh:
            fh.write(r.content)
        os.replace(path + ".part", path)
        print(f"  downloaded {os.path.basename(path)} ({len(r.content) / 1e6:.1f} MB)", flush=True)

    for name, url in SOURCES.items():
        fetch(url, os.path.join(cache, name))
    index = os.path.join(cache, "tev_collections.json")
    fetch(TEV_INDEX, index)

    def walk(node):
        yield node
        for child in node.get("children", []):
            yield from walk(child)

    for top in json.load(open(index))["collections"]:
        for node in walk(top):
            if str(node["name"]).startswith("spoc-"):
                fetch(TEV_DOWNLOAD.format(pk=node["pk"]), os.path.join(cache, f"tev_{node['name']}.csv"))


def _leading_number(series: pd.Series) -> pd.Series:
    """'925.87±-1.0' -> 925.87 (TEV writes value±error in one cell)."""
    return pd.to_numeric(series.astype(str).str.split("±").str[0], errors="coerce")


def load_catalogs(cache: str) -> dict[str, pd.DataFrame]:
    """Read whatever is in ``cache``; a missing file leaves its catalogue out."""
    cats: dict[str, pd.DataFrame] = {}

    def path(name: str) -> str | None:
        p = os.path.join(cache, name)
        return p if os.path.exists(p) else None

    if p := path("exominer2_2min.csv"):
        t = pd.read_csv(p, comment="#", low_memory=False,
                        usecols=["uid", "target_id", "sector_run", "tce_period", "mes", "tois_in_tic", "mean_score"])
        cats["em2"] = t.rename(columns={"target_id": "tic", "tce_period": "period"})
    if p := path("exominer1_labeled.csv"):
        t = pd.read_csv(p, usecols=["target_id", "label", "tce_period"])
        cats["em1"] = t.rename(columns={"target_id": "tic", "tce_period": "period"})
    if p := path("tess_ebs.csv"):
        t = pd.read_csv(p, usecols=["tess_id", "period", "morph_coeff"])
        cats["tess_eb"] = t.rename(columns={"tess_id": "tic"})
    if p := path("kostov_ebs.tsv"):
        rows = []
        for line in open(p, encoding="utf-8", errors="replace"):
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2 and parts[0].strip().isdigit():
                rows.append((int(parts[0]), pd.to_numeric(parts[1].strip(), errors="coerce")))
        cats["kostov_eb"] = pd.DataFrame(rows, columns=["tic", "period"])
    tev = []
    for name in sorted(os.listdir(cache)) if os.path.isdir(cache) else []:
        if name.startswith("tev_spoc-") and name.endswith(".csv"):
            t = pd.read_csv(os.path.join(cache, name), comment="#", low_memory=False)
            t["run"] = name[len("tev_spoc-"):-len(".csv")]
            tev.append(t.drop(columns=[c for c in ("deliveries", "star_files") if c in t.columns]))
    if tev:
        t = pd.concat(tev, ignore_index=True).rename(columns={"TIC": "tic"})
        t["period"] = _leading_number(t["orbital_period"])
        passed = t["tec_triage_comment"] == "PASS"
        t["tier"] = np.select(
            [~passed, t["tec_tier1_rank"].notna(), t["tec_tier_2_rank"].notna(), t["tec_tier_3_rank"].notna()],
            ["", "T1", "T2", "T3"], default="none")
        cats["tev"] = t
    for name, t in cats.items():
        t["tic"] = pd.to_numeric(t["tic"], errors="coerce")
        cats[name] = t.dropna(subset=["tic"]).astype({"tic": np.int64})
    return cats


def _tec_text(row: pd.Series) -> str:
    if row["tec_triage_comment"] != "PASS":
        text = f"triage:{row['tec_triage_comment']}"
    elif row["tier"] == "T2":
        text = f"T2[{str(row['TEC Tier 2 Fail String']).strip('_')}]"
    elif row["tier"] == "T3":
        text = f"T3[secondary={row['tier_3_sec_flag']},sweet={row['TEC Tier 3 SWEET Fail Flag']}]"
    else:
        text = row["tier"]
    if pd.notna(row.get("full_toi_id")):
        text += f" TOI={row['full_toi_id']}"
    return f"{row['run']}:{text}"


def annotate(cand: pd.DataFrame, cats: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Add one column group per catalogue to ``cand`` (columns ``tic``, ``period_d``)."""
    groups = {name: t.groupby("tic") for name, t in cats.items()}

    def rows_of(name: str, tic: int) -> pd.DataFrame | None:
        g = groups.get(name)
        return g.get_group(tic) if g is not None and tic in g.groups else None

    out: dict[str, list] = {k: [] for k in (
        "em2_score", "em2_min", "em2_max", "em2_n", "em2_alias", "em2_alias_score", "em2_other",
        "em1_label", "tec", "tec_best_tier", "tess_eb", "kostov_eb")}
    for tic, p in zip(cand["tic"].astype(np.int64), cand["period_d"].astype(float)):
        r = rows_of("em2", tic)
        if r is None:
            for k in ("em2_score", "em2_min", "em2_max", "em2_n", "em2_alias_score"):
                out[k].append(np.nan)
            out["em2_alias"].append("")
            out["em2_other"].append("")
        else:
            rel = r["period"].map(lambda q: period_relation(p, q))
            same = r.loc[rel == "same", "mean_score"]
            out["em2_n"].append(len(same))
            out["em2_score"].append(float(same.median()) if len(same) else np.nan)
            out["em2_min"].append(float(same.min()) if len(same) else np.nan)
            out["em2_max"].append(float(same.max()) if len(same) else np.nan)
            # The same events catalogued at a multiple or a fraction of the period.
            alias = (rel != "same") & (rel != "")
            out["em2_alias"].append(",".join(sorted(set(rel[alias]))))
            out["em2_alias_score"].append(float(r.loc[alias, "mean_score"].median()) if alias.any() else np.nan)
            other = r[rel != "same"]
            out["em2_other"].append("; ".join(sorted({
                f"{q:.3f}d:{s:.2f}" + (f"({a})" if a else "")
                for q, s, a in zip(other["period"], other["mean_score"], rel[rel != "same"])}))[:200])
        r = rows_of("em1", tic)
        out["em1_label"].append("" if r is None else "; ".join(sorted({
            f"{lab}({period_relation(p, q) or f'{q:.3f}d'})" for lab, q in zip(r["label"], r["period"])}))[:200])
        r = rows_of("tev", tic)
        if r is None:
            out["tec"].append("")
            out["tec_best_tier"].append("")
        else:
            same = r[r["period"].map(lambda q: period_relation(p, q)) == "same"]
            out["tec"].append("; ".join(_tec_text(x) for _, x in same.iterrows())[:300])
            tiers = [t for t in same["tier"] if t and t != "none"]
            out["tec_best_tier"].append(min(tiers) if tiers else ("triage-fail" if len(same) else ""))
        for name, extra in (("tess_eb", "morph_coeff"), ("kostov_eb", None)):
            r = rows_of(name, tic)
            out[name].append("" if r is None else "; ".join(
                f"P={q:.4f}({period_relation(p, q) or 'other'})" + (f" morph={m:.2f}" if extra else "")
                for q, m in zip(r["period"], r[extra] if extra else r["period"])))
    res = cand.copy()
    for k, v in out.items():
        res[k] = v
    res["second_opinion"] = [second_opinion(r) for _, r in res.iterrows()]
    return res


def second_opinion(row: pd.Series) -> str:
    """One word for what the independent catalogues say about a candidate.

    ``against``  ExoMiner++ score below 0.1, a training label of EB / NEB / NTP / FP at the
                 candidate's period, or TESS-ExoClass tier 3.
    ``agrees``   ExoMiner++ score of 0.5 or more and nothing against.
    ``mixed``    ExoMiner++ score between 0.1 and 0.5 and nothing against.
    ``alias``    nothing at the candidate's period, but ExoMiner++ scored the star at twice,
                 half, three times or a third of it (``em2_alias``, ``em2_alias_score``).
                 Read it by hand.  A high score there supports the signal.  A low one says
                 little: a transit folded at the wrong period shows a "secondary" as deep
                 as the primary, or odd and even dips that differ, and is scored as a binary.
    ``none``     no catalogue covers the signal.  This is not a clean bill of health.

    The eclipsing-binary catalogues are reported in their own columns and not counted
    here: the TESS EB catalogue lists confirmed hot Jupiters about as often as false
    positives (module docstring), and the Kostov et al. list matched no benchmark star.
    """
    labels = str(row.get("em1_label", "") or "")
    bad_label = any(f"{lab}(same)" in labels for lab in ("EB", "NEB", "NTP", "FP"))
    score = row.get("em2_score", np.nan)
    score = float(score) if pd.notna(score) else np.nan
    if (np.isfinite(score) and score < 0.1) or bad_label or row.get("tec_best_tier", "") == "T3":
        return "against"
    if np.isfinite(score):
        return "agrees" if score >= 0.5 else "mixed"
    if pd.notna(row.get("em2_alias_score", np.nan)):
        return "alias"
    return "none"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("candidates", help="CSV with columns tic and period_d")
    ap.add_argument("output", help="annotated CSV to write")
    ap.add_argument("--cache", default=os.environ.get("XMATCH_CACHE", "external_catalog_cache"),
                    help="directory holding the catalogue files (default: %(default)s)")
    ap.add_argument("--download", action="store_true", help="fetch catalogue files that are missing (about 190 MB)")
    args = ap.parse_args(argv)
    if args.download:
        download_catalogs(args.cache)
    cats = load_catalogs(args.cache)
    if not cats:
        print(f"No catalogue files in {args.cache}; run with --download.", file=sys.stderr)
        return 2
    cand = pd.read_csv(args.candidates)
    res = annotate(cand, cats)
    res.to_csv(args.output, index=False)
    print(f"{len(res)} candidates; catalogues loaded: {', '.join(sorted(cats))}")
    scored = res["em2_score"].notna()
    print(f"  ExoMiner++ 2.0 score at the candidate's period: {int(scored.sum())} "
          f"(>= 0.5: {int((res['em2_score'] >= 0.5).sum())}, < 0.1: {int((res['em2_score'] < 0.1).sum())}); "
          f"only at an alias of it: {int((res['em2_score'].isna() & res['em2_alias_score'].notna()).sum())}")
    for col in ("em1_label", "tec", "tess_eb", "kostov_eb"):
        print(f"  {col}: {int((res[col] != '').sum())} matched")
    print(f"  second opinion: {res['second_opinion'].value_counts().to_dict()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
