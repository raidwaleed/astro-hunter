"""Audit the tabulated results without raw images, downloads or third-party packages."""
from collections import Counter
import csv
from math import fsum, hypot, isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = "3536"  # Legacy Surveys DR10 object in brick 0474m690


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def near(actual, expected, label, tol=1e-6):
    require(isclose(float(actual), float(expected), rel_tol=0, abs_tol=tol),
            f"{label}: {actual} vs {expected}")


def index(data, field):
    result = {r[field]: r for r in data}
    require(len(result) == len(data), f"duplicate {field}")
    return result


def spherex():
    summaries = index(rows("scores.csv"), "sample")
    sets = {}
    for name, path, total, good in [("first", "original.csv", 72, 70),
                                    ("hold", "individual.csv", 96, 91)]:
        frames = rows(path)
        usable = index([r for r in frames if r["status"] == "OK"], "frame")
        geom = index(rows(name + "_geometry.csv"), "frame")
        require(len(frames) == total and len(usable) == good, "SPHEREx counts")
        require(geom.keys() == usable.keys(), "SPHEREx frame mismatch")
        for key, row in geom.items():
            near(row["old_delta"], usable[key]["observed_improvement"], key)
        sets[name] = list(geom.values())
    sets["combined"] = sets["first"] + sets["hold"]
    for name, records in sets.items():
        old = fsum(float(r["old_delta"]) for r in records)
        center = fsum(float(r["center_delta"]) for r in records)
        surface = rows(name + "_map.csv")
        # Maximize each hypothesis separately before differencing.
        profile = (max(float(r["move"]) for r in surface)
                   - max(float(r["fixed"]) for r in surface))
        for field, value in [("old", old), ("center", center), ("profile", profile)]:
            near(value, summaries[name][field], name + " " + field)
        print(f"SPHEREx {name} (N={len(records)})  J2016 {old:+.4f}  "
              f"J2025.8 {center:+.4f}  offset fit {profile:+.4f}")
    original_dates = [float(r["mjd"]) for r in rows("original.csv")]
    separated = [r for r in sets["hold"]
                 if min(abs(float(r["mjd"]) - t) for t in original_dates) > 1]
    require(len(separated) == 10, "one-day separation count")
    near(fsum(float(r["old_delta"]) for r in separated),
         summaries["hold_gap_24h"]["old"], "one-day separation score")
    print(f"More than a day from all original exposures: {len(separated)} / 91")


def wise():
    original = rows("wise/selection.csv")
    extra = rows("fresh/selection.csv")
    require(Counter(r["status"] for r in original) ==
            {"used": 166, "excluded": 8, "unavailable": 134}, "first WISE selection")
    require(Counter(r["status"] for r in extra) ==
            {"used": 86, "rejected": 5, "missing": 57}, "extra WISE selection")
    def visits(table):
        return {Path(r["path"]).stem.rsplit("-", 1)[0] for r in table}
    require(visits(original).isdisjoint(visits(extra)), "reused WISE visits")
    base = index([r for r in rows("wise/extended.csv")
                  if r["band"] == "1" and r["aperture"] == "normal"], "objid")
    target = base.pop(TARGET)
    require(Counter(r["group"] for r in base.values()) ==
            {"star": 22, "extended": 24}, "control types")
    for k in ("forward", "reverse"):
        best = max(float(r[k]) for r in base.values())
        require(float(target[k]) > best, "W1 control ranking")
        print(f"W1 {k}  target {float(target[k]):+.2f}  largest control {best:+.2f}")
    bands = index([r for r in rows("wise/bandtest.csv")
                   if r["scene"] == "empirical" and float(r["scale"]) == 1], "band")
    def score(band):
        return float(bands[band]["exact_minus_static"])
    separate = score("W1") + score("W2")
    near(score("joint"), float(bands["joint"]["exact_W1"]) +
         float(bands["joint"]["exact_W2"]), "joint model")
    print(f"Gaia-centered score  W1 {score('W1'):+.2f}  W2 {score('W2'):+.2f}  "
          f"separate sum {separate:+.2f}  shared position {score('joint'):+.2f}")


def seasons():
    data = rows("fresh/season_sensitivity.csv")
    # Project the two fitted centroids onto the proper-motion unit vector.
    px, py = 29.231, 55.675
    def project(e, n):
        return (e * px + n * py) / hypot(px, py)
    def along(r):
        return project(float(r["E1"]) - float(r["E0"]),
                       float(r["N1"]) - float(r["N0"]))
    for r in data:
        near(along(r), r["along"], "centroid projection")
        near(project(float(r["expE"]), float(r["expN"])), r["expected"], "Gaia")
    def sample(tag):
        return index([r for r in data if r["test"] == tag], "objid")
    may, nov = sample("May_no2022"), sample("November")
    require(may.keys() == nov.keys() and len(may) == 47, "matched control IDs")
    for tag in ("all", "May_no2022", "November"):
        r = sample(tag)[TARGET]
        print(f"W1 {tag} ({r['n0']} + {r['n1']})  "
              f"expected {float(r['expected']):+.3f}  fitted {along(r):+.3f} arcsec  "
              f"score {float(r['score']):+.3f}")
    delta = {i: abs(along(may[i]) - along(nov[i])) for i in may}
    gap = delta.pop(TARGET)
    stable = [i for i in delta if may[i]["edge"] == nov[i]["edge"] == "False"]
    require(may[TARGET]["edge"] == nov[TARGET]["edge"] == "False", "target boundary")
    n = sum(d >= gap for d in delta.values())
    m = sum(delta[i] >= gap for i in stable)
    require((n, m, len(stable)) == (6, 4, 39), "seasonal comparison")
    print(f"Absolute seasonal gap {gap:.4f} arcsec  "
          f"controls at least as large {n}/{len(delta)}  interior fits {m}/{len(stable)}")
    trials = index([r for r in rows("fresh/positions.csv")
                    if r["objid"] == TARGET and r["scene"] == "empirical"], "subset")
    near(trials["new"]["score"], sample("all")[TARGET]["score"], "new W1 score")
    print(f"Off-center W1 subset  score {float(trials['edges']['score']):+.3f}")


if __name__ == "__main__":
    spherex()
    wise()
    seasons()
    print("Table checks passed. This does not validate the image fits or establish common motion.")

