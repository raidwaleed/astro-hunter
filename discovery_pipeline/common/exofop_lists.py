"""Load the ExoFOP-TESS TOI and cTOI tables, failing closed.

Hunts exclude stars that already carry a TOI or cTOI.  If a list silently fails to load, the
known objects come back as "new" signals and crowd the uncatalogued ones out of every
shortlist (a December 2026 run lost the whole TOI list to a 40 s download deadline this way).
So a list that cannot be loaded, or comes back truncated, stops the run.

Policy, the same for every caller:

1. use a cached copy if it is younger than ``max_age_days`` and holds ``min_tics`` stars;
2. otherwise download it, three tries with a 120 s read timeout and growing pauses, and save
   the result as the new cache;
3. raise ``RuntimeError`` if neither gives a table with a TIC column and ``min_tics`` stars.
"""

from __future__ import annotations

import os
import time
from io import StringIO

import pandas as pd
import requests

TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"
CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=ctoi&output=csv"
MIN_TICS = 1000
MAX_AGE_DAYS = 7.0
TRIES = 3


def tic_column(df: pd.DataFrame):
    """Name of the TIC column of an ExoFOP table, or None."""
    return next((c for c in df.columns if "TIC" in str(c).upper()), None)


def tics_of(df: pd.DataFrame) -> set:
    col = tic_column(df)
    if col is None:
        return set()
    return set(pd.to_numeric(df[col], errors="coerce").dropna().astype(int))


def load_exofop_table(name, url, cache_path, session=None, min_tics=MIN_TICS,
                      max_age_days=MAX_AGE_DAYS, tries=TRIES, pause_s=5.0, read_timeout=120):
    """Return ``(table, tic_set, source)`` for one ExoFOP list, or raise ``RuntimeError``."""
    last_err = None
    if cache_path and os.path.exists(cache_path) and \
            (time.time() - os.path.getmtime(cache_path)) < max_age_days * 86400:
        try:
            df = pd.read_csv(cache_path, low_memory=False)
            tics = tics_of(df)
            if len(tics) >= min_tics:
                return df, tics, f"cache {cache_path}"
            last_err = f"cache holds only {len(tics)} TICs"
        except Exception as e:  # unreadable cache: download instead
            last_err = e
    get = session.get if session is not None else requests.get
    for attempt in range(tries):
        try:
            r = get(url, timeout=(15, read_timeout))
            r.raise_for_status()
            df = pd.read_csv(StringIO(r.text), low_memory=False)
            if tic_column(df) is None:
                last_err = "no TIC column in the downloaded table"
            else:
                tics = tics_of(df)
                if len(tics) >= min_tics:
                    if cache_path:
                        try:
                            os.makedirs(os.path.dirname(os.path.abspath(cache_path)), exist_ok=True)
                            df.to_csv(cache_path, index=False)
                        except OSError:
                            pass  # an unwritable cache does not make the list wrong
                    return df, tics, "network"
                last_err = f"only {len(tics)} TICs (truncated?)"
        except Exception as e:
            last_err = e
        if attempt < tries - 1:
            time.sleep(pause_s * (attempt + 1))
    raise RuntimeError(f"could not load the ExoFOP {name} list ({last_err}); refusing to run without it")


def load_known_tics(cache_dir, session=None, log=print, **kw) -> set:
    """TIC numbers of every TOI and cTOI host; caches next to the caller's outputs."""
    known = set()
    for name, url in (("TOI", TOI_URL), ("cTOI", CTOI_URL)):
        cache = os.path.join(cache_dir, f"exofop_{name.lower()}_cache.csv") if cache_dir else None
        _, tics, src = load_exofop_table(name, url, cache, session=session, **kw)
        known |= tics
        if log:
            log(f"    Loaded {len(tics)} {name} TIC IDs ({src}).")
    return known
