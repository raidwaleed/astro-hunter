"""Retrieve small public inputs for a fresh run. No credentials or local survey files needed."""
import argparse
import csv
from time import sleep
from urllib.error import URLError, HTTPError
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
import tempfile

BASE = Path(__file__).resolve().parent
TAP = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
FPS = "https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID="
POS = "47.37202426,-69.07423262"
TABLES = {
    "epochs": (
        TAP + "-source=I/355/epphot&-c=" + POS + "&-c.rs=3&-out.all",
        "Source TransitID TimeG FG e_FG Gmag NG TimeBP FBP e_FBP BPmag TimeRP FRP "
        "e_FRP RPmag noisyFlag GrVFlag BPrVFlag RPrVFlag BPrFlag RPrFlag",
        48,
    ),
    "field": (
        TAP + "-source=I%2f355%2fepphot&-c=47.37202426+-69.07423262&-c.rs=1200"
        "&-out=Source%2cTimeG%2cFG%2ce_FG%2cGmag%2cGrVFlag%2cnoisyFlag%2cFBP%2cFRP"
        "%2cBPrVFlag%2cRPrVFlag&-out.add=_r&-out.max=150000",
        "_r Source TimeG FG e_FG Gmag GrVFlag noisyFlag",
        763,
    ),
    "vhs_frame": (
        TAP + "-source=II/367&-c=" + POS + "&-c.rs=300&-out.all&-out.max=5000",
        "SrcID FrameID Jap3 e_Jap3 Ksap3 e_Ksap3 JMJD KsMJD Jxi Jeta Ksxi Kseta "
        "Mclass Ksperrbits Jperrbits",
        328,
    ),
}
FILTERS = {"GaiaG": "GAIA/GAIA3.G", "W1": "WISE/WISE.W1", "W2": "WISE/WISE.W2"}


def download(url):
    req = Request(url, headers={"User-Agent": "Astro-Hunter-WDJ030929/1.0"})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=90) as response:
                return response.read()
        except (URLError, TimeoutError, ConnectionError) as exc:
            if attempt == 2 or (isinstance(exc, HTTPError) and exc.code < 500 and exc.code != 429):
                raise
            sleep(2 ** (attempt + 1))


def catalog(name, url, columns, count):
    # VizieR TSV begins with comments, then header, units and a dashed rule.
    lines = [line for line in download(url).decode("utf-8").splitlines()
             if line.strip() and not line.startswith("#")]
    if len(lines) < 4 or not lines[2].startswith("---"):
        raise ValueError(f"{name}: unexpected VizieR response")
    rows = csv.DictReader(lines[:1] + lines[3:], delimiter="\t")
    keys = columns.split()
    result = []
    for row in rows:
        if name == "vhs_frame" and (row["FrameID"].strip() != "472446408776"
                or not row["Ksap3"].strip() or not row["Jap3"].strip()):
            continue
        result.append([row[key].strip() for key in keys])
    if len(result) != count:
        raise ValueError(f"{name}: found {len(result)} rows, expected {count}. Check the release and selection.")
    return [keys] + result


def band(identifier):
    tree = ET.fromstring(download(FPS + identifier))
    params = {p.get("name"): p.get("value") for p in tree.findall(".//{*}PARAM")}
    if params.get("filterID") != identifier or params.get("WavelengthUnit") != "Angstrom":
        raise ValueError(f"Unexpected filter or wavelength units for {identifier}")
    values = [[cell.text.strip() for cell in row] for row in tree.findall(".//{*}TR")]
    if not values:
        raise ValueError(f"No transmission curve for {identifier}")
    return [["angstrom", "response"]] + values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--infrared", action="store_true", help="also get VHS and WISE inputs")
    args = parser.parse_args()
    out = BASE / "data"
    out.mkdir(exist_ok=True)
    names = ["epochs", "field", "GaiaG"]
    if args.infrared:
        names += ["W1", "W2", "vhs_frame"]
    for name in names:
        dest = out / (name + ".csv")
        if dest.exists():
            print("Keeping existing", dest.name)
            continue
        print("Fetching", name, flush=True)
        rows = catalog(name, *TABLES[name]) if name in TABLES else band(FILTERS[name])
        with tempfile.TemporaryDirectory(dir=out) as staging:
            tmp = Path(staging) / dest.name
            with tmp.open("w", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows(rows)
            tmp.rename(dest)
        print(name, len(rows)-1, "rows", flush=True)


if __name__ == "__main__":
    main()
