"""Shared configuration, endpoints, portals, cache setup, and coordinate helpers."""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Any

import numpy as np

# Configure writable cache directories BEFORE importing astropy or matplotlib.
CACHE_ROOT = Path("/tmp/astro_hunter_cache")
MPL_CACHE_DIR = Path(os.environ.setdefault("MPLCONFIGDIR", str(CACHE_ROOT / "mpl")))
ASTROPY_CACHE_DIR = Path(os.environ.setdefault("ASTROPY_CACHE_DIR", str(CACHE_ROOT / "astropy")))
XDG_CACHE_HOME = Path(os.environ.setdefault("XDG_CACHE_HOME", str(CACHE_ROOT / "xdg")))
LIGHTKURVE_CACHE_DIR = Path(
    os.environ.setdefault("LIGHTKURVE_CACHE_DIR", str(CACHE_ROOT / "lightkurve"))
)

for _cache_dir in (CACHE_ROOT, MPL_CACHE_DIR, ASTROPY_CACHE_DIR, XDG_CACHE_HOME, LIGHTKURVE_CACHE_DIR):
    _cache_dir.mkdir(parents=True, exist_ok=True)

from astropy.coordinates import SkyCoord  # noqa: E402
from astropy.time import Time  # noqa: E402
import astropy.units as u  # noqa: E402

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
PIPELINE_ROOT = WORKSPACE_ROOT / "discovery_pipeline"
STATE_DIR = PIPELINE_ROOT / "state"
BASELINE_CHECKSUMS_PATH = STATE_DIR / "baseline_checksums.json"

TRACK_OUTPUT_DIRS: dict[str, Path] = {
    "wd_debris": WORKSPACE_ROOT / "track_wd_debris",
    "einstein_rings": WORKSPACE_ROOT / "track_einstein_rings",
    "hypervelocity": WORKSPACE_ROOT / "track_hypervelocity",
}
DOSSIERS_DIR = WORKSPACE_ROOT / "dossiers"
SUBMISSIONS_DIR = WORKSPACE_ROOT / "submissions"

# Canonical HTTP user agent & timeouts
USER_AGENT = "astro-hunter-discovery/1.0"
DEFAULT_TAP_TIMEOUT_S = 90.0
DEFAULT_ASYNC_TIMEOUT_S = 180.0
DEFAULT_CUTOUT_TIMEOUT_S = 45.0
DEFAULT_PORTAL_PROBE_TIMEOUT_S = 20.0
DEFAULT_MAX_RETRIES = 4

# Canonical TAP and survey cutout endpoints (with fallback mirrors)
GAIA_TAP_SYNC = "https://gea.esac.esa.int/tap-server/tap/sync"
GAIA_TAP_ASYNC = "https://gea.esac.esa.int/tap-server/tap/async"
GAIA_TAP_FALLBACKS: tuple[str, ...] = (
    "https://gaia.ari.uni-heidelberg.de/tap/sync",
    "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync",
)

SIMBAD_TAP_SYNC = "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"
SIMBAD_TAP_ASYNC = "https://simbad.cds.unistra.fr/simbad/sim-tap/async"
SIMBAD_TAP_FALLBACKS: tuple[str, ...] = (
    "https://simbad.harvard.edu/simbad/sim-tap/sync",
)

VIZIER_TAP_SYNC = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
VIZIER_TAP_ASYNC = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/async"

IRSA_TAP_SYNC = "https://irsa.ipac.caltech.edu/TAP/sync"
IRSA_TAP_ASYNC = "https://irsa.ipac.caltech.edu/TAP/async"

DATALAB_TAP_SYNC = "https://datalab.noirlab.edu/tap/sync"
DATALAB_TAP_ASYNC = "https://datalab.noirlab.edu/tap/async"

TAP_ENDPOINTS: dict[str, dict[str, Any]] = {
    "gaia_dr3": {
        "sync": GAIA_TAP_SYNC,
        "async": GAIA_TAP_ASYNC,
        "fallbacks": list(GAIA_TAP_FALLBACKS),
    },
    "simbad": {
        "sync": SIMBAD_TAP_SYNC,
        "async": SIMBAD_TAP_ASYNC,
        "fallbacks": list(SIMBAD_TAP_FALLBACKS),
    },
    "vizier": {
        "sync": VIZIER_TAP_SYNC,
        "async": VIZIER_TAP_ASYNC,
        "fallbacks": [],
    },
    "irsa": {
        "sync": IRSA_TAP_SYNC,
        "async": IRSA_TAP_ASYNC,
        "fallbacks": [],
    },
    "datalab": {
        "sync": DATALAB_TAP_SYNC,
        "async": DATALAB_TAP_ASYNC,
        "fallbacks": [],
    },
}

LEGACY_SURVEY_FITS_URL = "https://www.legacysurvey.org/viewer/cutout.fits"
LEGACY_SURVEY_JPEG_URL = "https://www.legacysurvey.org/viewer/jpeg-cutout"
PS1_FILENAMES_URL = "https://ps1images.stsci.edu/cgi-bin/ps1filenames.py"
PS1_FITSCUT_URL = "https://ps1images.stsci.edu/cgi-bin/fitscut.cgi"
SKYVIEW_QUERY_URL = "https://skyview.gsfc.nasa.gov/current/cgi/runquery.pl"
UNWISE_CUTOUT_FITS_URL = "https://unwise.me/cutout_fits"

