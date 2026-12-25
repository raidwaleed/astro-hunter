"""Shared, polite access to the archives for many agents at once.

Every call is queued per host (file locks), retried, and cached on disk, so one hundred agents
do not repeat or crowd out each other's queries. A failed service raises ArchiveError: it is
never to be read as "nothing found".

    from tools import gaia, tap, vizier_cone, claims, epoch, qlp, cutout, get
"""
from __future__ import annotations

import fcntl
import glob
import hashlib
import io
import os
import re
import sys
import time

import numpy as np
import pandas as pd
import requests

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.environ.get("WOW_WORK", "/tmp/claude-0/s/692694774942/scratchpad/wow")
CACHE = os.path.join(WORK, "cache")
LOCKS = os.path.join(WORK, "locks")
QLP_CACHE = os.path.join(os.path.dirname(WORK), "cache")
for _d in (CACHE, LOCKS):
    os.makedirs(_d, exist_ok=True)

TAP = {
    "gaia": "https://gea.esac.esa.int/tap-server/tap",
    "irsa": "https://irsa.ipac.caltech.edu/TAP",
    "noirlab": "https://datalab.noirlab.edu/tap",
    "heasarc": "https://heasarc.gsfc.nasa.gov/xamin/vo/tap",
    "ned": "https://ned.ipac.caltech.edu/tap",
    "exoarchive": "https://exoplanetarchive.ipac.caltech.edu/TAP",
    "skymapper": "https://api.skymapper.nci.org.au/public/tap",
    "lofar": "https://vo.astron.nl/tap",
    "euclid": "https://eas.esac.esa.int/tap-server/tap",
}
SLOTS = {"gaia": 3, "vizier": 3, "mast": 4}
UA = {"User-Agent": "python-research-client"}


class ArchiveError(RuntimeError):
    """The archive did not answer. Never the same thing as an empty result."""


