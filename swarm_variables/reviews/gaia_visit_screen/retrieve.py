"""Optional, explicit download from ESA Gaia DataLink. Requests are serial."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import URLError
import zipfile

from paired import read_pairs
from screen import read_rows, read_sample


def request_url(ids):
    params = dict(ID=",".join(ids), RELEASE="Gaia DR4",
                  RETRIEVAL_TYPE="EPOCH_PHOTOMETRY_CCD",
                  DATA_STRUCTURE="DATAMODEL_GAIA", FORMAT="csv", USE_ZIP_ALWAYS="true")
    return "https://gea.esac.esa.int/data-server/data?" + urlencode(params)


def batches(path, paired=False):
    if paired:
        groups = sorted(read_pairs(path), key=lambda pair: int(pair[0]))
    else:
        groups = [(s,) for s in sorted(read_sample(path), key=int)]
    count = 4 if paired else 8
    for start in range(0, len(groups), count):
        yield [sid for group in groups[start:start+count] for sid in group]


def fetch(ids, directory):
    digest = sha256(",".join(ids).encode()).hexdigest()[:20]
    path = directory / (digest + ".zip")
    part = directory / (digest + ".part.zip")
    if not path.exists():
        with urlopen(request_url(ids), timeout=180) as reply:
            buf = reply.read(50_000_001)
        if len(buf) > 50_000_000:
            raise ValueError("Unexpectedly large response")
        if not buf.startswith(b"PK"):
            raise ValueError("DataLink did not return a ZIP")
        part.write_bytes(buf)
        try:
            observed = {r["source_id"] for r in read_rows([part])}
            if observed != set(ids):
                raise ValueError("Incomplete or unexpected set of IDs")
            part.replace(path)
        finally:
            part.unlink(missing_ok=True)
    return dict(name=path.name, ids=ids, sha256=sha256(path.read_bytes()).hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest")
    p.add_argument("directory", type=Path)
    p.add_argument("--paired", action="store_true")
    p.add_argument("--download", action="store_true", help="Default only counts batches")
    args = p.parse_args()
    tasks = list(batches(args.manifest, args.paired))
    print(f"{len(tasks)} batches, {sum(map(len, tasks))} sources", flush=True)
    if not args.download:
        return
    args.directory.mkdir(parents=True, exist_ok=True)
    failed = 0
    records = []
    for i, ids in enumerate(tasks):
        try:
            meta = fetch(ids, args.directory)
        except (URLError, OSError, ValueError, KeyError, zipfile.BadZipFile) as err:
            failed += 1
            print(f"Batch {i+1} failed: {err}", flush=True)
            if failed >= 3:
                break
            time.sleep(20)
            continue
        failed = 0
        records.append(meta)
        print(f"Batch {i+1} ready", flush=True)
        time.sleep(1)
    if len(records) != len(tasks):
        raise SystemExit("Incomplete cohort. Retry later with the same input and directory.")
    (args.directory / "manifest.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
