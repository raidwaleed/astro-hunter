"""Create a fixed pilot panel from a catalogue snapshot, before retrieving epochs."""
import argparse
from collections import defaultdict, Counter
import csv
from hashlib import sha256
import math
import sys

from screen import read_rows


def safe(r):
    return (r["unreliable_g_photometry"].lower() == "false"
            and float(r["ruwe"]) < 1.4 and int(r["ipd_frac_multi_peak"]) <= 5
            and math.isfinite(float(r["bp_rp"])) and math.isfinite(float(r["phot_g_mean_mag"]))
            and float(r["parallax_error"]) > 0)


def field_star(r):
    plx, err = float(r["parallax"]), float(r["parallax_error"])
    return (safe(r) and -4 * err < plx and plx + 3 * err < 2
            and 18.1 <= float(r["phot_g_mean_mag"]) <= 19.4
            and 0.1 <= float(r["bp_rp"]) <= 1.3)


def cell(sid):
    return int(sid) >> 43


def score(a, b):
    """Require the same sky cell and bound actual on-sky separation."""
    dif_g = abs(float(a["phot_g_mean_mag"]) - float(b["phot_g_mean_mag"]))
    dif_c = abs(float(a["bp_rp"]) - float(b["bp_rp"]))
    da, db = math.radians(float(a["dec"])), math.radians(float(b["dec"]))
    dra = math.radians(float(a["ra"]) - float(b["ra"]))
    h = math.sin((da-db)/2)**2 + math.cos(da)*math.cos(db)*math.sin(dra/2)**2
    sep = math.degrees(2 * math.asin(math.sqrt(max(0, min(h, 1)))))
    if dif_g <= .12 and dif_c <= .12 and sep <= .25:
        return ((dif_g/.12)**2 + (dif_c/.12)**2 + (sep/.25)**2,
                int(b["source_id"]), dif_g, dif_c, sep)
    return None


def match(ids, seed_rows, fields, excluded):
    """Retain at most one candidate per cell, in the frozen hash order."""
    mapping, controls = defaultdict(list), defaultdict(dict)
    reasons = Counter()
    for r in seed_rows:
        if r["probable_match"].lower() == "true":
            mapping[r["source_id"]].append(r)
    for r in fields:
        sid = r["source_id"]
        if sid in excluded or sid in ids:
            continue
        try:
            if field_star(r):
                controls[cell(sid)][sid] = r
        except (TypeError, ValueError):
            continue
    selected, used = [], set()
    for sid in sorted(ids, key=lambda s: sha256(("visit-pairs-v1/"+s).encode()).digest()):
        c = cell(sid)
        if sid in excluded or c in used:
            reasons["excluded_or_used_cell"] += 1
            continue
        if len(mapping[sid]) != 1 or mapping[sid][0]["dr3_source_id"] != sid:
            reasons["no_unique_same_id_match"] += 1
            continue
        a = mapping[sid][0]
        try:
            ok = (safe(a) and float(a["angular_distance"]) < 300
                  and float(a["parallax"]) >= 5 * float(a["parallax_error"]))
        except (TypeError, ValueError):
            ok = False
        if not ok:
            reasons["quality_or_distance"] += 1
            continue
        possible = [v for b in controls[c].values() if (v := score(a, b)) is not None]
        if not possible:
            reasons["no_field_match"] += 1
            continue
        _, other, dg, dc, sep = min(possible)
        selected.append((sid, str(other), dg, dc, sep))
        used.add(c)
    reasons["paired"] = len(selected)
    return selected, reasons


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", help="Frozen CSV with GaiaEDR3 column")
    parser.add_argument("exclude", help="Text with one previously examined DR4 ID per line")
    parser.add_argument("--candidates", nargs="+", required=True)
    parser.add_argument("--fields", nargs="+", required=True)
    args = parser.parse_args()
    with open(args.exclude) as f:
        excluded = set(f.read().split())
    ids = [r["GaiaEDR3"] for r in read_rows([args.panel])]
    if len(set(ids)) != len(ids) or not all(i.isdecimal() for i in ids):
        raise ValueError("Invalid seed list")
    pairs, flow = match(set(ids), read_rows(args.candidates), read_rows(args.fields), excluded)
    print(dict(flow), file=sys.stderr)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["candidate", "field", "abs_dG", "abs_dBP_RP", "separation_deg"])
    writer.writerows(pairs)
