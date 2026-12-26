"""A star's TESS light-curve files, found without the MAST search service.

The search service (CAOM, ``Mast.Caom.Filtered``) is the part of MAST that stops answering
under load.  On 2026-12-13 it went from under a second to 18 s and then to no answer within
90 s, twice in one afternoon, while file downloads, the TIC catalogue and TESSCut kept
answering in under half a second.  A hunt that cannot list a star's sectors cannot judge it.

The files themselves sit at fixed paths on the static archive, so the search can be replaced:

* which sectors hold the star: the TESSCut sector look-up (one request);
* 2-minute light curves: the directory of the star in each sector (its listing names the file,
  whose time stamp differs from sector to sector);
* full-frame-image light curves (TESS-SPOC, then QLP): the file name is fixed, so asking for
  the file's headers says whether it exists.

A 404 means "not there".  Any other failure raises: "the archive did not answer" must never be
read as "no data".  The functions return what the hunter's CAOM look-ups return, with the same
``mast:`` URIs, so the download code does not change.
"""
from __future__ import annotations

import re
import time

STATIC_ARCHIVE = "https://archive.stsci.edu"
TESSCUT_SECTOR_URL = "https://mast.stsci.edu/tesscut/api/v0.1/sector"
TIMEOUT = (10, 30)
_TWO_MIN_FILE = re.compile(r'href="(tess\d+-s\d{4}-\d{16}-\d{4}-s_lc\.fits)"')


def ffi_cadence_s(sector: int) -> float:
    """Cadence of a sector's full-frame images, and of the light curves cut from them."""
    return 1800.0 if sector <= 26 else (600.0 if sector <= 55 else 200.0)


def static_paths(tic: int, sector: int) -> tuple[str, str, str]:
    """(2-minute directory, TESS-SPOC file, QLP file) of a star in a sector, relative to the archive."""
    t = f"{int(tic):016d}"
    d = "/".join(t[i:i + 4] for i in range(0, 16, 4))
    s = f"s{int(sector):04d}"
    return (f"missions/tess/tid/{s}/{d}/",
            f"hlsps/tess-spoc/{s}/target/{d}/hlsp_tess-spoc_tess_phot_{t}-{s}_tess_v1_lc.fits",
            f"hlsps/qlp/{s}/{d}/hlsp_qlp_tess_ffi_{s}-{t}_tess_v01_llc.fits")


def _retry(fn, attempts: int = 3, wait: float = 2.0):
    last = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as exc:  # a network service: any failure is worth one more try
            last = exc
            if i + 1 < attempts:
                time.sleep(wait * (i + 1))
    raise last


def observed_sectors(sess, ra: float, dec: float) -> list[int]:
    """Sectors whose full-frame images hold a J2000 position, oldest first."""
    def call():
        r = sess.get(TESSCUT_SECTOR_URL, params={"ra": f"{ra:.6f}", "dec": f"{dec:.6f}"}, timeout=TIMEOUT)
        r.raise_for_status()
        return sorted({int(x["sector"]) for x in r.json()["results"]})
    return _retry(call)


def _listing(sess, path: str):
    """Text of a directory listing, or None when the directory does not exist."""
    def call():
        r = sess.get(f"{STATIC_ARCHIVE}/{path}", timeout=TIMEOUT)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return r.text
    return _retry(call)


def _exists(sess, path: str) -> bool:
    def call():
        r = sess.head(f"{STATIC_ARCHIVE}/{path}", timeout=TIMEOUT, allow_redirects=True)
        if r.status_code == 404:
            return False
        r.raise_for_status()
        return True
    return _retry(call)


def spoc_sectors(sess, tic: int, sectors) -> list[tuple[int, str]]:
    """2-minute SPOC light curves in the given sectors: [(sector, uri)], newest first.

    The 20-second files in the same directory (``-a_fast-lc.fits``) are left out, as in the
    hunter's CAOM look-up.
    """
    out = []
    for sec in sectors:
        names = _TWO_MIN_FILE.findall(_listing(sess, static_paths(tic, sec)[0]) or "")
        if names:
            out.append((int(sec), "mast:TESS/product/" + max(names)))
    return sorted(out, reverse=True)


def ffi_sectors(sess, tic: int, sectors) -> dict[int, tuple[str, str, float]]:
    """Full-frame-image light curves in the given sectors: {sector: (uri, kind, cadence_s)}.

    TESS-SPOC is preferred to QLP where both exist, as in the hunter's CAOM look-up.
    """
    out = {}
    for sec in sectors:
        _, spoc, qlp = static_paths(tic, sec)
        for path, kind in ((spoc, "TESS-SPOC"), (qlp, "QLP")):
            if _exists(sess, path):
                out[int(sec)] = ("mast:HLSP/" + path[len("hlsps/"):], kind, ffi_cadence_s(int(sec)))
                break
    return out
