"""Within-visit Gaia DR4 screen. Python 3.10+, standard library only."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import io
from itertools import combinations
import math
from pathlib import Path
import statistics
import sys
import zipfile


CALIBRATION_SHA256 = "2e8f90e03759e85d6bfc24d1d1747be4862a850cf3ad1925d15a267742b99aa6"
ENDS = (0, 1, 2, 6, 7, 8)
SPLITS = tuple((a, tuple(i for i in ENDS if i not in a))
               for a in combinations(ENDS, 3) if 0 in a)


class Noise:
    """Additional per-CCD flux error. Linearly interpolate, clamp to endpoints."""
    def __init__(self, points):
        self.x, self.y = zip(*points)
        if (len(self.x) < 2 or any(b <= a for a, b in zip(self.x, self.x[1:]))
                or not all(map(math.isfinite, self.x + self.y)) or min(self.y) < 0):
            raise ValueError("Bad error table")

    @classmethod
    def read(cls, path):
        buf = Path(path).read_bytes()
        if hashlib.sha256(buf).hexdigest() != CALIBRATION_SHA256:
            raise ValueError("Different calibration file. Check the ESA version and line endings.")
        rows = csv.DictReader(io.StringIO(buf.decode("utf-8-sig")))
        return cls((float(r["gccd_mag"]), float(r["AdditionalFluxError"])) for r in rows)

    def __call__(self, m):
        j = bisect_right(self.x, m)
        if j == 0:
            return self.y[0]
        if j == len(self.x):
            return self.y[-1]
        w = (m - self.x[j - 1]) / (self.x[j] - self.x[j - 1])
        return self.y[j - 1] + w * (self.y[j] - self.y[j - 1])


@dataclass(frozen=True)
class Hit:
    delta_mag: float
    z: float
    min_z: float
    min_mag: float

    @property
    def strict(self):
        return abs(self.delta_mag) >= 0.20 and self.min_z > 4


@dataclass(frozen=True)
class Visit:
    day: float
    routine: bool
    mag: tuple
    flux: tuple
    var: tuple


def vec(row, name):
    fields = row[name].strip().strip("()").split(",")
    return tuple(float(s) if s.strip().lower() not in ("", "null") else math.nan
                 for s in fields)


def parse(row, noise):
    """Return an eligible Visit or None. Flag arrays start with the sky mapper."""
    photo = vec(row, "phot_ccd_proc_flags")[1:10]
    flags = vec(row, "ccd_proc_flags")[1:10]
    if len(photo) != 9 or any(photo) or len(flags) != 9:
        return None
    if any(not f.is_integer() or int(f) & 64 for f in flags):
        return None
    t, m, y, e = (vec(row, "af_" + k) for k in ("obs_time", "mag", "flux", "flux_error"))
    if any(len(v) != 9 or not all(map(math.isfinite, v)) for v in (t, m, y, e)):
        return None
    if min(y + e) <= 0 or any(b <= a for a, b in zip(t, t[1:])):
        return None
    if not 38 <= 86400 * (t[-1] - t[0]) <= 40:
        return None
    var = tuple(s * s + noise(g) ** 2 for s, g in zip(e, m))
    routine = flags[0] in (0, 8192) and not any(flags[1:])
    return Visit(sum(t) / 9, routine, m, y, var)


def contrast(visit, left, right):
    def group(idx):
        n = len(idx)
        return (sum(visit.flux[k] for k in idx) / n,
                sum(visit.var[k] for k in idx) / n**2,
                statistics.median(visit.mag[k] for k in idx))

    a, va, ma = group(left)
    b, vb, mb = group(right)
    return (b - a) / math.sqrt(va + vb), mb - ma


def screen(visit, split=SPLITS[0]):
    """Require each signed statistic to survive all six one-endpoint omissions."""
    left, right = split
    z, d = contrast(visit, left, right)
    if abs(z) <= 3 or abs(d) < 0.10:
        return None
    mz, md = abs(z), abs(d)
    for removed in ENDS:
        zi, di = contrast(visit, [k for k in left if k != removed],
                          [k for k in right if k != removed])
        if abs(zi) <= 3 or abs(di) < 0.10 or zi * z <= 0 or di * d <= 0:
            return None
        mz, md = min(mz, abs(zi)), min(md, abs(di))
    return Hit(d, z, mz, md)


def read_rows(paths):
    """Stream the archive's Gaia-model CSV or zipped CSV without extracting files."""
    for path in map(Path, paths):
        if path.suffix.lower() == ".zip":
            with zipfile.ZipFile(path) as archive:
                for name in archive.namelist():
                    if not name.lower().endswith(".csv"):
                        raise ValueError(f"Unexpected ZIP member {name}")
                    with archive.open(name) as data:
                        yield from csv.DictReader(io.TextIOWrapper(data, encoding="utf-8-sig"))
        else:
            with path.open(encoding="utf-8-sig", newline="") as data:
                yield from csv.DictReader(data)