class _Slot:
    """One of N places in the queue for a host, shared by every process on this machine."""

    def __init__(self, host):
        self.host, self.n = host, SLOTS.get(host, 3)

    def __enter__(self):
        k = os.getpid()
        while True:
            f = open(os.path.join(LOCKS, f"{self.host}.{k % self.n}"), "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.f = f
                return self
            except BlockingIOError:
                f.close()
                k += 1
                time.sleep(0.4)

    def __exit__(self, *a):
        self.f.close()


def _cached(key, suffix):
    return os.path.join(CACHE, hashlib.sha1(key.encode()).hexdigest() + suffix)


def _save(path, data: bytes):
    tmp = f"{path}.{os.getpid()}"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def _db_down(body: bytes) -> bool:
    """VizieR answers HTTP 200 with an error page when its database is offline: a failure, not an empty result."""
    head = body[:6000]
    return b"#INFO" in head and any(m in head for m in (
        b"database is not currently reachable", b"No server is available", b"-- no connection"))


def get(url, params=None, host="web", tries=5, timeout=60, cache=True, ok404=False) -> bytes | None:
    """GET with queue, retries and disk cache. ok404=True returns None for a 404."""
    key = "GET " + url + repr(sorted((params or {}).items()))
    p = _cached(key, ".bin")
    if cache and os.path.exists(p):
        old = open(p, "rb").read()
        if not _db_down(old):
            return old
    err = None
    for k in range(tries):
        try:
            with _Slot(host):
                r = requests.get(url, params=params, timeout=timeout, headers=UA)
            if r.status_code == 404 and ok404:
                return None
            if r.ok and _db_down(r.content):
                err = "VizieR database not reachable"
                time.sleep(min(20, 2 * 2 ** k))
                continue
            if r.ok:
                if cache:
                    _save(p, r.content)
                return r.content
            err = f"HTTP {r.status_code}: {r.text[:200]}"
            if r.status_code in (400, 401, 403, 404):
                break
        except requests.RequestException as e:
            err = repr(e)[:200]
        time.sleep(min(20, 2 * 2 ** k))
    raise ArchiveError(f"{url}: {err}")


def tap(service, adql, big=False, budget_s=240, cache=True) -> pd.DataFrame:
    """Run ADQL. big=True uses an asynchronous job (needed for long or large Gaia queries).

    Source identifiers come back as int64. The time budget covers every retry together.
    """
    base = TAP[service]
    adql = " ".join(adql.split())
    p = _cached(f"TAP {service} {adql}", ".csv")
    if cache and os.path.exists(p):
        return _frame(open(p, "rb").read())
    end, err, k = time.time() + budget_s, None, 0
    while time.time() < end:
        try:
            with _Slot(service):
                raw = _async(base, adql, end) if big else _sync(base, adql, max(10, min(90, end - time.time())))
            d = _frame(raw)
            if cache:
                _save(p, raw)
            if service == "gaia" and not big and len(d) >= 2000:
                print(f"NOTE: {len(d)} rows from a synchronous query, which may be capped: use big=True", file=sys.stderr)
            if service == "gaia" and len(d) == 50000:
                print("WARNING: exactly 50000 rows, the anonymous limit: this table is cut short, split the query",
                      file=sys.stderr)
            return d
        except _BadQuery as e:
            raise ArchiveError(f"{service} rejected the query: {e}") from None
        except (requests.RequestException, ArchiveError) as e:
            err = repr(e)[:300]
        k += 1
        time.sleep(min(25, 2 * k + 1))
    raise ArchiveError(f"{service} did not answer within {budget_s} s: {err}")


class _BadQuery(Exception):
    pass


def _form(adql):
    return {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}


def _check(r):
    t = r.content[:4000].lstrip()
    if r.status_code in (429, 500, 502, 503, 504):
        raise ArchiveError(f"HTTP {r.status_code} (busy)")
    if r.status_code == 400 or (t[:1] == b"<" and b"ERROR" in t):
        raise _BadQuery(re.sub(r"<[^>]+>|\s+", " ", r.text)[:700])
    if not r.ok or t[:1] == b"<":
        raise ArchiveError(f"HTTP {r.status_code}")
    return r.content


def _sync(base, adql, t):
    return _check(requests.post(base + "/sync", data=_form(adql), timeout=t, headers=UA))


def _async(base, adql, end):
    s = requests.Session()
    s.headers.update(UA)
    r = s.post(base + "/async", data={**_form(adql), "PHASE": "RUN"}, timeout=60, allow_redirects=False)
    if r.status_code not in (302, 303):
        _check(r)
        raise ArchiveError(f"no job was created (HTTP {r.status_code})")
    job = r.headers["Location"]
    while time.time() < end:
        try:
            ph = s.get(job + "/phase", timeout=30).text.strip()
        except requests.RequestException:
            ph = ""
        if ph == "COMPLETED":
            for k in range(6):
                r = s.get(job + "/results/result", timeout=300)
                if r.ok:
                    return _check(r)
                time.sleep(3 * (k + 1))
            raise ArchiveError(f"result HTTP {r.status_code}")
        if ph in ("ERROR", "ABORTED"):
            raise _BadQuery(re.sub(r"<[^>]+>|\s+", " ", s.get(job + "/error", timeout=60).text)[:700])
        time.sleep(4)
    raise ArchiveError("job still running at the end of the time budget: raise budget_s or split the query")


def _frame(raw):
    d = pd.read_csv(io.BytesIO(raw), low_memory=False)
    d.columns = [c.lower() for c in d.columns]
    return d


def gaia(adql, big=False, **kw):
    return tap("gaia", adql, big=big, **kw)


def vizier_cone(ra, dec, r_arcsec=5, source=None):
    """{catalogue: title} with an entry near a position, from every VizieR catalogue (CfA mirror)."""
    q = {"-c": f"{ra:.6f} {dec:+.6f}", "-c.rs": str(r_arcsec), "-out.max": "3", "-out.meta": ""}
    if source:
        q["-source"] = source
    t = get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", q, host="vizier", timeout=90).decode("utf8", "replace")
    if "#" not in t:
        raise ArchiveError("VizieR gave no catalogue header")
    out, name = {}, None
    for ln in t.splitlines():
        if ln.startswith("#Name:"):
            name = ln[6:].strip()
        elif ln.startswith("#Title:") and name:
            out[name] = ln[7:].strip()
    return out


def vizier_rows(source, ra, dec, r_arcsec=5, maxrows=50):
    """Rows of one VizieR catalogue near a position, as text."""
    return get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", {"-source": source, "-c": f"{ra:.6f} {dec:+.6f}",
               "-c.rs": str(r_arcsec), "-out.max": str(maxrows), "-out.all": ""}, host="vizier", timeout=90).decode("utf8", "replace")


