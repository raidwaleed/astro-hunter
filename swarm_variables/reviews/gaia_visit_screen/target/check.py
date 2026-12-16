"""Check the archived transit, field subtraction and rankings. Python 3.10+."""
import argparse
import csv
from math import isclose
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
SID = "4646377710523903104"
TID = "99106387539977112"


def rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def vector(row, name):
    return [float(x) for x in row[name].strip("()").split(",")]


def check(noise=None, archive=None):
    if not __debug__:
        raise RuntimeError("Run without optimization to enable assertions")
    row, = rows("transit.csv")
    assert (row["source_id"], row["transit_id"]) == (SID, TID)
    t = vector(row, "af_obs_time")
    g = vector(row, "af_mag")
    assert len(t) == len(g) == 9 and all(x < y for x, y in zip(t, t[1:]))
    dt = (t[7] - t[1]) * 86400
    span = (t[8] - t[0]) * 86400
    values = [median(g[k] for k in (6, 7, 8) if k != omit)
              - median(g[k] for k in (0, 1, 2) if k != omit)
              for omit in (-1, 0, 1, 2, 6, 7, 8)]
    assert isclose(values[0], .227432) and isclose(min(values), .1786745)
    assert abs(dt - 29.1607022) < 1e-6 and abs(span - 38.8731345) < 1e-6
    print(f"Sampling interval {dt:.4f} s, change {values[0]:+.6f} mag")

    field = [r for r in rows("field.csv") if r["status"] == "measured"]
    assert len(field) == 6
    assert all(abs(float(r["separation_s"])) <= 11 and float(r["bp_rp"]) > -.06123
               and ((int(r["tid"]) >> 12) & 31) == ((int(TID) >> 12) & 31) for r in field)
    all_visits = rows("visits.csv")
    kept = [r for r in all_visits if r["kept"] == "1"]
    assert len(all_visits) == len({r["transit_id"] for r in all_visits}) == 47
    assert len(kept) == 39
    assert all((int(r["n"]) >= 3) == (r["kept"] == "1") for r in all_visits)
    selected, = [r for r in kept if r["transit_id"] == TID]
    assert isclose(float(selected["six_detectors_target"]), values[0])
    assert isclose(float(selected["gaia_4CCD_target"]), (g[7]+g[8]-g[1]-g[2])/2)
    for item in rows("extractions.csv"):
        key = item["measure"]
        raw = float(selected[key + "_target"])
        controls = [float(r[key]) for r in field]
        corrected = raw - median(controls)
        jack = [raw - median(controls[:i] + controls[i+1:]) for i in range(len(controls))]
        assert isclose(corrected, float(item["value"]))
        assert isclose(min(jack), float(item["drop_min"]))
        assert isclose(max(jack), float(item["drop_max"]))
        for r in kept:
            assert isclose(float(r[key + "_target"]) - float(r[key + "_median"]),
                           float(r[key]), abs_tol=1e-9)
        assert isclose(corrected, float(selected[key]))
        rank = 1 + sum(float(r[key]) > corrected + 1e-10 for r in kept)
        assert rank == int(item["rank_fade"])
        print(f"{key}: {corrected:+.6f} mag, rank {rank} of {len(kept)}")
    if archive and not noise:
        raise ValueError("Provide --noise with --archive")
    if noise:
        sys.path.insert(0, str(HERE.parent))
        import screen
        table = screen.Noise.read(noise)
        hit = screen.screen(screen.parse(row, table))
        assert hit and abs(hit.min_z - 4.66600112) < 1e-7
        print(f"Minimum |z| = {hit.min_z:.6f}")
        if archive:
            data = list(screen.visits([archive], table, {SID}))
            good = {tid: v for sid, tid, v in data if v is not None}
            assert len(data) == 87 and set(good) == {r["transit_id"] for r in all_visits}
            assert [tid for tid, v in good.items() if screen.screen(v)] == [TID]
            assert screen.screen(good[TID]) == hit
            print("One trigger among 47 eligible visits from 87 rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--noise")
    parser.add_argument("--archive")
    check(**vars(parser.parse_args()))