# Portal Registry Enum & Definitions
PRIMARY_PORTALS: frozenset[str] = frozenset(
    {
        "BACKYARD_WORLDS_WD",
        "NASA_DISK_DETECTIVE",
        "EXOFOP_TESS_CTOI",
        "AAVSO_VSX",
        "SPACE_WARPS",
    }
)
FOLLOWUP_DOSSIERS: frozenset[str] = frozenset({"GAIA_SIMBAD_FOLLOWUP_DOSSIER"})
ALLOWED_TARGET_PORTALS: frozenset[str] = PRIMARY_PORTALS | FOLLOWUP_DOSSIERS

PORTAL_DEFINITIONS: dict[str, dict[str, Any]] = {
    "BACKYARD_WORLDS_WD": {
        "key": "BACKYARD_WORLDS_WD",
        "tier": "PRIMARY",
        "official_name": "Backyard Worlds White Dwarf Candidates Form",
        "url": "https://www.zooniverse.org/projects/marckuchner/backyard-worlds-planet-9",
        "talk_url": "https://www.zooniverse.org/projects/marckuchner/backyard-worlds-planet-9/talk",
        "form_url": (
            "https://docs.google.com/forms/d/e/"
            "1FAIpQLSfg-JRaoTQ9V0miAmH05kBDole9O_pUmIVKxXXBd9FlA77D-g/viewform"
        ),
        "probe_endpoints": [
            "https://www.zooniverse.org/api/projects?slug=marckuchner/backyard-worlds-planet-9",
            "https://www.zooniverse.org/projects/marckuchner/backyard-worlds-planet-9/talk",
            (
                "https://docs.google.com/forms/d/e/"
                "1FAIpQLSfg-JRaoTQ9V0miAmH05kBDole9O_pUmIVKxXXBd9FlA77D-g/viewform"
            ),
        ],
        "applicable_tracks": ["wd_debris", "hypervelocity"],
        "submission_mechanism": "Google Form / Zooniverse Talk board (manual entry or OAuth login)",
        "supports_unauthenticated_post": False,
    },
    "NASA_DISK_DETECTIVE": {
        "key": "NASA_DISK_DETECTIVE",
        "tier": "PRIMARY",
        "official_name": "NASA Disk Detective",
        "url": "https://www.zooniverse.org/projects/ssilverberg/disk-detective",
        "talk_url": "https://www.zooniverse.org/projects/ssilverberg/disk-detective/talk",
        "probe_endpoints": [
            "https://www.zooniverse.org/api/projects?slug=ssilverberg/disk-detective",
            "https://www.zooniverse.org/users/sign_in",
        ],
        "applicable_tracks": ["wd_debris"],
        "submission_mechanism": "Zooniverse Panoptes React SPA (OAuth login required)",
        "supports_unauthenticated_post": False,
    },
    "EXOFOP_TESS_CTOI": {
        "key": "EXOFOP_TESS_CTOI",
        "tier": "PRIMARY",
        "official_name": "ExoFOP-TESS cTOI",
        "url": "https://exofop.ipac.caltech.edu/tess/",
        "target_url_template": "https://exofop.ipac.caltech.edu/tess/target.php?id={tic_id}",
        "probe_endpoints": [
            "https://exofop.ipac.caltech.edu/tess/",
        ],
        "applicable_tracks": ["wd_debris"],
        "submission_mechanism": "Authenticated ExoFOP user session / login cookie for cTOI upload",
        "supports_unauthenticated_post": False,
    },
    "AAVSO_VSX": {
        "key": "AAVSO_VSX",
        "tier": "PRIMARY",
        "official_name": "AAVSO VSX",
        "url": "https://www.aavso.org/vsx/index.php",
        "probe_endpoints": [
            "https://www.aavso.org/vsx/index.php",
        ],
        "applicable_tracks": ["wd_debris"],
        "submission_mechanism": "AAVSO account login + CSRF/session form submission",
        "supports_unauthenticated_post": False,
    },
    "SPACE_WARPS": {
        "key": "SPACE_WARPS",
        "tier": "PRIMARY",
        "official_name": "Space Warps",
        "url": "https://www.zooniverse.org/projects/aprajita/space-warps-esa-euclid",
        "legacy_url": "https://www.zooniverse.org/projects/aprajita/space-warps-hsc",
        "probe_endpoints": [
            "https://www.zooniverse.org/api/projects?slug=aprajita/space-warps-esa-euclid",
            "https://www.zooniverse.org/users/sign_in",
        ],
        "applicable_tracks": ["einstein_rings"],
        "submission_mechanism": "Zooniverse Panoptes React SPA (OAuth login required)",
        "supports_unauthenticated_post": False,
    },
    "GAIA_SIMBAD_FOLLOWUP_DOSSIER": {
        "key": "GAIA_SIMBAD_FOLLOWUP_DOSSIER",
        "tier": "FOLLOWUP_DOSSIER",
        "official_name": "Gaia / SIMBAD Follow-Up Spectroscopy Dossier",
        "url": "https://simbad.cds.unistra.fr/simbad/",
        "probe_endpoints": [],
        "applicable_tracks": ["hypervelocity"],
        "submission_mechanism": "Local submission-ready follow-up dossier (non-WD hypervelocity stars)",
        "supports_unauthenticated_post": False,
    },
}


