"""QLP full-frame light curves: locate, stream, clean and bin to 10 minutes (nothing raw is kept)."""
from __future__ import annotations

import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import numpy as np
import requests
from astropy.io import fits

BIN_D = 10.0 / 1440.0
_LOCAL = threading.local()
THREADS = 4
_POOL = {}  # one pool per process, so connections are reused from star to star


class ArchiveError(RuntimeError):
    """The archive did not answer: never to be read as 'no data'."""


def url(tic: int, sector: int) -> str:
    x = f"{int(tic):016d}"
    d = "/".join(x[i:i + 4] for i in range(0, 16, 4))
    return (f"https://archive.stsci.edu/hlsps/qlp/s{sector:04d}/{d}/"
            f"hlsp_qlp_tess_ffi_s{sector:04d}-{x}_tess_v01_llc.fits")


def _session():
    if not hasattr(_LOCAL, "s"):
        _LOCAL.s = requests.Session()
    return _LOCAL.s


def get(u: str, tries: int = 6) -> bytes | None:
    last = None
    for k in range(tries):
        try:
            r = _session().get(u, timeout=(15, 60))
            if r.status_code == 404:
                return None
            if r.status_code == 200 and len(r.content) == int(r.headers.get("Content-Length", len(r.content))):
                return r.content
            last = r.status_code
        except requests.RequestException as exc:
            last = exc
        time.sleep(min(30, 1.5 * 2 ** k))
    raise ArchiveError(f"{u}: {last}")


def binned(b: bytes) -> tuple[dict, dict]:
    """One sector -> header values and 10-minute means of each flux column (relative flux, NaN-free)."""
    with fits.open(BytesIO(b), memmap=False) as h:
        hd, d = h[0].header, h[1].data
        n = {c.upper(): c for c in d.columns.names}
        det = "DET_FLUX" if "DET_FLUX" in n else "KSPSAP_FLUX"
        pick = dict(sap="SAP_FLUX", sys="SYS_RM_FLUX", det=det, sml=det + "_SML", lag=det + "_LAG", bkg="SAP_BKG")
        t = np.asarray(d["TIME"], float)
        q = np.asarray(d["QUALITY"])
        cols = {k: np.asarray(d[n[v]], float) for k, v in pick.items() if v in n}
        meta = {k: hd.get(v) for k, v in dict(tic="TICID", sector="SECTOR", cam="CAMERA", ccd="CCD", tmag="TESSMAG",
                                              teff="TEFF", rad="RADIUS", ra="RA_OBJ", dec="DEC_OBJ").items()}
    ok = np.isfinite(t) & (q == 0) & np.isfinite(cols["det"]) & np.isfinite(cols["sap"])
    if ok.sum() < 200:
        return meta, {}
    t = t[ok]
    idx = np.floor(t / BIN_D).astype(np.int64)
    u, inv, cnt = np.unique(idx, return_inverse=True, return_counts=True)
    out = {"t": np.bincount(inv, t) / cnt}
    for k, v in cols.items():
        v = v[ok]
        if k != "bkg":
            v = v / np.nanmedian(v)
        g = np.isfinite(v)
        c = np.bincount(inv[g], minlength=len(u))
        with np.errstate(invalid="ignore", divide="ignore"):
            out[k] = (np.bincount(inv[g], v[g], minlength=len(u)) / c).astype(np.float32)
    # a bin holding half the usual number of cadences or fewer is kept only for 30-min data
    full = np.median(cnt)
    keep = cnt > 0.5 * full
    return meta, {k: v[keep] for k, v in out.items()}


def load_star(tic: int, sectors, cache: str | None = None) -> tuple[dict, list[dict]]:
    """All sectors of a star, oldest first; cached as one small .npz of binned arrays."""
    path = os.path.join(cache, f"{tic % 100:02d}", f"{tic}.npz") if cache else None
    if path and os.path.exists(path):
        z = np.load(path)
        m = z["meta"]
        segs = []
        for s in z["sectors"]:
            segs.append({"sector": int(s), **{k.split("_", 1)[1]: z[k] for k in z.files if k.startswith(f"{s}_")}})
        return dict(tmag=float(m[0]), teff=float(m[1]), rad=float(m[2]), ra=float(m[3]), dec=float(m[4])), segs
    meta, segs = {}, []
    if os.getpid() not in _POOL:
        _POOL[os.getpid()] = ThreadPoolExecutor(THREADS)
    for s, b in zip(sectors, _POOL[os.getpid()].map(lambda s: get(url(tic, s)), sectors)):
        if b is None:
            continue
        m, a = binned(b)
        meta = meta or m
        if a:
            segs.append({"sector": int(s), **a})
    f = lambda k: float(meta.get(k)) if meta.get(k) not in (None, "") else np.nan  # noqa: E731
    out = {k: f(k) for k in ("tmag", "teff", "rad", "ra", "dec")}
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        arr = {f"{g['sector']}_{k}": v for g in segs for k, v in g.items() if k != "sector"}
        tmp = path + f".{os.getpid()}.{threading.get_ident()}.npz"
        np.savez(tmp, meta=np.array(list(out.values())), sectors=np.array([g["sector"] for g in segs], int), **arr)
        os.replace(tmp, path)
    return out, segs
