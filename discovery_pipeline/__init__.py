"""Coordinated multi-track astronomical discovery and vetting pipeline."""

from __future__ import annotations

import os
from pathlib import Path

DEFAULT_CACHE_ROOT = Path("/tmp/astro_hunter_cache")


def ensure_writable_caches(cache_root: Path | str = DEFAULT_CACHE_ROOT) -> dict[str, str]:
    """Ensure writable cache environment variables before importing scientific libraries."""
    root = Path(cache_root)
    subdirs = {
        "MPLCONFIGDIR": root / "mpl",
        "ASTROPY_CACHE_DIR": root / "astropy",
        "XDG_CACHE_HOME": root / "xdg",
        "LIGHTKURVE_CACHE_DIR": root / "lightkurve",
    }
    configured: dict[str, str] = {}
    for env_var, path in subdirs.items():
        current = os.environ.get(env_var)
        if not current:
            path.mkdir(parents=True, exist_ok=True)
            os.environ[env_var] = str(path)
            configured[env_var] = str(path)
        else:
            Path(current).mkdir(parents=True, exist_ok=True)
            configured[env_var] = current
    return configured


ensure_writable_caches()

__all__ = ["DEFAULT_CACHE_ROOT", "ensure_writable_caches"]
