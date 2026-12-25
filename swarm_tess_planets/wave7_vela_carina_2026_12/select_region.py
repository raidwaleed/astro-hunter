"""Wave 7 star list: the wave 6 cuts on a Milky Way region, any QLP sector 1-105, wave 6 stars left out.

usage: select_region.py GAIA_GLOB QLP_LIST_DIR CATALOG_DIR WAVE6_SEARCHED.csv.gz OUT.pkl
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wave6_hunt_2026_12"))
import select_targets as S  # noqa: E402

if __name__ == "__main__":
    gaia, lists, cats, done, out = sys.argv[1:6]
    S.NEW_SECTORS = range(1, S.LAST + 1)
    S.main(gaia, lists, cats, out)
    d = pd.read_pickle(out)
    k = d.tic.isin(pd.read_csv(done, usecols=["tic"]).tic)
    d = d[~k].reset_index(drop=True)
    d.to_pickle(out)
    print(f"{k.sum():>9,}  already searched in wave 6, left out\n{len(d):>9,}  to search")