DR4_LISTS = ["gaia_exoplanet_candidates", "bh_two_body_orbit", "vari_compact_companion", "vari_planetary_transit",
             "vari_microlensing", "vari_eclipsing_binary", "vari_short_timescale", "vari_yso", "vari_agn",
             "vari_cepheid", "vari_rrlyrae", "vari_long_period_variable", "vari_rotation_modulation",
             "vari_flaring_star", "nss_two_body_orbit", "nss_acceleration_astro", "rvs_two_body_orbit",
             "nss_multiple_orbits", "science_alerts", "qso_candidates", "galaxy_candidates"]


def dr4_lists(source_id):
    """Which official Gaia DR4 result tables already hold this DR4 source."""
    q = " union all ".join(f"select '{t}' as tab, count(*) as n from gaiadr4.{t} where source_id={int(source_id)}" for t in DR4_LISTS)
    d = gaia(q)
    return {a: int(b) for a, b in zip(d.tab, d.n) if b}


def claims(ra, dec, dr4_id=None, names=(), r_arcsec=5):
    """First pass at 'has anyone listed this?'. Prints what answered and what did not.

    An empty answer here is NOT novelty: read the catalogues it names, then search the literature.
    """
    res = {"failed": []}
    try:
        res["vizier"] = vizier_cone(ra, dec, r_arcsec)
    except ArchiveError as e:
        res["failed"].append(f"vizier: {e}")
    if dr4_id:
        try:
            res["gaia_dr4_lists"] = dr4_lists(dr4_id)
        except ArchiveError as e:
            res["failed"].append(f"gaia: {e}")
    try:
        r = r_arcsec / 3600
        d = tap("ned", f"select prefname,prefphytype,ra,dec,z from NEDTAP.objdir where contains(point('J2000',ra,dec),circle('J2000',{ra},{dec},{r}))=1", budget_s=60)
        res["ned"] = d.values.tolist()
    except ArchiveError as e:
        res["failed"].append(f"ned: {e}")
    for n in names:
        try:
            j = requests.get("https://zenodo.org/api/records", params={"q": f'"{n}"', "size": 10}, timeout=40, headers=UA).json()
            res[f"zenodo {n}"] = [(h["id"], h["metadata"]["title"][:100]) for h in j["hits"]["hits"]]
        except Exception as e:
            res["failed"].append(f"zenodo {n}: {e!r}"[:200])
    res["not_checked_here"] = "SIMBAD (offline), TNS (blocks scripts), full text of papers"
    return res


DATALINK = "https://gea.esac.esa.int/data-server/data"


def epoch(source_ids, kind="EPOCH_PHOTOMETRY", release="Gaia DR4", fmt="csv", structure="DATAMODEL_STANDARD"):
    """Raw bytes (a zip or a table) of DR4 epoch products for up to 200 sources a call.

    kind: see BRIEF.md for the product names that work.
    """
    ids = ",".join(str(int(s)) for s in np.atleast_1d(source_ids))
    return get(DATALINK, {"ID": ids, "RETRIEVAL_TYPE": kind, "RELEASE": release, "DATA_STRUCTURE": structure,
                          "FORMAT": fmt, "VALID_DATA": "false"}, host="gaia", timeout=180)


def qlp(tic):
    """TESS full-frame light curve of one of the 55,739 cached K/M dwarfs: {sector: dict of arrays}, or None.

    t = BTJD in 10-minute bins; sap = raw, sys/det = detrended, sml/lag = small/large aperture, bkg = background.
    """
    f = glob.glob(os.path.join(QLP_CACHE, f"{int(tic) % 100:02d}", f"{int(tic)}.npz")) or glob.glob(os.path.join(QLP_CACHE, "*", f"{int(tic)}.npz"))
    if not f:
        return None
    d = np.load(f[0], allow_pickle=False)
    out = {}
    for k in d.files:
        if "_" in k:
            s, c = k.split("_", 1)
            out.setdefault(int(s), {})[c] = d[k]
    return out


def cutout(ra, dec, layer="ls-dr10", size=256, pixscale=0.262, out=None):
    """JPEG from the Legacy Surveys viewer (layers: ls-dr10, unwise-neo7, galex, sdss, hsc-dr3, vlass1.2 ...)."""
    b = get("https://www.legacysurvey.org/viewer/cutout.jpg", {"ra": ra, "dec": dec, "layer": layer, "size": size, "pixscale": pixscale}, host="legacy")
    if out:
        _save(out, b)
    return b
