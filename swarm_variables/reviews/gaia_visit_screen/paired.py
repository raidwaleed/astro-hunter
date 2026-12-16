"""Matched-source counts for a preselected panel. See PROTOCOL.md."""
from collections import Counter, defaultdict
import argparse
import json
from math import comb

from screen import Noise, read_rows, screen, visits


def read_pairs(path):
    pairs, used = [], set()
    for r in read_rows([path]):
        a, b = r["candidate"], r["field"]
        if (not a.isdecimal() or not b.isdecimal() or a == b or a in used or b in used):
            raise ValueError("Invalid or reused source in panel")
        pairs.append((a, b))
        used.update((a, b))
    if not pairs:
        raise ValueError("Empty panel")
    return pairs


def align(left, right, same_row=False):
    """Greedily match one-to-one by time, with deterministic tie breaking."""
    edges = []
    for a, u in left.items():
        for b, v in right.items():
            if ((a >> 15) & 3) != ((b >> 15) & 3):
                continue
            if same_row and ((a >> 12) & 7) != ((b >> 12) & 7):
                continue
            lag = abs(u.day - v.day) * 86400
            if lag <= 90:
                edges.append((lag, a, b))
    used_a, used_b = set(), set()
    for lag, a, b in sorted(edges):
        if a in used_a or b in used_b:
            continue
        used_a.add(a)
        used_b.add(b)
        yield left[a], right[b]


def exact_p(a, b):
    """Two-sided conditional binomial test on discordant pairs."""
    n = a + b
    if not n:
        return None
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(a, b) + 1)) / (2**n))


def compare(pairs, data, same_row=False, strict=False):
    cells, hits, fades = Counter(), [0, 0], [0, 0]
    n_scans = 0
    for a, b in pairs:
        scans = list(align(data.get(a, {}), data.get(b, {}), same_row))
        if len(scans) < 10:
            continue
        n_scans += len(scans)
        status = [False, False]
        for both in scans:
            for side, v in enumerate(both):
                h = screen(v)
                if h and (not strict or h.strict):
                    hits[side] += 1
                    fades[side] += h.delta_mag > 0
                    status[side] = True
        cells[tuple(status)] += 1
    a, b = cells[True, False], cells[False, True]
    n = sum(cells.values())
    return dict(pairs_supplied=len(pairs), eligible_pairs=n, visits_per_arm=n_scans,
                candidate_only=a, field_only=b, both=cells[True, True],
                neither=cells[False, False], hits=hits, fades=fades,
                paired_risk_difference=(a - b) / n if n else None,
                exact_two_sided_p=exact_p(a, b) if not (same_row or strict) else None)


def run(pairs, stream):
    data = defaultdict(dict)
    for sid, tid, v in stream:
        if v is not None and v.routine:
            data[sid][int(tid)] = v
    return {"primary": compare(pairs, data),
            "same_row": compare(pairs, data, same_row=True),
            "strict": compare(pairs, data, strict=True)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("noise")
    parser.add_argument("pairs")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()
    pairs = read_pairs(args.pairs)
    ids = {s for p in pairs for s in p}
    print(json.dumps(run(pairs, visits(args.files, Noise.read(args.noise), ids)), indent=2))