def visits(paths, noise, expected):
    """Reject duplicate keys, unlisted sources and incomplete cohort retrievals."""
    seen, observed = set(), set()
    for r in read_rows(paths):
        sid, tid = r["source_id"], r["transit_id"]
        if sid not in expected or not tid.isdecimal() or (sid, tid) in seen:
            raise ValueError(f"Unexpected or duplicate transit {sid}, {tid}")
        seen.add((sid, tid))
        observed.add(sid)
        yield sid, tid, parse(r, noise)
    missing = set(expected) - observed
    if missing:
        raise ValueError(f"No records returned for {len(missing)} requested sources")


def read_sample(path):
    sample = {}
    for r in read_rows([path]):
        sid = r["source_id"]
        if not sid.isdecimal() or sid in sample or r["safe"] not in ("0", "1"):
            raise ValueError("Invalid or duplicate sample entry")
        sample[sid] = r["safe"] == "1"
    if not sample:
        raise ValueError("Empty manifest")
    return sample


def summarize(stream, sample, mixed=False):
    counts = defaultdict(Counter)
    hits = defaultdict(list)
    for sid, tid, v in stream:
        if v is None:
            continue
        counts[sid]["clean"] += 1
        counts[sid]["routine"] += v.routine
        h = screen(v)
        if h:
            hits[sid].append((v.routine, h))
        if mixed:
            for j, split in enumerate(SPLITS[1:], 1):
                counts[sid][j] += screen(v, split) is not None
    primary = {s for s in sample if counts[s]["clean"] >= 10}
    quality = {s for s in sample if sample[s] and counts[s]["routine"] >= 10}
    for name, sel in [("clean", primary), ("routine", quality)]:
        for cut in ("base", "min_z_gt4", "mag_ge0.20", "both"):
            passing = [(s, h) for s in sel for routine, h in hits[s]
                       if (name == "clean" or routine)
                       and (cut not in ("mag_ge0.20", "both") or abs(h.delta_mag) >= .20)
                       and (cut not in ("min_z_gt4", "both") or h.min_z > 4)]
            fades = sum(h.delta_mag > 0 for s, h in passing)
            yield (name, cut, len(sel), sum(counts[s][name] for s in sel),
                   len({s for s, h in passing}), len(passing), fades, len(passing) - fades)
    if mixed:
        for j in range(1, len(SPLITS)):
            n = [counts[s][j] for s in primary]
            yield ("clean", f"mixed_{j}", len(primary), sum(counts[s]["clean"] for s in primary),
                   sum(x > 0 for x in n), sum(n), "", "")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("noise", help="Unmodified ESA AdditionalErrorsGccd.csv")
    p.add_argument("sample", help="CSV with source_id,safe")
    p.add_argument("files", nargs="+", help="DataLink CSV or ZIP archives")
    p.add_argument("--mixed", action="store_true", help="Also evaluate nine mixed partitions")
    args = p.parse_args()
    sample = read_sample(args.sample)
    rows = visits(args.files, Noise.read(args.noise), sample)
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("selection,cut,stars,visits,hit_stars,hits,fades,rises".split(","))
    out.writerows(summarize(rows, sample, args.mixed))


if __name__ == "__main__":
    main()
