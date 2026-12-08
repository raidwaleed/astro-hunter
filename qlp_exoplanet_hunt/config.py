"""Configuration and isolated runtime environment for qlp_exoplanet_hunt."""

from __future__ import annotations

import os
from pathlib import Path

HUNT_ROOT = Path(__file__).resolve().parent
DATA_DIR = HUNT_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
TESSCUT_DIR = DATA_DIR / "tesscut"
PLOTS_DIR = HUNT_ROOT / "plots"
DOSSIERS_DIR = HUNT_ROOT / "dossiers"
CHECKPOINT_DIR = DATA_DIR / "checkpoints"
RUNTIME_CACHE_DIR = HUNT_ROOT / ".cache"

MAX_WORKERS = 8
QUALITY_BITMASK = 17087

SIMBAD_TAP_URL = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_ENDPOINTS = (
    "https://gea.esac.esa.int/tap-server/tap/sync",
    "https://datalab.noirlab.edu/tap/sync",
    "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
)

EXOFOP_TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"
EXOFOP_CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=id&output=csv"
EXOFOP_TARGET_URL = "https://exofop.ipac.caltech.edu/tess/target.php?id={tic_id}"

EXTRA_EXCLUDE_TICS = frozenset({
    419729543,
    108882149,
    140889464,
    55602946,
    269762258,
    32431480,
    311925584,
})

LMC_CORE_BOUNDS = {
    "ra_min": 72.0,
    "ra_max": 89.0,
    "dec_min": -73.0,
    "dec_max": -65.0,
}

# Southern Continuous Viewing Zone (SCVZ) tiles covering RA [60, 120], Dec [-76, -56]
# while avoiding the crowded LMC core RA [72, 89], Dec [-73, -65].
SCVZ_TILES = [
    {"name": "scvz_west", "ra": [60.0, 72.0], "dec": [-76.0, -56.0]},
    {"name": "scvz_east", "ra": [89.0, 120.0], "dec": [-76.0, -56.0]},
    {"name": "scvz_north_mid", "ra": [72.0, 89.0], "dec": [-65.0, -56.0]},
    {"name": "scvz_south_mid", "ra": [72.0, 89.0], "dec": [-76.0, -73.0]},
]

# Northern Continuous Viewing Zone (NCVZ) tile for fallback/expansion runs (e.g. S85/S86).
NCVZ_TILES = [
    {"name": "ncvz_main", "ra": [240.0, 300.0], "dec": [56.0, 76.0]},
]

PRIMARY_SECTORS = [97, 98]
FALLBACK_SOUTHERN_SECTORS = [94, 99, 100]
FALLBACK_NCVZ_SECTORS = [85, 86]


def configure_environment() -> dict[str, str]:
    """Configure writable cache directories strictly inside qlp_exoplanet_hunt/.cache."""
    env_dirs = {
        "MPLCONFIGDIR": RUNTIME_CACHE_DIR / "mpl",
        "ASTROPY_CACHE_DIR": RUNTIME_CACHE_DIR / "astropy",
        "XDG_CACHE_HOME": RUNTIME_CACHE_DIR / "xdg",
        "LIGHTKURVE_CACHE_DIR": RUNTIME_CACHE_DIR / "lightkurve",
    }
    configured: dict[str, str] = {}
    for var, path in env_dirs.items():
        path.mkdir(parents=True, exist_ok=True)
        path_str = str(path)
        os.environ[var] = path_str
        configured[var] = path_str
    return configured


def ensure_max_workers(n: int) -> int:
    """Validate thread/process pool concurrency against the hard MAST cap (1 <= n <= 8)."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError(f"max_workers must be an integer between 1 and {MAX_WORKERS}, got {n!r}")
    if n < 1 or n > MAX_WORKERS:
        raise ValueError(f"max_workers={n} violates 1 <= max_workers <= {MAX_WORKERS}")
    return n


configure_environment()
