"""Transit candidates that other people have published outside ExoFOP.

ExoFOP-TESS accepts community candidates only from refereed papers (policy read on
2026-12-13), so a candidate announced in a data deposit or a preprint is on neither the
TOI nor the CTOI list and a hunt that excludes only those lists "discovers" it again.
``published_candidates.csv`` holds the ones we know of; a signal that matches a row is
somebody else's candidate and must be credited to its DOI, not reported as new.

The table is short and hand-kept: before a signal is called new, search for its TIC
number and star names (Zenodo, arXiv, ADS) and add what turns up.
"""
from __future__ import annotations

import os
from functools import lru_cache

import pandas as pd

TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "published_candidates.csv")
# The same signal within 1 % in period, or at twice / half the published period.
PERIOD_TOLERANCE = 0.01


@lru_cache(maxsize=4)
def load(path: str = TABLE) -> pd.DataFrame:
    """The table; a missing or unreadable file raises (a hunt must not skip this check)."""
    table = pd.read_csv(path)
    missing = {"tic", "name", "period_d", "doi"} - set(table.columns)
    if missing:
        raise RuntimeError(f"{path} lacks the columns {sorted(missing)}")
    return table


def lookup(tic: int, period_d: float, path: str = TABLE) -> tuple[str, bool]:
    """Published candidates on this star: ``(description, same_signal)``.

    ``description`` lists every published candidate of the star ('' if none) and
    ``same_signal`` says whether one of them is this signal (same period, twice or half).
    A candidate at another period means the star is already someone's target and the new
    signal needs a look, but it is not the published one.
    """
    table = load(path)
    rows = table[table["tic"] == int(tic)]
    out, same_signal = [], False
    for _, r in rows.iterrows():
        ratio = float(period_d) / float(r["period_d"]) if period_d and r["period_d"] else float("nan")
        same = any(abs(ratio / k - 1.0) < PERIOD_TOLERANCE for k in (1.0, 2.0, 0.5))
        same_signal = same_signal or same
        out.append(f"{r['name']} (P={float(r['period_d']):.4f} d, doi:{r['doi']}" + ("" if same else ", other period") + ")")
    return "; ".join(out), same_signal