def configure_matplotlib_agg() -> None:
    """Configure writable MPLCONFIGDIR and select non-interactive Agg backend."""
    MPL_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(MPL_CACHE_DIR))
    import matplotlib

    matplotlib.use("Agg", force=True)


def _finite_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        fval = float(val)
    except (TypeError, ValueError):
        return None
    return fval if math.isfinite(fval) else None


def format_ra_hms(ra_deg: float, precision: int = 3) -> str:
    """Format ICRS Right Ascension in degrees as 'HHhMMmSS.SSSs' (or colon-separated)."""
    coord = SkyCoord(ra=float(ra_deg) * u.deg, dec=0.0 * u.deg, frame="icrs")
    return coord.ra.to_string(unit=u.hour, sep=":", pad=True, precision=precision)


def format_dec_dms(dec_deg: float, precision: int = 2) -> str:
    """Format ICRS Declination in degrees as '+DD:MM:SS.SS'."""
    coord = SkyCoord(ra=0.0 * u.deg, dec=float(dec_deg) * u.deg, frame="icrs")
    return coord.dec.to_string(unit=u.deg, sep=":", pad=True, alwayssign=True, precision=precision)


def format_icrs_sexagesimal(ra_deg: float, dec_deg: float) -> tuple[str, str]:
    """Return (ra_hms, dec_dms) for ICRS coordinates using astropy SkyCoord."""
    coord = SkyCoord(ra=float(ra_deg) * u.deg, dec=float(dec_deg) * u.deg, frame="icrs")
    ra_hms = coord.ra.to_string(unit=u.hour, sep=":", pad=True, precision=3)
    dec_dms = coord.dec.to_string(unit=u.deg, sep=":", pad=True, alwayssign=True, precision=2)
    return ra_hms, dec_dms


def galactic_lb(ra_deg: float | np.ndarray, dec_deg: float | np.ndarray) -> tuple[Any, Any]:
    """Convert ICRS (ra_deg, dec_deg) to Galactic (l_deg, b_deg)."""
    coord = SkyCoord(ra=np.asarray(ra_deg, dtype=float) * u.deg, dec=np.asarray(dec_deg, dtype=float) * u.deg, frame="icrs")
    gal = coord.galactic
    if np.ndim(ra_deg) == 0 and np.ndim(dec_deg) == 0:
        return float(gal.l.deg), float(gal.b.deg)
    return np.asarray(gal.l.deg, dtype=float), np.asarray(gal.b.deg, dtype=float)


def propagate_coordinates(
    ra_deg: float,
    dec_deg: float,
    pmra_mas_yr: float | None = None,
    pmdec_mas_yr: float | None = None,
    parallax_mas: float | None = None,
    radial_velocity_km_s: float | None = None,
    from_epoch: float | str = 2016.0,
    to_epoch: float | str = 2000.0,
) -> tuple[float, float]:
    """Propagate ICRS coordinates between epochs via SkyCoord.apply_space_motion().

    If proper motions are missing or zero, returns the input coordinates unchanged.
    """
    ra_val = float(ra_deg)
    dec_val = float(dec_deg)
    pmra_val = _finite_float(pmra_mas_yr)
    pmdec_val = _finite_float(pmdec_mas_yr)
    if pmra_val is None or pmdec_val is None:
        return ra_val, dec_val

    t_from = Time(from_epoch, format="jyear") if isinstance(from_epoch, (int, float)) else Time(from_epoch)
    t_to = Time(to_epoch, format="jyear") if isinstance(to_epoch, (int, float)) else Time(to_epoch)
    if abs((t_to - t_from).to_value(u.yr)) < 1e-9:
        return ra_val, dec_val

    plx_val = _finite_float(parallax_mas)
    rv_val = _finite_float(radial_velocity_km_s)

    kwargs: dict[str, Any] = {
        "ra": ra_val * u.deg,
        "dec": dec_val * u.deg,
        "pm_ra_cosdec": pmra_val * u.mas / u.yr,
        "pm_dec": pmdec_val * u.mas / u.yr,
        "obstime": t_from,
        "frame": "icrs",
    }
    if plx_val is not None and plx_val > 0.0:
        kwargs["distance"] = (1000.0 / plx_val) * u.pc
    if rv_val is not None:
        kwargs["radial_velocity"] = rv_val * u.km / u.s

    coord = SkyCoord(**kwargs)
    propagated = coord.apply_space_motion(new_obstime=t_to)
    return float(propagated.ra.deg), float(propagated.dec.deg)
