#!/usr/bin/env python3
"""
Wave 3 Angle A: NASA SPOC MULTI-SECTOR TCE Unpromoted-Planet Rescue
Work dir: /Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/wave3_multisector_tce/

Why Multi-Sector SPOC TCEs beat Single-Sector:
  NASA's SPOC pipeline publishes official MULTI-SECTOR TCE CSVs (s00XX-s00YY, XX != YY)
  at https://archive.stsci.edu/missions/tess/catalogs/tce/ where repeating transits were
  already detected across MULTIPLE TESS sectors/years — eliminating single-sector
  systematics like TIC 78893174!

Mandatory Wave 3 Hardened Gates (Zero False Positives):
  1. Download the newest/largest multi-sector SPOC TCE CSVs (XX != YY).
  2. Exclude ALL ExoFOP-TESS TOIs & cTOIs (live CSV fetch, 11,949+ TICs).
  3. Filter for planet-like DV-clean multi-sector TCEs:
       - 0.5 < Rp < 14.0 Re, SNR >= 10.0, P 0.5-50 d, depth 200-25000 ppm, R* < 1.5 Rsun
       - Clean SPOC DV metrics: robstat >= 8, |oedp| < 3, dicco/ditco < 12", impact < 0.90,
         boot_fap < 1e-4, albedo_stat < 3.0, n_transits >= 3.
  4. Fast pre-filter BEFORE heavy FITS downloads:
       - MAST CAOM lookup for all 2-min SPOC sectors (require >= 2 sectors)
       - Mandatory Gaia DR3 single-star gate: RUWE < 1.25 AND non_single_star == 0
       - Harvard SIMBAD TAP exclusion (Pl, Planet, EB*, SB*, TT*, CV*, V*, RotV*, BY*, RS*, etc.)
  5. Mandatory >= 2-Sector SPOC 2-min LC Confirmation:
       - Independent transit measurement in >= 2 SPOC sectors (each SNR >= 4.0, consistent depth)
       - CROWDSAP > 0.80, |bkg_sig| < 3.0, SAP/PDC match, odd/even < 4sig (per-transit), no secondary,
         U-shaped (V <= 1.55), anti-flare/spot guard, MOM_CENTR < 4.5sig.
  6. Final Novelty + Inline TPF Out-minus-In Centroid (< 0.50 px):
       - ExoFOP-TESS JSON (TOI=0, cTOI=0) + NASA Exoplanet Archive (pscomppars + Kepler KOI)
       - TPF Out-minus-In difference-image centroid offset < 0.50 px (ON-TARGET)
  7. Strict socket.setdefaulttimeout(25), streaming wall-clock deadlines, incremental CSV save.

2026-12 eclipsing-binary hardening (discovery_pipeline/common/eb_guards.py):
  - Every surviving TCE is compared with ALL other TCEs of the same star (before the
    depth/radius cuts and across every loaded sector span). A same-period dip at another
    phase, or a deeper signal at P x 1/3, 1/2, 2, 3, rejects it as an eclipsing binary.
    (Wave 3 kept TIC 365356389's 2.2% secondary after cutting its 13.8% primary.)
  - SPOC DV weak-secondary (wst_depth / wst_robstat) and DV centroid significance
    (msky / msky_err) are now used.
  - Light-curve secondary search covers the whole orbit, not only phase 0.5.
  - TPF difference-image centroid gets a bootstrap error, an offset significance and a
    Gaia neighbour comparison instead of a bare 0.5 px threshold.

2026-12-13 gates measured against known answers (VETTING_ROADMAP.md section 4).  This
section supersedes the thresholds quoted in steps 3-5 above:
  - Catalog cuts live in discovery_pipeline/common/tce_cuts.py (DEFAULT_CUTS) and are
    decided by a vote over every TCE of the same signal.  --all-tables reads every
    single- and multi-sector table instead of the newest few.
  - Star gates: Gaia RUWE < 2.5, non_single_star == 0, and no spectroscopic-binary scatter
    in Gaia's epoch radial velocities (eb_guards.gaia_rv_binary_flag).  One bulk TIC + Gaia
    query replaces the per-star lookups.
  - SIMBAD types EB*, EB?, V* and BY* are reported as a warning, not rejected
    (SIMBAD_FLAG_ONLY_OTYPES): confirmed-planet hosts carry them as often as
    false-positive hosts do.
  - The light-curve stage evaluates every test and writes all of them to
    lightcurve_results.csv.  Background flux, flux-weighted centroid, sector-to-sector
    depth ratio and the stitched odd/even test are warnings only (WARN_ONLY_TESTS): they
    fire on confirmed planets as often as on false positives.  CROWDSAP rejects a sector
    only below 0.80 as before (a star is dropped when fewer than two sectors remain).
  - Four guards reject at values confirmed planets do not reach (EXTREME_GUARDS_NOTE):
    ODD_EVEN_ALIAS, SEC_DEPTH_EXTREME, BKG_EXTREME and NOT_UNIQUE.  They exist for the
    instrumental false alarms that a benchmark built from TOIs does not contain.
  - ODD_EVEN_TIMING rejects a signal whose odd transits arrive early or late against the
    even ones (eb_guards.odd_even_timing_test): twin stars found at half their period.
  - A signal already published as a candidate outside ExoFOP is reported as
    ALREADY_PUBLISHED (discovery_pipeline/common/published_candidates.csv).
  - A secondary found anywhere in the orbit must recur (leave-one-out and odd/even
    orbits) and is compared with the deepest occultation a planet of that size could show.
    It needs 5 sigma, and 4 sigma within 0.02 of phase 0.5 (eb_guards.HALF_PHASE_MIN_SNR).
  - NOT_PERSISTENT rejects a signal that the examined sectors which did not confirm it rule
    out: together they fall 8 of their own errors short of half the confirmed depth
    (eb_guards.persistence_verdict).  Only sectors near the confirming ones are judged
    (OTHER_SECTOR_REACH); the rest are listed in "far_sectors" for
    tools/transit_depth_check.py --scan-period.
  - Sectors outside the TCE's own time span are re-centred before they are measured.
  - Transits are masked and bridged before the trend is removed
    (discovery_pipeline/common/lc_detrend.py); the earlier two-point bridge distorted
    every transit longer than about three hours.
  - The pixel-level centroid stacks the transits of all 2-min sectors on a common sky
    grid when the best sector holds fewer than three or cannot settle the question on
    its own, needs a detected source in the difference image, and states its offset as
    a significance that holds for few transits (eb_guards.offset_significance,
    eb_guards.tpf_verdict; measured in VETTING_ROADMAP.md section 4.4).
  - Benchmarks: tools/benchmark_catalog_cuts.py and tools/benchmark_lightcurve_stage.py.
  - Second opinions for the survivors: tools/crossmatch_candidates.py.
  - Per-transit depths with honest errors for one signal: tools/transit_depth_check.py.
"""

import os
import re
import json
import time
import socket
import argparse
import threading
import warnings
import zipfile
from io import BytesIO, StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed

socket.setdefaulttimeout(25)
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig_w3_mstce")
warnings.filterwarnings("ignore")

import sys

import numpy as np
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from astropy.io import fits
from astropy.table import Table
from astropy.wcs import WCS
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = os.environ.get("W3_MSTCE_OUT_DIR", os.path.dirname(os.path.abspath(__file__)))
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)
from discovery_pipeline.common import eb_guards, lc_detrend, mast_static, tce_cuts  # noqa: E402
from discovery_pipeline.common import published_candidates

# Bump when catalog-stage logic changes so cached shortlists are rebuilt.
SHORTLIST_VERSION = "cuts-3"
PLOT_DIR = os.path.join(OUT_DIR, "plots")
# The SPOC TCE tables never change once released; TCE_CSV_CACHE lets every run share one copy.
CACHE_DIR = os.environ.get("TCE_CSV_CACHE", os.path.join(OUT_DIR, "tce_csv_cache"))
os.makedirs(PLOT_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

TCE_INDEX_URL = "https://archive.stsci.edu/missions/tess/catalogs/tce/"
EXOFOP_TOI_URL = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=id&output=csv"
EXOFOP_CTOI_URL = "https://exofop.ipac.caltech.edu/tess/download_ctoi.php?sort=id&output=csv"
MAST_INVOKE_URL = "https://mast.stsci.edu/api/v0/invoke"
MAST_DL_BASE = "https://mast.stsci.edu/api/v0.1/Download/file/?uri="
SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
GAIA_ESA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZIER_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
NEA_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"

MAX_WORKERS = 8
# Catalog-stage cuts (see discovery_pipeline/common/tce_cuts.py and tools/benchmark_catalog_cuts.py).
CATALOG_CUTS = tce_cuts.DEFAULT_CUTS
# The cuts of the current run; the light-curve stage takes its depth, radius and duration
# limits from them so that it cannot silently undo a loosened catalog cut.
ACTIVE_CUTS = CATALOG_CUTS
RUWE_CLEAN = 1.4
RUWE_REJECT = 2.5
# Light-curve tests that are measured and reported as warnings but do not reject.
# tools/benchmark_lightcurve_stage.py (2026-12-13: 117 confirmed planets and 46 TFOPWG
# false positives that had passed the catalog, Gaia and crowding gates) found that they
# do not tell the two apart.  Share flagged, planets vs false positives:
#   BKG_SIG             background in transit differs by >= 3 sigma          21% vs 11%
#   MOM_CENTR           flux-weighted centroid moves by >= 4.5 sigma         26% vs 22%
#   SEC_DEPTH_MISMATCH  deepest sector > 2.5x the shallowest                  2% vs  2%
#   ODD_EVEN_STITCHED   odd/even depths differ by >= 5 sigma and 25%          1% vs  4%
# As gates they would remove 44 of the 115 planets that pass every gate and 15 of the 41
# false positives.  (Real causes in planets: red noise in the centroid and background
# series, high SNR.)  The last two fired on 7% and 10% of the planets until the transit
# detrending was fixed (lc_detrend.bridge_masked): the old filter bent the baseline
# around long transits by a different amount in every sector and for every transit.
# Move a name out of this set only with benchmark numbers that justify it.
WARN_ONLY_TESTS = frozenset({"BKG_SIG", "MOM_CENTR", "SEC_DEPTH_MISMATCH", "ODD_EVEN_STITCHED"})
SEC_DEPTH_MAX_RATIO = 2.5   # deepest / shallowest confirming sector
BKG_MAX_SIGMA = 3.0         # |background in transit - out of transit|
# EXTREME_GUARDS_NOTE.  The benchmark above is built from TOIs, and every TOI is a real
# astrophysical signal that somebody has looked at.  It holds no instrumental false alarms
# (momentum dumps, scattered light, single glitches that a period search strings together),
# and those are most of what an uncatalogued TCE is.  The first all-tables hunt
# (2026-12-13) showed the cost: of 219 signals that passed every light-curve test,
# independent classifiers reject 155 (ExoMiner++ 2.0 score < 0.1, an ExoMiner++ 1.0
# "not a transit" label or TESS-ExoClass tier 3; tools/crossmatch_candidates.py) and
# accept 11.  Four guards therefore reject at values confirmed planets do not reach:
#   ODD_EVEN_ALIAS     stitched odd/even depths differ by >= 60% at >= 5 sigma
#   SEC_DEPTH_EXTREME  deepest confirming sector >= 4x the shallowest, at >= 5 sigma
#   BKG_EXTREME        background in transit differs by >= 20 sigma
#   NOT_UNIQUE         one isolated event elsewhere in the light curve, >= 5 sigma and at
#                      least half the transit depth (eb_guards.lone_event_verdict)
# Benchmark with the corrected detrending (150 confirmed planets, 128 false positives):
# the planets' largest values are an odd/even fraction of 0.48 (0.25 among those that
# differ by >= 5 sigma), a sector depth ratio of 3.95 and a background of 16.8 sigma, all
# below the thresholds.  The four guards cost 1 planet (NOT_UNIQUE) and remove 1 false
# positive.  In the second all-tables run (1,746 stars at this stage) they are the only
# reason for 52 rejections: the classifiers reject 42 of those and cover none of the
# other 10.  (With the old detrending the planets reached 0.58, 3.5 and 18.5 sigma and
# the guards cost 4 planets: the filter itself was producing odd/even and sector
# differences.)
SEC_DEPTH_EXTREME_RATIO = 4.0   # with a >= 5 sigma difference between the two sectors
BKG_EXTREME_SIGMA = 20.0
ODD_EVEN_ALIAS_FRAC = 0.60      # with >= 5 sigma: the dip sits in every other transit
# Odd transits early or late against the even ones (eb_guards.odd_even_timing_test): two
# near-identical stars on a slightly eccentric orbit, found at half their period, have
# equal depths and nothing at phase 0.5, so they pass the depth and secondary tests.
# Benchmark 2026-12-13: among the 98 confirmed planets and 45 false positives with at
# least 3 timed transits of either parity, the largest value is 2.1 sigma (planets) and
# 1.6 (false positives); the gate costs no planet there.  The case it was written for is
# TIC 350021134 (2.3% dips every 3.25 d on an M dwarf, ExoMiner++ score 0.57): odd
# transits 9.4 min late at 5.2 sigma, true period 6.50 d.
ODD_EVEN_TIMING_SIGMA = 4.0
ODD_EVEN_TIMING_MIN_FRAC = 0.02   # of the transit duration, and at least one minute
MOM_MIN_SIGMA = 4.5         # moment-centroid shift in transit
# Pixel-level centroid (compute_tpf_diff): the stack of per-transit difference images needs
# three transits for its error.  A sector that holds fewer, or whose own stack is too weak
# for a verdict (_stack_is_weak), is joined by the star's other 2-min sectors on a common
# sky grid of (2 * TPF_GRID_HALF + 1)^2 TESS pixels.
TPF_MIN_STACK_TRANSITS = 3
TPF_MAX_SECTORS = 6
# Most stars have 2-minute pixels in a few sectors and full-frame images in all of them.  With
# --ffi-pixels (or TPF_USE_FFI=1) a stack that the 2-minute sectors leave too weak for a
# verdict is joined by cutouts of the full-frame images (TESSCut) of the sectors that have no
# 2-minute data, unless the 2-minute stack already gives a verdict.  Opt-in.  On the pixel
# benchmark it moved 3 of 115 confirmed planets from INCONCLUSIVE to ON-TARGET and none to
# NEB (VETTING_ROADMAP.md 4.4, lesson 14).
USE_FFI_PIXELS = os.environ.get("TPF_USE_FFI", "0") == "1"
TPF_MAX_FFI_SECTORS = 8
TPF_FFI_CUTOUT_PX = 13
TESSCUT_URL = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
# A sector that does not confirm counts against a signal only where the ephemeris is known:
# inside the time span of the confirming sectors, or no further outside it than this many
# spans.  Further out a period fitted to the confirming sectors is extrapolated and the
# transit can sit hours from the prediction (NGTS-14 A b: three confirming sectors within
# 300 days, period off by 0.0003 d, transit 1.6-5.7 h away in sectors 2-7 years earlier).
# Sectors beyond the reach are written to "far_sectors" and left to
# tools/transit_depth_check.py --scan-period, which tries every period the data allow.
OTHER_SECTOR_REACH = 1.5
TPF_GRID_HALF = 5
TPF_WEAK_ERR_PX = 0.5     # eb_guards.tpf_verdict passes nothing measured more loosely than this
# Reject reasons that mean "a service did not answer", not "this star failed a test".
SERVICE_ERROR_KEYS = ("MAST_ERR", "MAST_SECTORS_ERR", "GAIA_UNAVAILABLE", "SIMBAD_UNAVAILABLE",
                      "LC_DOWNLOAD_FAILED", "WORKER_ERR")
# Gaia DR3 columns read for every star; the rv_* ones feed eb_guards.gaia_rv_binary_flag.
GAIA_SELECT = (
    "source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, ruwe, non_single_star, radial_velocity_error, "
    "rv_nb_transits, rv_amplitude_robust, rv_chisq_pvalue, rv_renormalised_gof, rv_template_teff, grvs_mag, "
    "parallax, bp_rp"
)
# A K or M dwarf this far above the main sequence for its colour is flagged CMD_TOO_BRIGHT
# (eb_guards.cmd_excess): probably two or more stars, or a young one.  A flag, not a gate.
# Benchmark numbers are in VETTING_ROADMAP.md section 4.4.
CMD_FLAG_MAG = 0.6        # two equal stars are 0.75 mag too bright
CMD_FLAG_SIGMA = 2.0      # ... and at least twice the main sequence's own bright-side spread
CMD_MAX_DIST_PC = 300.0   # beyond this, uncorrected reddening imitates the excess
USE_FFI = True  # confirm transits with TESS-SPOC / QLP full-frame-image light curves when 2-min data is missing

BAD_SIMBAD_OTYPES = {
    "EB*", "Algol", "betaLyr", "WUMa", "V*", "RR*", "Cep", "PulsV*",
    "Pl", "Planet", "CV*", "CataclyV*", "SB*", "LP*", "LPV*", "Mi*", "EllipVar",
    "EclBin", "SpectroscopicBinary", "Nova", "WD*", "BY*", "RS*", "RotV*",
    "TT*", "T*", "Y*O", "Y*?", "Or*", "Ae*", "Be*", "Ir*", "Fl*", "Flare*",
}
# SIMBAD types that are reported as a warning but do not reject the star.  Measured on the
# host stars of the ExoFOP TOI list (1,128 with a confirmed planet, 1,314 with a
# false-positive disposition; 2026-12-13): "EB*" sits on 25 planet hosts and 12
# false-positive hosts and "V*" on 16 and 7, because SIMBAD files transiting planets under
# both, while "SB*" sits on 9 and 92 and keeps rejecting.  "BY*" (spotted dwarfs) describes
# the star rather than the signal and is too rare among TOI hosts to measure (0 and 1).
# The young-star, giant and white-dwarf types are just as rare there (7 hosts in all) and
# stay rejected, unmeasured.
SIMBAD_FLAG_ONLY_OTYPES = frozenset({"eb*", "eb?", "v*", "by*"})


def make_session(pool_size=14):
    sess = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size, max_retries=1)
    sess.mount("https://", adapter)
    sess.mount("http://", adapter)
    sess.headers.update({"User-Agent": "astro-hunter-w3-multisector-tce/1.0"})
    return sess


def safe_get_bytes(sess, url, connect_timeout=10, read_timeout=20, max_total_sec=35):
    """Download URL with strict connect/read timeouts AND a hard wall-clock deadline."""
    deadline = time.monotonic() + max_total_sec
    with sess.get(url, timeout=(connect_timeout, read_timeout), stream=True) as r:
        r.raise_for_status()
        buf = bytearray()
        for chunk in r.iter_content(chunk_size=65536):
            if chunk:
                buf.extend(chunk)
            if time.monotonic() > deadline:
                raise TimeoutError(f"Download exceeded {max_total_sec}s wall-clock deadline")
        return bytes(buf)


def _flt(val):
    try:
        v = float(val)
        return v if np.isfinite(v) else np.nan
    except (TypeError, ValueError):
        return np.nan


def _with_retries(fn, attempts=3, wait=2.0):
    """Call ``fn()``; after an exception wait (longer each time) and try again."""
    last_err = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as e:  # network services: any failure is worth one more try
            last_err = e
            if i + 1 < attempts:
                time.sleep(wait * (i + 1))
    raise last_err


LOCAL_EXOFOP_TOI = os.environ.get("EXOFOP_TOI_CSV", "")
LOCAL_EXOFOP_CTOI = os.environ.get("EXOFOP_CTOI_CSV", "")


def fetch_known_exofop_tics(sess, max_cache_age_days=7.0):
    """TIC IDs of every TOI and cTOI. Fails closed: without both lists the run stops.

    A missing TOI list once let ~130 known TOIs fill the top-N shortlist and crowd out
    uncatalogued signals, so a download failure is an error, not a warning.
    """
    print("[1/6] Loading ExoFOP-TESS TOI & cTOI exclusion lists...", flush=True)
    known = set()
    for name, local_p, url in [
        ("TOI", LOCAL_EXOFOP_TOI, EXOFOP_TOI_URL),
        ("cTOI", LOCAL_EXOFOP_CTOI, EXOFOP_CTOI_URL),
    ]:
        cache_p = os.path.join(OUT_DIR, f"exofop_{name.lower()}_cache.csv")
        df, src = None, ""
        for p_try in (local_p, cache_p):
            if p_try and os.path.exists(p_try) and os.path.getsize(p_try) > 1000 and \
                    (time.time() - os.path.getmtime(p_try)) < max_cache_age_days * 86400:
                df, src = pd.read_csv(p_try), f"cache {p_try}"
                break
        if df is None:
            last_err = None
            for attempt in range(3):
                try:
                    raw = safe_get_bytes(sess, url, connect_timeout=15, read_timeout=60, max_total_sec=180)
                    df = pd.read_csv(BytesIO(raw))
                    os.makedirs(OUT_DIR, exist_ok=True)
                    df.to_csv(cache_p, index=False)
                    src = "network"
                    break
                except Exception as e:
                    last_err = e
                    time.sleep(5 * (attempt + 1))
            if df is None:
                raise RuntimeError(f"could not load the ExoFOP {name} list ({last_err}); refusing to run without it")
        tic_col = next((c for c in df.columns if "TIC" in c.upper()), None)
        if tic_col is None:
            raise RuntimeError(f"ExoFOP {name} list has no TIC column")
        tics = set(pd.to_numeric(df[tic_col], errors="coerce").dropna().astype(int))
        if len(tics) < 1000:
            raise RuntimeError(f"ExoFOP {name} list looks truncated ({len(tics)} TICs)")
        known.update(tics)
        print(f"    Loaded {len(tics)} {name} TIC IDs ({src}).", flush=True)
    print(f"    Total excluded ExoFOP TOI/cTOI TICs: {len(known)}", flush=True)
    return known


def discover_tce_tables(sess):
    """Newest SPOC ``*_dvr-tcestats.csv`` per sector span at MAST.

    Returns ``(single, multi)``: lists of ``(file name, url, first sector, last sector)``,
    single-sector tables newest first, multi-sector tables by end sector then width.
    """
    print(f"[2/6] Fetching MAST SPOC TCE directory listing: {TCE_INDEX_URL}", flush=True)
    last_err = None
    for attempt in range(3):
        try:
            r = sess.get(TCE_INDEX_URL, timeout=(15, 60))
            r.raise_for_status()
            break
        except Exception as e:
            last_err = e
            time.sleep(3 * (attempt + 1))
    else:
        raise RuntimeError(f"could not list the SPOC TCE tables at MAST ({last_err})")
    best = {}
    for fname in set(re.findall(r"(tess\d+-s\d{4}-s\d{4}_dvr-tcestats\.csv)", r.text)):
        m = re.search(r"-s(\d{4})-s(\d{4})_", fname)
        key = (int(m.group(1)), int(m.group(2)))
        if key not in best or fname > best[key]:  # newest delivery of a span
            best[key] = fname
    entries = [(f, TCE_INDEX_URL + f, a_, b_) for (a_, b_), f in best.items()]
    single = sorted((e for e in entries if e[2] == e[3]), key=lambda e: e[2], reverse=True)
    multi = sorted((e for e in entries if e[2] != e[3]), key=lambda e: (e[3], e[3] - e[2], e[0]), reverse=True)
    if not single or not multi:
        raise RuntimeError(f"MAST listing has {len(single)} single- and {len(multi)} multi-sector TCE tables; expected both")
    print(f"    Found {len(single)} single-sector (S{single[-1][2]}-S{single[0][2]}) and {len(multi)} multi-sector TCE tables.",
          flush=True)
    return single, multi


def _try_load(sess, fname, url):
    try:
        return load_tce_table(sess, fname, url), ""
    except Exception as e:
        return None, str(e)


def load_tce_table(sess, fname, url, attempts=3):
    """Read one SPOC TCE table from the cache, else download it (atomically, with retries).

    Raises when the table cannot be loaded: a missing table removes its sector from the
    hunt and, worse, removes its TCEs from the eclipsing-binary sibling check.
    """
    local_path = os.path.join(CACHE_DIR, fname)
    if os.path.exists(local_path) and os.path.getsize(local_path) > 1000:
        return pd.read_csv(local_path, comment="#", low_memory=False)
    last_err = None
    for attempt in range(attempts):
        try:
            raw = safe_get_bytes(sess, url, connect_timeout=15, read_timeout=60, max_total_sec=300)
            df = pd.read_csv(BytesIO(raw), comment="#", low_memory=False)
            if "ticid" not in df.columns or df.empty:
                raise ValueError(f"unexpected content ({len(df)} rows, columns {list(df.columns)[:4]})")
            tmp_path = f"{local_path}.part{os.getpid()}"
            with open(tmp_path, "wb") as fh:
                fh.write(raw)
            os.replace(tmp_path, local_path)
            return df
        except Exception as e:
            last_err = e
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"could not load SPOC TCE table {fname}: {last_err}")


def load_and_filter_multisector_tces(sess, selected_csvs, known_tics, context_csvs=(), cuts=None,
                                     allow_missing_tables=False):
    """Download TCE CSVs, exclude TOIs/cTOIs, and apply the planet-like and DV cuts.

    ``context_csvs`` are loaded only into the uncut table used by the eclipsing-binary
    sibling check (e.g. older multi-sector releases when hunting the newest sectors).
    Fails closed: a table that cannot be loaded stops the run unless
    ``allow_missing_tables`` is set, in which case it is listed in ``stats["files_failed"]``.
    """
    cuts = cuts or CATALOG_CUTS
    print(f"[3/6] Loading & filtering {len(selected_csvs)} SPOC TCE tables "
          f"(+{len(context_csvs)} as eclipsing-binary context)...", flush=True)
    stats = {
        "files_loaded": [],
        "files_failed": [],
        "context_files": 0,
        "raw_tces": 0,
        "after_exofop": 0,
        "after_physical": 0,
        "after_dv_clean": 0,
        "eb_sibling_rejects": 0,
    }
    failed = stats["files_failed"]

    seen = set()
    jobs = []
    for c, context_only in [(c, False) for c in selected_csvs] + [(c, True) for c in context_csvs]:
        if c[0] not in seen:  # a table that is hunted is not loaded again as context
            seen.add(c[0])
            jobs.append((c, context_only))
    with ThreadPoolExecutor(max_workers=6) as ex:
        loaded = list(ex.map(lambda j: _try_load(sess, j[0][0], j[0][1]), jobs))
    tables = []
    for ((fname, url, s_start, s_end), context_only), (df, err) in zip(jobs, loaded):
        if df is None:
            failed.append([fname, err])
            print(f"    ERROR: {err}", flush=True)
            continue
        sub = tce_cuts.normalize_tce_table(df, s_start, s_end)
        if sub is None:
            failed.append([fname, "missing core columns"])
            print(f"    ERROR: {fname} is missing core columns", flush=True)
            continue
        sub["_hunted"] = not context_only
        tables.append(sub)
        stats["context_files"] += int(context_only)
        if not context_only:
            stats["files_loaded"].append(fname)

    if failed and not allow_missing_tables:
        raise RuntimeError(
            f"{len(failed)} SPOC TCE table(s) could not be loaded ({failed[0][1]}); refusing to hunt with a "
            "partial catalogue (the eclipsing-binary sibling check needs every table). "
            "Pass --allow-missing-tables to go on anyway."
        )
    if not tables:
        return pd.DataFrame(), stats

    # Every TCE of every table, hunted or context, TOI or not: the eclipsing-binary
    # sibling check and the per-signal votes need them all.
    every = pd.concat(tables, ignore_index=True)
    raw_all = tce_cuts.sibling_view(every)

    # Planet-like physical & SNR cuts and SPOC DV vetting cuts.  They are defined once in
    # discovery_pipeline/common/tce_cuts.py and measured against confirmed planets and
    # known false positives by tools/benchmark_catalog_cuts.py.
    ct = tce_cuts.evaluate(every, cuts)
    hunted = every["_hunted"].to_numpy()
    novel = hunted & ~every["tic"].isin(known_tics).to_numpy()
    phys = ct[list(tce_cuts.PHYSICAL)].all(axis=1).to_numpy()
    dv = ct[list(tce_cuts.DV)].all(axis=1).to_numpy()
    stats["raw_tces"] = int(hunted.sum())
    stats["after_exofop"] = int(novel.sum())
    stats["after_physical"] = int((novel & phys).sum())
    stats["after_dv_clean"] = int((novel & phys & dv).sum())
    # TCEs (hunted, not a TOI/cTOI) failing each cut on its own, not cumulatively.
    stats["cut_failures"] = {name: int((novel & ~ct[name].to_numpy()).sum()) for name in ct.columns}
    print(
        f"    {stats['raw_tces']} TCEs in the hunted tables -> {stats['after_exofop']} not on a TOI/cTOI star -> "
        f"{stats['after_physical']} planet-like -> {stats['after_dv_clean']} DV-clean",
        flush=True,
    )
    all_tces = every[novel & phys & dv].drop(columns=["_hunted"]).reset_index(drop=True)
    if all_tces.empty:
        return all_tces, stats

    # Eclipsing-binary sibling check against the UNCUT TCE table of every loaded span.
    eb_reasons = eb_guards.sibling_reject_reasons(tce_cuts.sibling_view(all_tces), raw_all)
    eb_mask = (eb_reasons != "").to_numpy()
    stats["eb_sibling_rejects"] = int(eb_mask.sum())
    stats["eb_sibling_rejected_tics"] = int(all_tces.loc[eb_mask, "tic"].nunique())
    rej_path = os.path.join(OUT_DIR, "eb_sibling_rejects.csv")
    all_tces.loc[eb_mask].assign(eb_reason=eb_reasons[eb_mask].to_numpy()).to_csv(rej_path, index=False)
    print(
        f"    EB sibling check: rejected {int(eb_mask.sum())} TCEs on {stats['eb_sibling_rejected_tics']} stars "
        f"(details: {rej_path})",
        flush=True,
    )
    # A star is dropped entirely if ANY of its surviving TCEs is part of an eclipsing binary.
    bad_tics = set(all_tces.loc[eb_mask, "tic"])
    all_tces = all_tces[~all_tces["tic"].isin(bad_tics)].reset_index(drop=True)
    if all_tces.empty:
        return all_tces, stats

    # Rank candidates: favor small planets (Rp < 8 Re), low centroid offset, high SNR (capped), recent multi-sector span
    snr_term = np.clip(all_tces["tce_model_snr"].fillna(10.0), 10.0, 45.0) / 45.0
    prad_fill = all_tces["tce_prad"].fillna(7.0)
    prad_term = np.where(prad_fill <= 4.0, 1.4, np.where(prad_fill <= 8.0, 1.15, 0.85))
    cent_fill = all_tces["tce_ditco_msky"].where(all_tces["tce_ditco_msky"] >= 0).fillna(6.0)
    cent_term = np.clip((12.0 - cent_fill) / 12.0, 0.1, 1.0)
    recency_term = np.clip((all_tces["ms_s_end"] - 20.0) / 80.0, 0.3, 1.2)
    all_tces["rescue_score"] = snr_term * prad_term * (0.5 + 0.5 * cent_term) * (0.7 + 0.3 * recency_term)

    # Deduplicate by TIC (keep highest rescue_score multi-sector TCE per TIC)
    all_tces = all_tces.sort_values("rescue_score", ascending=False).drop_duplicates(subset=["tic"], keep="first")
    all_tces = all_tces.reset_index(drop=True)
    all_tces["shortlist_version"] = SHORTLIST_VERSION
    print(f"    Total unique unpromoted DV-clean multi-sector TCE TICs: {len(all_tces)}", flush=True)
    return all_tces, stats


# The MAST search service (CAOM) fails under load while the files stay reachable.  When it
# does not answer, a star's files are looked up on the static archive instead
# (discovery_pipeline/common/mast_static.py) and the search service is left alone for a while.
# MAST_STATIC_FALLBACK=0 switches this off.
USE_STATIC_FALLBACK = os.environ.get("MAST_STATIC_FALLBACK", "1") != "0"
CAOM_RETRY_AFTER_SEC = 600.0
_caom_down_until = [0.0]
STATIC_FALLBACK_TICS = set()   # stars whose files were found on the static archive (run summary)
_static_cache = {}             # tic -> (sectors, ra, dec): the two look-ups of a star share it


def _skip_caom():
    return USE_STATIC_FALLBACK and time.time() < _caom_down_until[0]


def _caom_failed(exc):
    if time.time() >= _caom_down_until[0]:
        print(f"    MAST search service did not answer ({str(exc)[:60]}); using the static archive "
              f"for the next {CAOM_RETRY_AFTER_SEC / 60:.0f} min.", flush=True)
    _caom_down_until[0] = time.time() + CAOM_RETRY_AFTER_SEC


def _static_sectors(sess, tic):
    """(sectors whose images hold the star, ra, dec), from the TIC and the TESSCut sector look-up."""
    tic = int(tic)
    if tic not in _static_cache:
        rows = fetch_tic_rows(sess, [tic])
        if rows.empty:
            raise RuntimeError(f"no TIC position for {tic}")
        ra, dec = float(rows.iloc[0]["ra"]), float(rows.iloc[0]["dec"])
        _static_cache[tic] = (mast_static.observed_sectors(sess, ra, dec), ra, dec)
    return _static_cache[tic]


def _mast_timeseries(sess, tic, collection, provenance):
    payload = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "params": {
            "columns": "obs_id,t_exptime,dataURL,s_ra,s_dec,sequence_number",
            "filters": [
                {"paramName": "obs_collection", "values": [collection]},
                {"paramName": "provenance_name", "values": [provenance]},
                {"paramName": "target_name", "values": [str(tic)]},
            ],
        },
    }
    def call():
        r = sess.post(MAST_INVOKE_URL, data={"request": json.dumps(payload)}, timeout=(10, 25))
        r.raise_for_status()
        return r.json().get("data", [])

    return _with_retries(call)


def query_mast_ffi_sectors(sess, tic):
    """FFI light curves: TESS-SPOC HLSP (preferred, SPOC format) then QLP HLSP, per sector.

    Returns {sector: (uri, kind, cadence_s)} with kind "TESS-SPOC" or "QLP".  Raises when
    MAST does not answer: a silently empty answer would look like "no FFI data" and cost
    the star its confirming sectors.  When only the search service fails, the static archive
    is asked for the same files.
    """
    if not _skip_caom():
        try:
            out = {}
            for prov, pat in (("TESS-SPOC", r"-s(\d{4})_tess_v\d+_lc\.fits$"), ("QLP", r"_s(\d{4})-\d+_tess_v\d+_llc\.fits$")):
                rows = _mast_timeseries(sess, tic, "HLSP", prov)
                for row in rows:
                    uri = str(row.get("dataURL", "") or "")
                    m = re.search(pat, uri)
                    if not m:
                        continue
                    sec = int(m.group(1))
                    if sec not in out:
                        out[sec] = (uri, prov, _flt(row.get("t_exptime")))
            return out
        except Exception as e:
            if not USE_STATIC_FALLBACK:
                raise
            _caom_failed(e)
    out = mast_static.ffi_sectors(sess, tic, _static_sectors(sess, tic)[0])
    STATIC_FALLBACK_TICS.add(int(tic))
    return out


def query_mast_spoc_sectors(sess, tic):
    """Query MAST CAOM REST API for all 2-min SPOC LC products for a TIC (strict timeout)."""
    payload = {
        "service": "Mast.Caom.Filtered",
        "format": "json",
        "params": {
            "columns": "obs_id,t_exptime,dataURL,s_ra,s_dec,sequence_number",
            "filters": [
                {"paramName": "obs_collection", "values": ["TESS"]},
                {"paramName": "provenance_name", "values": ["SPOC"]},
                {"paramName": "dataproduct_type", "values": ["timeseries"]},
                {"paramName": "target_name", "values": [str(tic)]},
            ],
        },
    }
    def call():
        r = sess.post(MAST_INVOKE_URL, data={"request": json.dumps(payload)}, timeout=(10, 20))
        r.raise_for_status()
        return r.json().get("data", [])

    rows = None
    if not _skip_caom():
        try:
            rows = _with_retries(call)
        except Exception as e:
            if not USE_STATIC_FALLBACK:
                return [], np.nan, np.nan, f"MAST_ERR:{str(e)[:25]}"
            _caom_failed(e)
    if rows is None:
        # the search service is down: the same files from the static archive
        try:
            in_sectors, ra, dec = _static_sectors(sess, tic)
            found = mast_static.spoc_sectors(sess, tic, in_sectors)
        except Exception as e:
            return [], np.nan, np.nan, f"MAST_ERR:static:{str(e)[:25]}"
        STATIC_FALLBACK_TICS.add(int(tic))
        return found, ra, dec, "OK"

    sec_map = {}
    ra, dec = np.nan, np.nan
    for row in rows:
        uri = str(row.get("dataURL", "") or "")
        expt = _flt(row.get("t_exptime"))
        if not uri.endswith("_lc.fits") or "fast-lc.fits" in uri:
            continue
        if np.isfinite(expt) and not (100.0 <= expt <= 140.0):
            continue
        m = re.search(r"-s(\d{4})-", uri)
        sec = int(m.group(1)) if m else int(_flt(row.get("sequence_number")) or 0)
        if sec <= 0:
            continue
        if not np.isfinite(ra):
            ra = _flt(row.get("s_ra"))
            dec = _flt(row.get("s_dec"))
        # Prefer latest URI if duplicate for same sector
        if sec not in sec_map or uri > sec_map[sec]:
            sec_map[sec] = uri

    # Sort sectors newest first
    sectors = sorted(sec_map.items(), key=lambda x: x[0], reverse=True)
    return sectors, ra, dec, "OK"


def query_gaia_dr3(sess, ra, dec, radius_arcsec=42.0):
    """Gaia DR3 sources around a J2000 position: ESA archive, VizieR copy as fallback.

    Returns ``(ruwe, non_single_star, G, n bright neighbours, neighbour text, table)``; the
    table has the target in its first row.  The target is the source that stood at the
    input position in 2000, so a fast-moving star is matched to itself.  Only the ESA
    archive is asked for the epoch-RV statistics; ``table.attrs["rv_columns"]`` says
    whether they are present.
    """
    cone = (f"CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})")
    adql_esa = (
        f"SELECT {GAIA_SELECT}, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
        f"FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS', ra, dec), {cone}) ORDER BY sep_arcsec ASC"
    )

    def esa():
        r = sess.post(GAIA_ESA_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_esa},
                      timeout=(10, 30))
        r.raise_for_status()
        return pd.read_csv(StringIO(r.text))

    rv_columns = True
    try:
        df = _with_retries(esa, attempts=3, wait=3.0)
    except Exception:
        rv_columns = False
        adql_viz = (
            f'SELECT Source AS source_id, RA_ICRS AS ra, DE_ICRS AS dec, pmRA AS pmra, pmDE AS pmdec, Gmag AS phot_g_mean_mag, RUWE AS ruwe, NSS AS non_single_star, '
            f"DISTANCE(POINT('ICRS', RA_ICRS, DE_ICRS), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
            f'FROM "I/355/gaiadr3" '
            f"WHERE 1=CONTAINS(POINT('ICRS', RA_ICRS, DE_ICRS), {cone}) "
            f"ORDER BY sep_arcsec ASC"
        )
        try:
            r = sess.post(VIZIER_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql_viz}, timeout=(10, 20))
            r.raise_for_status()
            df = pd.read_csv(StringIO(r.text))
        except Exception as e:
            return np.nan, np.nan, np.nan, -1, f"ERR:{str(e)[:25]}", pd.DataFrame()

    if df is None or df.empty:
        return np.nan, np.nan, np.nan, 0, "NONE", pd.DataFrame()
    _, tgt = eb_guards.gaia_at_epoch(df, ra, dec, eb_guards.GAIA_DR3_EPOCH)
    if tgt is not None and tgt != df.index[0]:
        df = pd.concat([df.loc[[tgt]], df.drop(index=tgt)]).reset_index(drop=True)
    df.attrs["rv_columns"] = rv_columns
    prim = df.iloc[0]
    g_prim = _flt(prim.get("phot_g_mean_mag"))
    ruwe = _flt(prim.get("ruwe"))
    nss = _flt(prim.get("non_single_star"))
    nb = df.iloc[1:].copy()
    if nb.empty:
        return ruwe, nss, g_prim, 0, "NONE", df
    nb["dG"] = nb["phot_g_mean_mag"] - g_prim
    bright = nb[nb["dG"] < 4.0]
    if len(bright) > 0:
        w = bright.sort_values("dG").iloc[0]
        nb_str = f"sep={w['sep_arcsec']:.1f}\", dG={w['dG']:+.2f}"
    else:
        nb_str = f"faintest sep={nb.iloc[0]['sep_arcsec']:.1f}\", dG={nb.iloc[0]['dG']:+.2f}"
    return ruwe, nss, g_prim, len(bright), nb_str, df


def gaia_single_star_gate(gaia_row, rv_columns=True):
    """Gaia DR3 single-star gates on the target's own row.

    Returns ``(reject reason or "", fields for the candidate record)``.  RUWE <= 1.4 is
    Gaia's usual single-star threshold; 1.4-2.5 may be a wide companion (planets in
    binaries are common), so it is flagged, not rejected.  ``gaia_rv_status`` is
    ``UNVERIFIED`` when the row comes from a source without the epoch-RV statistics.
    """
    ruwe = _flt(gaia_row.get("ruwe"))
    nss = _flt(gaia_row.get("non_single_star"))
    if rv_columns:
        rv = eb_guards.gaia_rv_binary_flag(
            gaia_row.get("rv_amplitude_robust"), gaia_row.get("rv_chisq_pvalue"), gaia_row.get("rv_renormalised_gof"),
            gaia_row.get("rv_nb_transits"), gaia_row.get("rv_template_teff"))
    else:
        rv = eb_guards.GaiaRVVerdict("UNVERIFIED", "Gaia RV statistics not retrieved")
    src = gaia_row.get("source_id")
    cmd = eb_guards.cmd_excess(gaia_row.get("phot_g_mean_mag"), gaia_row.get("bp_rp"), gaia_row.get("parallax"))
    cmd_bright = (np.isfinite(cmd.mag) and cmd.mag >= CMD_FLAG_MAG and cmd.sigma >= CMD_FLAG_SIGMA
                  and cmd.dist_pc <= CMD_MAX_DIST_PC)
    fields = {
        "gaia_source_id": "" if src is None or pd.isna(src) else str(int(src)),
        "gaia_ruwe": ruwe,
        "ruwe_flag": "ELEVATED_RUWE_POSSIBLE_COMPANION" if (np.isfinite(ruwe) and ruwe > RUWE_CLEAN) else "",
        "gaia_nss": 0 if not np.isfinite(nss) else int(nss),
        "gaia_gmag": _flt(gaia_row.get("phot_g_mean_mag")),
        "gaia_rv_status": rv.status,
        "gaia_rv_detail": rv.detail,
        "gaia_dist_pc": cmd.dist_pc,
        "gaia_bp_rp": _flt(gaia_row.get("bp_rp")),
        "cmd_excess_mag": cmd.mag,
        "cmd_excess_sigma": cmd.sigma,
        "cmd_flag": f"CMD_TOO_BRIGHT(+{cmd.mag:.2f}mag,{cmd.sigma:.1f}sig)" if cmd_bright else "",
    }
    if not np.isfinite(ruwe) or ruwe >= RUWE_REJECT:
        return f"GAIA_RUWE={ruwe:.2f}", fields
    if np.isfinite(nss) and nss != 0:
        return f"GAIA_NSS={int(nss)}", fields
    if rv.reject:
        return f"GAIA_RV_SB({rv.detail})", fields
    return "", fields


def fetch_tic_rows(sess, tics, chunk=400):
    """TIC-8 rows for many stars in a few MAST requests (J2000 position, proper motion, Tmag...)."""
    keep = ("ID", "ra", "dec", "pmRA", "pmDEC", "Tmag", "Teff", "rad", "lumclass", "contratio", "disposition")
    tics = sorted({int(t) for t in tics})
    rows = []
    for i in range(0, len(tics), chunk):
        payload = {
            "service": "Mast.Catalogs.Filtered.Tic", "format": "json", "pagesize": 2 * chunk, "page": 1,
            "params": {"columns": "*", "filters": [{"paramName": "ID", "values": [str(t) for t in tics[i:i + chunk]]}]},
        }

        def call():
            r = sess.post(MAST_INVOKE_URL, data={"request": json.dumps(payload)}, timeout=(10, 90))
            r.raise_for_status()
            d = r.json()
            if d.get("status") != "COMPLETE":
                raise RuntimeError(f"MAST TIC query status {d.get('status')}")
            return d.get("data", [])

        try:
            rows += [{k: row.get(k) for k in keep} for row in _with_retries(call, attempts=4, wait=3.0)]
        except Exception as e:
            print(f"    TIC bulk query failed for {len(tics[i:i + chunk])} stars ({str(e)[:60]}); "
                  "they will be looked up one by one.", flush=True)
    out = pd.DataFrame(rows, columns=keep).rename(columns={"ID": "tic"})
    for c in ("ra", "dec", "pmRA", "pmDEC", "Tmag", "Teff", "rad", "contratio"):
        out[c] = pd.to_numeric(out[c], errors="coerce")
    return out.dropna(subset=["tic", "ra", "dec"]).astype({"tic": np.int64}).drop_duplicates("tic")


def bulk_gaia_match(sess, stars, radius_arcsec=2.5, chunk=400):
    """Gaia DR3 counterparts of many stars in a few requests (table upload to the ESA archive).

    ``stars`` has ``tic, ra, dec`` (J2000, epoch 2000), ``pmRA, pmDEC`` (mas/yr) and
    ``Tmag``.  Positions are moved to Gaia's epoch first.  Per star the nearest source
    whose G magnitude fits the TESS magnitude (-0.5 < G - T < 3.5) is kept; a star with no
    such source is left out and is looked up on its own later.
    """
    ra16, dec16 = eb_guards.propagate_radec(stars["ra"], stars["dec"], stars["pmRA"], stars["pmDEC"],
                                            2000.0, eb_guards.GAIA_DR3_EPOCH)
    up = pd.DataFrame({"tic": stars["tic"].to_numpy(), "ra": ra16, "dec": dec16})
    cols = ", ".join("g." + c.strip() for c in GAIA_SELECT.split(","))
    query = (
        f"SELECT u.tic, DISTANCE(POINT(g.ra, g.dec), POINT(u.ra, u.dec))*3600.0 AS sep_arcsec, {cols} "
        f"FROM tap_upload.t AS u JOIN gaiadr3.gaia_source AS g "
        f"ON DISTANCE(POINT(u.ra, u.dec), POINT(g.ra, g.dec)) < {radius_arcsec / 3600.0:.8f}"
    )
    parts = []
    for i in range(0, len(up), chunk):
        buf = BytesIO()
        Table.from_pandas(up.iloc[i:i + chunk]).write(buf, format="votable")

        def call():
            r = sess.post(GAIA_ESA_TAP,
                          data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query, "UPLOAD": "t,param:t"},
                          files={"t": ("t.xml", buf.getvalue(), "application/x-votable+xml")}, timeout=(20, 240))
            r.raise_for_status()
            return pd.read_csv(StringIO(r.text))

        try:
            parts.append(_with_retries(call, attempts=4, wait=5.0))
        except Exception as e:
            print(f"    Gaia bulk match failed for {len(up.iloc[i:i + chunk])} stars ({str(e)[:60]}); "
                  "they will be looked up one by one.", flush=True)
    if not parts:
        return pd.DataFrame()
    g = pd.concat(parts, ignore_index=True).merge(stars[["tic", "Tmag"]], on="tic", how="left")
    dmag = g["phot_g_mean_mag"] - g["Tmag"]
    g = g[dmag.between(-0.5, 3.5) | g["Tmag"].isna()]
    return g.sort_values(["tic", "sep_arcsec"]).drop_duplicates("tic").reset_index(drop=True)


def bulk_star_prescreen(sess, tics):
    """``{tic: {"tic_row": ..., "gaia_row": ...}}`` from bulk TIC and Gaia requests.

    One Gaia cone search per star takes 3-9 s; this takes seconds for thousands of stars.
    A star missing from the result is not rejected: the pre-filter looks it up on its own.
    """
    tic_rows = fetch_tic_rows(sess, tics)
    if tic_rows.empty:
        return {}
    gaia = bulk_gaia_match(sess, tic_rows)
    if gaia.empty:
        return {}
    tic_by = tic_rows.set_index("tic")
    out = {}
    for _, grow in gaia.iterrows():
        tic = int(grow["tic"])
        out[tic] = {"tic_row": tic_by.loc[tic].to_dict(), "gaia_row": grow.to_dict()}
    return out


def query_simbad(sess, ra, dec, radius_arcsec=15.0):
    """Nearest SIMBAD object within ``radius_arcsec``: ``(text, otype)``; text starts with ``ERR:`` on failure."""
    adql = (
        f"SELECT main_id, otype, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra:.6f}, {dec:.6f}))*3600.0 AS sep_arcsec "
        f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, {radius_arcsec/3600.0:.6f})) = 1 "
        f"ORDER BY sep_arcsec ASC"
    )

    def call():
        r = sess.post(SIMBAD_TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, timeout=(10, 20))
        r.raise_for_status()
        return pd.read_csv(StringIO(r.text))

    try:
        df = _with_retries(call)
        if df.empty:
            return "NOT_IN_SIMBAD", ""
        row = df.iloc[0]
        return f"{row['main_id']} ({row['otype']}, {row['sep_arcsec']:.1f}\")", str(row["otype"])
    except Exception as e:
        return f"ERR:{str(e)[:25]}", ""


_EXOFOP_LOCK = threading.Lock()


def query_exofop_json(sess, tic):
    """Structured ExoFOP-TESS JSON novelty check (TOI=0, cTOI=0)."""
    url = f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}&json"

    def fetch():
        # One request at a time: simultaneous ones come back as an HTML error page.
        with _EXOFOP_LOCK:
            r = sess.get(url, timeout=(10, 30))
        r.raise_for_status()
        return r.json()

    try:
        d = _with_retries(fetch, attempts=3, wait=3.0)
        n_toi = len(d.get("tois", []) or [])
        n_ctoi = len(d.get("ctois", []) or [])
        n_tce = len(d.get("tces", []) or [])
        return f"TOI={n_toi},cTOI={n_ctoi},TCE={n_tce}", (n_toi == 0 and n_ctoi == 0)
    except Exception as e:
        # Fail closed: an unreachable ExoFOP means novelty is UNVERIFIED, not clean.
        return f"ERR:{str(e)[:20]}", False


def query_nea_novelty(sess, ra, dec):
    """Check NASA Exoplanet Archive pscomppars & Kepler KOI cumulative within 36 arcsec."""
    hits = []
    errors = []
    for tbl, cols in [
        ("pscomppars", "pl_name, hostname, pl_orbper"),
        ("cumulative", "kepoi_name, koi_disposition, koi_period"),
    ]:
        if tbl == "cumulative":
            # This table has no spatial index (CONTAINS fails with HTTP 400): use a box.
            dra = 0.01 / max(np.cos(np.radians(dec)), 1e-3)
            q = (f"SELECT {cols} FROM {tbl} WHERE ra BETWEEN {ra - dra:.6f} AND {ra + dra:.6f} "
                 f"AND dec BETWEEN {dec - 0.01:.6f} AND {dec + 0.01:.6f}")
        else:
            q = f"SELECT {cols} FROM {tbl} WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra:.6f}, {dec:.6f}, 0.01))=1"
        try:
            r = sess.post(NEA_TAP, data={"query": q, "format": "json"}, timeout=(10, 20))
            if r.status_code == 200:
                arr = r.json()
                if arr:
                    hits.append(f"{tbl}:{arr[0]}")
            else:
                errors.append(f"{tbl}:HTTP_{r.status_code}")
        except Exception as e:
            errors.append(f"{tbl}:{str(e)[:20]}")
    if hits:
        return "; ".join(hits)[:120], False
    if errors:
        # Fail closed: a failed query is UNVERIFIED, never "CLEAN".
        return "UNVERIFIED(" + "; ".join(errors)[:100] + ")", False
    return "CLEAN", True


def prefilter_one_candidate(sess, row, bulk=None):
    """Fast gate before any light curve is downloaded.

    Gaia DR3 (RUWE < 2.5, non_single_star == 0, no spectroscopic-binary RV scatter), at
    least one 2-min SPOC sector and two sectors in all, SIMBAD clean.  ``bulk`` is the
    output of :func:`bulk_star_prescreen`; with it the Gaia gates cost no request and the
    42-arcsec neighbour table is fetched only for stars that reach the final stage.
    A service that does not answer rejects the star under a ``SERVICE_ERROR_KEYS`` reason,
    which the run reports separately: nothing is treated as clean by default.
    """
    tic = int(row["tic"])
    pre = (bulk or {}).get(tic)
    gaia_fields, gaia_df, n_bright, nb_str = None, None, np.nan, ""
    if pre is not None:
        reason, gaia_fields = gaia_single_star_gate(pre["gaia_row"])
        if reason:
            return None, reason

    sectors, ra, dec, mstatus = query_mast_spoc_sectors(sess, tic)
    if mstatus != "OK":
        return None, f"MAST_ERR({mstatus})"
    if len(sectors) < 1 or not (np.isfinite(ra) and np.isfinite(dec)):
        return None, f"MAST_SECTORS({len(sectors)})"

    simbad_str, otype = query_simbad(sess, ra, dec)
    if simbad_str.startswith("ERR:"):
        return None, f"SIMBAD_UNAVAILABLE({simbad_str})"
    simbad_clean = not (
        any(bo.lower() == otype.lower() for bo in BAD_SIMBAD_OTYPES)
        or ("EB" in otype)
        or ("SB" in otype)
        or ("TT" in otype)
    )
    simbad_flag = ""
    if otype.lower() in SIMBAD_FLAG_ONLY_OTYPES:
        simbad_flag = f"SIMBAD_TYPE={otype}"
    elif not simbad_clean:
        return None, f"SIMBAD={otype}"

    if gaia_fields is None:
        _, _, _, n_bright, nb_str, gaia_df = query_gaia_dr3(sess, ra, dec)
        if n_bright == -1:
            return None, f"GAIA_UNAVAILABLE({nb_str})"
        if gaia_df.empty:
            return None, "GAIA_RUWE=nan"  # no Gaia DR3 source at all
        reason, gaia_fields = gaia_single_star_gate(gaia_df.iloc[0], rv_columns=gaia_df.attrs.get("rv_columns", False))
        if reason:
            return None, reason

    # Sectors with only full-frame-image data can still confirm the transit independently.
    two_min = {sec for sec, _ in sectors}
    ffi = {}
    if USE_FFI:
        try:
            ffi = {sec: v for sec, v in query_mast_ffi_sectors(sess, tic).items() if sec not in two_min}
        except Exception as e:
            return None, f"MAST_ERR(ffi:{str(e)[:25]})"
    if len(two_min) + len(ffi) < 2:
        return None, f"MAST_SECTORS({len(two_min)}+{len(ffi)}ffi)"

    rec = row.to_dict()
    rec.update(gaia_fields)
    tic_row = pre["tic_row"] if pre is not None else {}
    rec.update({
        "ra": ra,
        "dec": dec,
        "n_spoc_sectors": len(sectors),
        "spoc_sectors_list": sectors,  # list of (sec, uri) newest first
        "ffi_sectors": ffi,  # {sec: (uri, kind, cadence_s)} for sectors without 2-min data
        "gaia_bright_nb": n_bright,
        "gaia_worst_nb": nb_str,
        "simbad": simbad_str,
        "simbad_otype": otype,
        "simbad_flag": simbad_flag,
        "tic_contratio": _flt(tic_row.get("contratio")),
        "tic_lumclass": str(tic_row.get("lumclass") or ""),
        "_gaia_df": gaia_df,  # None: fetched in the final stage
    })
    return rec, "PREFILTER_PASS"


def detrend_transit_masked(t, f, period_d, t0_btjd, dur_d, pts_per_day=720.0):
    """Normalised flux with the slow trend removed and the transits left in.

    The work is done in discovery_pipeline/common/lc_detrend.py.  Same mask and filter as
    before 2026-12-13; what changed is the bridge across each masked transit, which was a
    line between two single noisy samples and gave every transit depth a random error of
    several times the photon noise (numbers in that module).
    """
    return lc_detrend.detrend_transit_masked(t, f, period_d, t0_btjd, dur_d, pts_per_day)


def _read_lc(sess, uri, kind, cache=None):
    """Read a SPOC 2-min, TESS-SPOC FFI or QLP FFI light curve into common arrays."""
    if cache is not None and uri in cache:
        return cache[uri]
    lc = _read_lc_uncached(sess, uri, kind)
    if cache is not None:
        cache[uri] = lc
    return lc


def _read_lc_uncached(sess, uri, kind):
    raw_bytes = _with_retries(
        lambda: safe_get_bytes(sess, MAST_DL_BASE + uri, connect_timeout=10, read_timeout=20, max_total_sec=35),
        attempts=2, wait=2.0)
    with fits.open(BytesIO(raw_bytes)) as hdul:
        hdr, hdr1, data = hdul[0].header, hdul[1].header, hdul[1].data
        cols = data.columns.names

        def col(*names):
            for n in names:
                if n in cols:
                    return np.array(data[n], dtype=float)
            return np.full(len(data), np.nan)

        t = col("TIME")
        if kind == "QLP":
            # QLP: SAP_FLUX raw; KSPSAP_FLUX (S1-55) / DET_FLUX (S56+) already detrended.
            pdc, sap = col("KSPSAP_FLUX", "DET_FLUX"), col("SAP_FLUX")
            c1, c2 = col("SAP_X"), col("SAP_Y")
        else:
            pdc, sap = col("PDCSAP_FLUX"), col("SAP_FLUX")
            c1, c2 = col("MOM_CENTR1"), col("MOM_CENTR2")
        q = np.array(data["QUALITY"], dtype=int) if "QUALITY" in cols else np.zeros(len(t), int)
        dt = np.nanmedian(np.diff(t)) if len(t) > 2 else np.nan
        return {
            "t": t, "pdc": pdc, "sap": sap, "bkg": col("SAP_BKG"), "q": q, "c1": c1, "c2": c2,
            "tmag": _flt(hdr.get("TESSMAG")), "teff": _flt(hdr.get("TEFF")), "rad": _flt(hdr.get("RADIUS")),
            "crowdsap": _flt(hdr1.get("CROWDSAP")),
            "cadence_s": float(dt * 86400.0) if np.isfinite(dt) else 120.0,
        }


def download_and_measure_sector(sess, sec, uri, p_d, t0_btjd, dur_d, kind="SPOC", cache=None):
    """Download one light curve (SPOC 2-min, TESS-SPOC FFI or QLP FFI) and measure the transit.

    QLP has no PDCSAP (its detrended flux stands in), uses SAP_X/SAP_Y as centroids and
    has no CROWDSAP, so the crowding gate is skipped for QLP only.
    """
    try:
        lc = _read_lc(sess, uri, kind, cache)
    except Exception as e:
        return None, f"DL_ERR:{str(e)[:20]}"
    t, pdc, sap, bkg, q, c1, c2 = (lc[k] for k in ("t", "pdc", "sap", "bkg", "q", "c1", "c2"))
    tmag, teff, rad, crowdsap, cadence_s = (lc[k] for k in ("tmag", "teff", "rad", "crowdsap", "cadence_s"))
    pts_per_day = 86400.0 / max(cadence_s, 1.0)
    if kind == "QLP" and not np.isfinite(crowdsap):
        crowdsap = 1.0  # not provided by QLP; crowding is covered by the Gaia and TPF gates
    if not (np.isfinite(crowdsap) and crowdsap > 0.80):
        return None, f"CROWDSAP={crowdsap:.3f}"
    max_rstar = ACTIVE_CUTS.max_sradius if ACTIVE_CUTS.max_sradius is not None else np.inf
    if np.isfinite(rad) and rad >= max_rstar:
        return None, f"RSTAR={rad:.2f}"

    good = np.isfinite(t) & np.isfinite(pdc) & np.isfinite(sap) & (q == 0) & (pdc > 0) & (sap > 0)
    t, pdc, sap, bkg, c1, c2 = t[good], pdc[good], sap[good], bkg[good], c1[good], c2[good]
    if len(t) < 10.0 * pts_per_day:  # at least ~10 days of good data, any cadence
        return None, "SHORT_LC"

    flux = detrend_transit_masked(t, pdc, p_d, t0_btjd, dur_d, pts_per_day)
    sap_flux = detrend_transit_masked(t, sap, p_d, t0_btjd, dur_d, pts_per_day)

    dt = np.diff(t)
    gap_idx = np.where(dt > 0.15)[0]
    bad = np.zeros(len(t), dtype=bool)
    for gi in gap_idx:
        bad[(t > t[gi] - 0.12) & (t < t[gi + 1] + 0.12)] = True

    phase = ((t - t0_btjd + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = (~bad) & (np.abs(phase) <= 0.45 * dur_d)
    oot = (~bad) & (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.6, 3.5 * dur_d))

    n_in = int(np.sum(in_tr))
    n_oot = int(np.sum(oot))
    min_in = max(4, int(0.5 * 0.9 * dur_d * pts_per_day))  # ~half of one transit's in-transit points
    if n_in < min_in or n_oot < 10 * min_in:
        return None, "NO_TRANSIT_IN_SEC"

    oot_med = float(np.median(flux[oot]))
    oot_sig = 1.4826 * float(np.median(np.abs(flux[oot] - oot_med)))
    if not np.isfinite(oot_sig) or oot_sig <= 0:
        return None, "BAD_OOT_SIG"

    pdc_depth = float(oot_med - np.mean(flux[in_tr]))
    pdc_snr = pdc_depth / (oot_sig / np.sqrt(n_in))

    sap_med = float(np.median(sap_flux[oot]))
    sap_sig = 1.4826 * float(np.median(np.abs(sap_flux[oot] - sap_med)))
    sap_depth = float(sap_med - np.mean(sap_flux[in_tr]))
    sap_snr = sap_depth / (sap_sig / np.sqrt(n_in)) if sap_sig > 0 else 0.0

    # Background check
    valid_b = np.isfinite(bkg)
    in_b, oot_b = in_tr & valid_b, oot & valid_b
    if np.sum(in_b) >= min_in and np.sum(oot_b) >= 30:
        bkg_med = float(np.median(bkg[oot_b]))
        bkg_mad = 1.4826 * float(np.median(np.abs(bkg[oot_b] - bkg_med)))
        bkg_sig = float(np.median(bkg[in_b]) - bkg_med) / (bkg_mad / np.sqrt(np.sum(in_b))) if bkg_mad > 0 else 0.0
    else:
        bkg_sig = np.nan

    # Moment centroid check
    valid_c = np.isfinite(c1) & np.isfinite(c2)
    in_c, oot_c = in_tr & valid_c, oot & valid_c
    if np.sum(in_c) >= min_in and np.sum(oot_c) >= 30:
        dc1 = float(np.median(c1[in_c]) - np.median(c1[oot_c]))
        dc2 = float(np.median(c2[in_c]) - np.median(c2[oot_c]))
        s1 = 1.4826 * float(np.median(np.abs(c1[oot_c] - np.median(c1[oot_c])))) / np.sqrt(np.sum(in_c))
        s2 = 1.4826 * float(np.median(np.abs(c2[oot_c] - np.median(c2[oot_c])))) / np.sqrt(np.sum(in_c))
        mom_dr_sig = float(np.hypot(dc1 / s1, dc2 / s2)) if (s1 > 0 and s2 > 0) else np.nan
        mom_shift_px = float(np.hypot(dc1, dc2))
    else:
        mom_dr_sig, mom_shift_px = np.nan, np.nan

    tr_idx = np.round((t - t0_btjd) / p_d).astype(int)
    n_transits = len(np.unique(tr_idx[in_tr]))

    return {
        "sector": sec,
        "uri": uri,
        "kind": kind,
        "cadence_s": cadence_s,
        "t0_used": t0_btjd,
        "n_cycle": int(np.round((float(np.median(t)) - t0_btjd) / p_d)),
        "tmag": tmag,
        "teff": teff,
        "rad": rad,
        "crowdsap": crowdsap,
        "n_in": n_in,
        "n_transits": n_transits,
        "pdc_depth": pdc_depth,
        "pdc_depth_ppm": pdc_depth * 1e6,
        "pdc_snr": pdc_snr,
        "oot_sig": oot_sig,
        "sap_depth": sap_depth,
        "sap_snr": sap_snr,
        "bkg_sig": bkg_sig,
        "mom_dr_sig": mom_dr_sig,
        "mom_shift_px": mom_shift_px,
        "_data": (t, flux, sap_flux, bkg, bad),
    }, "OK"


def vet_multisector_candidate(sess, rec, max_sectors_dl=4, max_ffi_dl=4, return_failed=False):
    """Confirm the signal in >= 2 independent sectors and run the light-curve tests.

    Uses up to 4 SPOC 2-min sectors plus up to 4 full-frame-image sectors (TESS-SPOC,
    else QLP) for sectors without 2-min data.  Returns ``(candidate, "MULTISEC_PASS")`` or
    ``(None, first failed test)``.  Every test is evaluated even after one has failed and
    the candidate's ``fail_reasons`` lists them all; with ``return_failed`` a failing
    candidate is returned too, which is how ``tools/benchmark_lightcurve_stage.py``
    measures each test against confirmed planets and known false positives.
    """
    p_d = float(rec["tce_period"])
    t0 = float(rec["tce_time0bt"])
    dur_hr = float(rec["tce_duration_hr"])
    dur_d = dur_hr / 24.0

    # The TCE's own sectors pin the ephemeris, so up to two of them are always used; the
    # rest are the newest ones, which give the longest baseline.
    spoc = list(rec["spoc_sectors_list"])
    s_lo, s_hi = _flt(rec.get("ms_s_start")), _flt(rec.get("ms_s_end"))
    anchors = [x for x in spoc if np.isfinite(s_lo) and np.isfinite(s_hi) and s_lo <= x[0] <= s_hi][:2]
    others = [x for x in spoc if x not in anchors][:max(max_sectors_dl - len(anchors), 0)]
    sec_list = [(sec, uri, "SPOC") for sec, uri in sorted(anchors + others, key=lambda x: x[0], reverse=True)]
    ffi = rec.get("ffi_sectors") or {}
    sec_list += [(sec, ffi[sec][0], ffi[sec][1]) for sec in sorted(ffi, reverse=True)[:max_ffi_dl]]
    cache = {}
    p_err = _flt(rec.get("tce_period_err"))
    if not (np.isfinite(p_err) and p_err > 0):
        p_err = 1e-4 * p_d  # typical single-sector SPOC precision
    p_err = max(p_err, 1e-5 * p_d)
    # A sector confirms the signal with SNR >= 4 and at least half the catalogued depth
    # (150 ppm is enough for deeper signals).
    tce_depth = _flt(rec.get("tce_depth_ppm"))
    min_sec_depth = min(150.0, 0.5 * tce_depth) if np.isfinite(tce_depth) and tce_depth > 0 else 150.0

    sec_results = []
    crowding, spoc_crowding = [], []
    n_dl_err = 0
    for sec, uri, kind in sec_list:
        sres, status = download_and_measure_sector(sess, sec, uri, p_d, t0, dur_d, kind=kind, cache=cache)
        if isinstance(status, str) and status.startswith("CROWDSAP="):
            crowding.append(_flt(status.split("=", 1)[1]))
            if kind == "SPOC":
                spoc_crowding.append(crowding[-1])
        if isinstance(status, str) and status.startswith("DL_ERR"):
            n_dl_err += 1
        if sres is None:
            continue
        # The catalogued ephemeris drifts off the transit with every orbit away from the
        # sectors it was fitted to.  Outside those sectors, look for the transit near the
        # predicted time:
        #  * a sector that does not confirm is searched over 3x the period error (at least
        #    one duration), with a stricter SNR bar;
        #  * a sector that does confirm is usually still a little off, which makes the
        #    transit look shallower there (most "depth differs between sectors" and
        #    "odd and even transits differ" verdicts on confirmed planets were this), so
        #    it is re-centred within one duration when that gains at least 1 in SNR.
        # The refit below then puts all sectors on one linear ephemeris.
        n_cyc = abs(sres["n_cycle"])
        confirms = sres["pdc_snr"] >= 4.0 and sres["pdc_depth_ppm"] >= min_sec_depth
        in_tce_span = bool(np.isfinite(s_lo) and np.isfinite(s_hi) and s_lo <= sec <= s_hi)
        room = 0.5 * p_d - 2.0 * dur_d
        if confirms:
            window = 0.0 if in_tce_span else min(dur_d, room)
            step = dur_d / 8.0
        else:
            window = min(3.0 * n_cyc * p_err if in_tce_span else max(3.0 * n_cyc * p_err, dur_d), room)
            step = max(dur_d / 6.0, 2.0 * window / 120.0)
        if window > 0.25 * dur_d:
            best = None
            for sh in np.arange(-window, window + 1e-12, step):
                r2, _ = download_and_measure_sector(sess, sec, uri, p_d, t0 + sh, dur_d, kind=kind, cache=cache)
                if r2 is not None and (best is None or r2["pdc_snr"] > best["pdc_snr"]):
                    best = r2
            if best is not None and best["pdc_snr"] >= (sres["pdc_snr"] + 1.0 if confirms else 6.0):
                best["shifted"] = True
                sres = best
        sec_results.append(sres)

    # QLP gives no crowding value. If SPOC's own 2-min data for this star say the
    # aperture is crowded, a QLP confirmation is no better (TIC 388349729: QLP-only
    # 0.8% "transits", SPOC CROWDSAP 0.49-0.61).
    if spoc_crowding and any(s.get("kind") == "QLP" for s in sec_results):
        return None, f"CROWDED_FIELD(SPOC CROWDSAP={min(spoc_crowding):.2f})"
    # Too few sectors left because the aperture is crowded: say so.
    if len(sec_results) < 2 and crowding and len(sec_results) + len(crowding) >= 2:
        return None, f"CROWDED_FIELD(CROWDSAP={min(crowding):.2f} in {len(crowding)} sectors)"

    # Confirming sectors: SNR >= 4.0 and positive depth
    confirming = [s for s in sec_results if s["pdc_snr"] >= 4.0 and s["pdc_depth_ppm"] >= min_sec_depth]
    if len(confirming) < 2 and n_dl_err:
        # Not a verdict on the star: light curves that could have confirmed it never arrived.
        return None, f"LC_DOWNLOAD_FAILED({n_dl_err} of {len(sec_list)} light curves)"
    if len(sec_results) < 2:
        return None, f"FEW_CLEAN_SECTORS({len(sec_results)})"
    if len(confirming) < 2:
        snrs = ",".join(f"S{s['sector']}:{s['pdc_snr']:.1f}" for s in sec_results)
        return None, f"NOT_2SEC_CONFIRMED({snrs})"

    # Refit a linear ephemeris from the per-sector transit times, then re-measure every
    # confirming sector on it so the stitched light curve is aligned.  A sector whose
    # searched epoch does not fit one period with the others was a noise peak, not the
    # transit: it is dropped (it no longer confirms) instead of condemning the star.
    ephem_shifted = any(s.get("shifted") for s in confirming)
    n_ephem_dropped = 0
    if ephem_shifted:
        while True:
            n = np.array([s["n_cycle"] for s in confirming], dtype=float)
            tm = np.array([s["t0_used"] + s["n_cycle"] * p_d for s in confirming], dtype=float)
            A = np.vstack([np.ones_like(n), n]).T
            (t0_new, p_new), *_ = np.linalg.lstsq(A, tm, rcond=None)
            resid = np.abs(tm - (t0_new + p_new * n))
            shifted_idx = [i for i, s_ in enumerate(confirming) if s_.get("shifted")]
            if len(confirming) >= 3 and np.max(resid) > 0.5 * dur_d and shifted_idx:
                worst = max(shifted_idx, key=lambda i: resid[i])
                confirming = confirming[:worst] + confirming[worst + 1:]
                n_ephem_dropped += 1
                continue
            break
        if len(confirming) < 2:
            return None, f"EPHEM_INCONSISTENT({n_ephem_dropped} sectors dropped)"
        if abs(p_new / p_d - 1.0) > 0.01:
            return None, f"EPHEM_JUMP(P {p_d:.5f}->{p_new:.5f})"
        if any(s_.get("shifted") for s_ in confirming):
            p_d, t0 = float(p_new), float(t0_new)
            remeasured = []
            for s0 in confirming:
                r2, _ = download_and_measure_sector(sess, s0["sector"], s0["uri"], p_d, t0, dur_d, kind=s0["kind"], cache=cache)
                if r2 is not None and r2["pdc_snr"] >= 4.0:
                    remeasured.append(r2)
            if len(remeasured) < 2:
                return None, "EPHEM_REFIT_LOST"
            confirming = remeasured
        else:
            ephem_shifted = False

    # Combine all confirming sectors into stitched light curve
    t_all = np.concatenate([s["_data"][0] for s in confirming])
    f_all = np.concatenate([s["_data"][1] for s in confirming])
    sap_all = np.concatenate([s["_data"][2] for s in confirming])
    bkg_all = np.concatenate([s["_data"][3] for s in confirming])
    bad_all = np.concatenate([s["_data"][4] for s in confirming])

    phase = ((t_all - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = (~bad_all) & (np.abs(phase) <= 0.45 * dur_d)
    oot = (~bad_all) & (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.6, 3.5 * dur_d))

    n_in = int(np.sum(in_tr))
    if n_in < 15 or np.sum(oot) < 80:
        return None, "STITCH_FEW_PTS"

    # From here on every test is evaluated; the failures are collected, not returned at
    # once.  Tests in WARN_ONLY_TESTS are reported but do not reject.
    fails, warns = [], []
    if rec.get("simbad_flag"):
        warns.append(rec["simbad_flag"])

    def verdict(name, text):
        (warns if name in WARN_ONLY_TESTS else fails).append(text)

    oot_med = float(np.median(f_all[oot]))
    oot_sig = 1.4826 * float(np.median(np.abs(f_all[oot] - oot_med)))
    pdc_depth = float(oot_med - np.mean(f_all[in_tr]))
    pdc_depth_ppm = pdc_depth * 1e6
    pdc_snr = pdc_depth / (oot_sig / np.sqrt(n_in)) if oot_sig > 0 else 0.0

    min_depth = ACTIVE_CUTS.min_depth_ppm if ACTIVE_CUTS.min_depth_ppm is not None else 0.0
    max_depth = ACTIVE_CUTS.max_depth_ppm if ACTIVE_CUTS.max_depth_ppm is not None else np.inf
    if not (min_depth <= pdc_depth_ppm <= max_depth):
        fails.append(f"STITCH_DEPTH={pdc_depth_ppm:.0f}")
    if len({s["cadence_s"] // 10 for s in confirming}) > 1:
        # Mixed cadences: pooled point scatter is meaningless, combine per-sector SNRs instead.
        pdc_snr = float(np.sqrt(np.sum([s["pdc_snr"] ** 2 for s in confirming])))
    min_stitch_snr = min(9.0, ACTIVE_CUTS.min_snr) if ACTIVE_CUTS.min_snr is not None else 9.0
    if pdc_snr < min_stitch_snr:
        fails.append(f"STITCH_SNR={pdc_snr:.1f}")

    # Depth consistency across confirming sectors (deepest against shallowest)
    deps = np.array([s["pdc_depth_ppm"] for s in confirming], dtype=float)
    errs = np.array([s["pdc_depth_ppm"] / max(s["pdc_snr"], 1e-9) for s in confirming], dtype=float)
    i_hi, i_lo = int(np.argmax(deps)), int(np.argmin(deps))
    depth_ratio_secs = float(deps[i_hi] / max(deps[i_lo], 1.0))
    depth_diff_sig = float((deps[i_hi] - deps[i_lo]) / max(np.hypot(errs[i_hi], errs[i_lo]), 1e-9))
    if depth_ratio_secs >= SEC_DEPTH_EXTREME_RATIO and depth_diff_sig >= 5.0:
        fails.append(f"SEC_DEPTH_EXTREME(r={depth_ratio_secs:.2f},{depth_diff_sig:.1f}sig)")
    elif depth_ratio_secs > SEC_DEPTH_MAX_RATIO:
        verdict("SEC_DEPTH_MISMATCH", f"SEC_DEPTH_MISMATCH(r={depth_ratio_secs:.2f},{depth_diff_sig:.1f}sig)")

    # Stellar parameters from best confirming sector FITS header (fallback TCE CSV)
    # TPF difference imaging needs a 2-min SPOC sector; prefer the best of those.
    spoc_conf = [s for s in confirming if s.get("kind") == "SPOC"]
    best_s = max(spoc_conf or confirming, key=lambda s: s["pdc_snr"])
    tmag = best_s["tmag"]
    teff = best_s["teff"] if np.isfinite(best_s["teff"]) else _flt(rec.get("tce_steff"))
    rad = best_s["rad"] if np.isfinite(best_s["rad"]) else _flt(rec.get("tce_sradius"))
    # SPOC falls back to the Sun's temperature and radius when the TIC has none.  The planet
    # radius and the duration test then rest on a guess.  (TIC 30733969: a "16 Re" dip on a
    # star 1.7 kpc away, which at its brightness is larger than the Sun, so the companion is
    # the size of a small star.)
    if teff == 5780.0 and rad == 1.0:
        warns.append("STAR_PARAMS_ASSUMED(solar)")
    crowdsap = float(np.mean([s["crowdsap"] for s in confirming]))
    # A transit cannot outlast a central crossing of its host (a much longer one is an
    # eclipse of some larger star blended in), and one far shorter is a grazing eclipse.
    # Without duration limits in the cuts, only 2x the central duration is rejected.
    dur_reason = eb_guards.duration_reject_reason(
        dur_d * 24.0, p_d, rad,
        lo=ACTIVE_CUTS.min_duration_ratio if ACTIVE_CUTS.min_duration_ratio is not None else 0.0,
        hi=ACTIVE_CUTS.max_duration_ratio if ACTIVE_CUTS.max_duration_ratio is not None else 2.0)
    if dur_reason:
        fails.append(dur_reason)
    dur_ratio = eb_guards.duration_ratio(dur_d * 24.0, p_d, rad)

    rp_rearth = float(rad * np.sqrt(max(pdc_depth, 0.0)) * 109.076) if np.isfinite(rad) else _flt(rec.get("tce_prad"))
    min_rp = ACTIVE_CUTS.min_prad if ACTIVE_CUTS.min_prad is not None else 0.0
    max_rp = ACTIVE_CUTS.max_prad if ACTIVE_CUTS.max_prad is not None else np.inf
    if np.isfinite(rp_rearth) and not (min_rp < rp_rearth < max_rp):
        fails.append(f"RP={rp_rearth:.1f}Re")

    # V-shape check
    core_tr = (~bad_all) & (np.abs(phase) <= 0.18 * dur_d)
    v_ratio = float(oot_med - np.mean(f_all[core_tr])) / pdc_depth if (np.sum(core_tr) >= 5 and pdc_depth > 0) else 1.0
    if v_ratio > 1.55:
        fails.append(f"VSHAPE={v_ratio:.2f}")

    # Anti-flare / spot-bump guard immediately outside transit (kills V* MX Lup / L 415-204 artifacts!)
    # Per sector, so noisy FFI sectors are judged against their own scatter (a 99th
    # percentile is ~2.3 sigma, so without a noise floor ordinary scatter trips the guard).
    for s_c in confirming:
        t_s, f_s, _, _, bad_s = s_c["_data"]
        ph_s = ((t_s - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
        near_s = (~bad_s) & (np.abs(ph_s) > 0.6 * dur_d) & (np.abs(ph_s) <= 2.5 * dur_d)
        if np.sum(near_s) >= 20:
            base_s = float(np.median(f_s[(~bad_s) & (np.abs(ph_s) > 1.2 * dur_d)]))
            up_p99 = float(np.percentile(f_s[near_s] - base_s, 99))
            if up_p99 > max(1.5 * pdc_depth, 4.0 * s_c["oot_sig"], 0.003):
                fails.append(f"FLARE_NEAR(S{s_c['sector']},{up_p99*1e6:.0f}ppm)")
                break

    # SAP/PDC consistency
    sap_med = float(np.median(sap_all[oot]))
    sap_sig = 1.4826 * float(np.median(np.abs(sap_all[oot] - sap_med)))
    sap_depth = float(sap_med - np.mean(sap_all[in_tr]))
    sap_depth_sig = sap_depth / (sap_sig / np.sqrt(n_in)) if sap_sig > 0 else 0.0
    sap_pdc_ratio = sap_depth / pdc_depth if pdc_depth > 0 else 0.0
    if sap_depth_sig < 4.0 or not (0.45 <= sap_pdc_ratio <= 1.85):
        fails.append(f"SAP_MISMATCH(sig={sap_depth_sig:.1f},r={sap_pdc_ratio:.2f})")

    # Background level in transit against out of transit (median over the sectors)
    bkg_sigs = [s["bkg_sig"] for s in confirming if np.isfinite(s["bkg_sig"])]
    med_bkg_sig = float(np.median(bkg_sigs)) if bkg_sigs else np.nan
    if np.isfinite(med_bkg_sig) and abs(med_bkg_sig) >= BKG_EXTREME_SIGMA:
        fails.append(f"BKG_EXTREME={med_bkg_sig:+.1f}")
    elif not np.isfinite(med_bkg_sig) or abs(med_bkg_sig) >= BKG_MAX_SIGMA:
        verdict("BKG_SIG", f"BKG_SIG={med_bkg_sig:+.2f}")

    # Odd vs Even across stitched sectors
    tr_idx = np.round((t_all - t0) / p_d).astype(int)
    in_odd = in_tr & ((tr_idx % 2) != 0)
    in_even = in_tr & ((tr_idx % 2) == 0)
    n_transits_total = len(np.unique(tr_idx[in_tr]))
    n_odd_tr, n_even_tr = len(np.unique(tr_idx[in_odd])), len(np.unique(tr_idx[in_even]))
    if np.sum(in_odd) >= 6 and np.sum(in_even) >= 6:
        d_odd = float(oot_med - np.mean(f_all[in_odd]))
        d_even = float(oot_med - np.mean(f_all[in_even]))
        se_oe = oot_sig * np.sqrt(1.0 / np.sum(in_odd) + 1.0 / np.sum(in_even))
        odd_even_sig = abs(d_odd - d_even) / se_oe if se_oe > 0 else 0.0
        odd_even_frac = abs(d_odd - d_even) / max(abs(d_odd), abs(d_even), 1e-9)
    else:
        odd_even_sig, odd_even_frac = np.nan, np.nan

    # The gate uses per-transit depths: the white-noise statistic above (kept for the
    # record) both missed an EB (16% at SNR 300: TIC 232637327) and gave confirmed hot
    # Jupiters 9-13 sigma. Per-transit: 9 confirmed planets 0.1-2.5 sigma, that EB 6.6.
    oe = eb_guards.odd_even_test(t_all, f_all, p_d, t0, dur_d, good=~bad_all)
    if np.isfinite(oe.sig) and oe.sig >= 4.0 and oe.frac >= 0.05:
        fails.append(f"ODD_EVEN(sig={oe.sig:.1f},frac={oe.frac:.2f},per-transit)")
    # Odd/even timing: twin stars on a slightly eccentric orbit, found at half their period,
    # have equal depths and an empty phase-0.5 window; only their mid-times alternate.
    oet = eb_guards.odd_even_timing_test(t_all, f_all, p_d, t0, dur_d, good=~bad_all)
    if (np.isfinite(oet.sig) and oet.sig >= ODD_EVEN_TIMING_SIGMA
            and abs(oet.offset_min) >= max(1.0, ODD_EVEN_TIMING_MIN_FRAC * dur_d * 1440.0)):
        fails.append(f"ODD_EVEN_TIMING(dt={oet.offset_min:+.1f}min,sig={oet.sig:.1f},"
                     f"{oet.n_odd}/{oet.n_even} transits)")
    # The per-transit test has little power when single transits are faint, so a large
    # difference in the stitched statistic is reported as well.
    if np.isfinite(odd_even_sig) and odd_even_sig >= 5.0 and odd_even_frac >= ODD_EVEN_ALIAS_FRAC:
        # One parity carries (almost) the whole dip: the true period is 2 P, or the "transits"
        # are unrelated single events.
        fails.append(f"ODD_EVEN_ALIAS(sig={odd_even_sig:.1f},frac={odd_even_frac:.2f},{n_odd_tr}/{n_even_tr} transits)")
    elif np.isfinite(odd_even_sig) and odd_even_sig >= 5.0 and odd_even_frac >= 0.25:
        verdict("ODD_EVEN_STITCHED",
                f"ODD_EVEN_STITCHED(sig={odd_even_sig:.1f},frac={odd_even_frac:.2f},{n_odd_tr}/{n_even_tr} transits)")

    # Phase-0.5 secondary eclipse (and strong negative sinusoidal anti-dip) check
    phase_sec = ((t_all - (t0 + 0.5 * p_d) + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_sec = (~bad_all) & (np.abs(phase_sec) <= 0.45 * dur_d)
    sec_depth = np.nan
    if np.sum(in_sec) >= 10:
        sec_depth = float(oot_med - np.mean(f_all[in_sec]))
        sec_snr = sec_depth / (oot_sig / np.sqrt(np.sum(in_sec)))
        sec_ratio = sec_depth / pdc_depth if pdc_depth > 0 else 0.0
        if (sec_snr >= 3.5 and sec_ratio >= 0.25) or sec_snr <= -5.0:
            fails.append(f"SECONDARY(snr={sec_snr:.1f},r={sec_ratio:.2f})")
    else:
        sec_snr, sec_ratio = np.nan, np.nan

    # Whole-orbit secondary search (eccentric EBs put the second eclipse away from phase
    # 0.5).  The dip must recur from orbit to orbit, and it counts against the signal when
    # it is 10% of the primary or deeper than any occultation the planet could produce.
    # It needs 5 sigma anywhere in the orbit and 4 sigma at phase 0.5 (eb_guards.secondary_verdict).
    scan = eb_guards.scan_secondary_eclipse(t_all, f_all, p_d, t0, dur_d, pdc_depth, good=~bad_all)
    recur = eb_guards.secondary_recurrence(t_all, f_all, p_d, t0, dur_d, scan, good=~bad_all)
    max_occ_ppm = eb_guards.max_occultation_ppm(pdc_depth_ppm, p_d, rad, teff)
    scan_reason = eb_guards.secondary_verdict(scan, recur, max_occ_ppm)
    if scan_reason:
        fails.append(scan_reason)
    # Uniqueness: one isolated event elsewhere that rivals the transit (see EXTREME_GUARDS_NOTE).
    lone_reason = eb_guards.lone_event_verdict(scan, recur)
    if lone_reason:
        fails.append(lone_reason)

    # Moment centroid: how far the flux-weighted centroid moves in transit, in sigma and
    # as the distance of the varying source from the photocentre (shift / depth).
    mom_sigs = [s["mom_dr_sig"] for s in confirming if np.isfinite(s["mom_dr_sig"])]
    med_mom_sig = float(np.median(mom_sigs)) if mom_sigs else np.nan
    mom_offs = [s["mom_shift_px"] / (s["pdc_depth_ppm"] * 1e-6) for s in confirming
                if np.isfinite(s.get("mom_shift_px", np.nan)) and s["pdc_depth_ppm"] > 0]
    mom_offset_px = float(np.median(mom_offs)) if mom_offs else np.nan
    if np.isfinite(med_mom_sig) and med_mom_sig >= MOM_MIN_SIGMA:
        verdict("MOM_CENTR", f"MOM_CENTR={med_mom_sig:.1f}s({mom_offset_px:.2f}px from photocentre)")

    def sector_text(secs):
        return "; ".join(
            f"S{s['sector']}{'' if s.get('kind') == 'SPOC' else '/' + s.get('kind', '?')}:"
            f"{s['pdc_depth_ppm']:.0f}ppm({s['pdc_snr']:.1f}s)" for s in secs)

    sec_summary = sector_text(confirming)
    # The examined sectors that do not confirm.  Nobody picked them for showing the dip, so
    # together they say whether the signal is there outside the sectors that were
    # (eb_guards.other_sectors_depth, eb_guards.persistence_verdict).  Each is measured
    # exactly where the final ephemeris puts the transit.  No search around that time: the
    # sector search above already adopts a transit found within its window at 6 sigma, and
    # a variable star offers a dip within one duration of any time (TIC 26545738: a
    # brightening of 388 ppm at the predicted time, a 419 ppm "dip" 20 sigma deep nearby).
    conf_keys = {(s["sector"], s.get("kind")) for s in confirming}
    n_lo, n_hi = min(s["n_cycle"] for s in confirming), max(s["n_cycle"] for s in confirming)
    reach = OTHER_SECTOR_REACH * max(n_hi - n_lo, 1)
    rest, far = [], []
    for s0 in sec_results:
        if (s0["sector"], s0.get("kind")) in conf_keys:
            continue
        r2, _ = download_and_measure_sector(sess, s0["sector"], s0["uri"], p_d, t0, dur_d,
                                            kind=s0["kind"], cache=cache)
        if r2 is None or not (r2["oot_sig"] > 0 and r2["n_in"] > 0):
            continue
        # too far from the confirming sectors for the ephemeris to hold: recorded, not judged
        (far if max(n_lo - s0["n_cycle"], s0["n_cycle"] - n_hi) > reach else rest).append(r2)
    others = eb_guards.other_sectors_depth(
        [s["pdc_depth_ppm"] for s in rest],
        [1e6 * s["oot_sig"] / np.sqrt(s["n_in"]) for s in rest], pdc_depth_ppm)
    persist_reason = eb_guards.persistence_verdict(others)
    if persist_reason:
        fails.append(persist_reason)

    cand = {
        "tic": int(rec["tic"]),
        "ms_span": rec["ms_span"],
        "best_sector": int(best_s["sector"]),
        # TPF imaging needs a 2-min SPOC file; if only FFI sectors confirmed, image the
        # newest SPOC sector (the prefilter guarantees one) on the refit ephemeris.
        "best_lc_uri": best_s["uri"] if spoc_conf else rec["spoc_sectors_list"][0][1],
        "tpf_sector_confirming": bool(spoc_conf),
        "n_confirming_sectors": len(confirming),
        "confirming_sectors": sec_summary,
        "n_other_sectors": others.n,
        "n_far_sectors": len(far),
        "far_sectors": sector_text(far),
        "other_sectors": sector_text(rest),
        "other_depth_ppm": others.depth_ppm,
        "other_err_ppm": others.err_ppm,
        "other_missing_sig": others.missing_sig,
        "fail_reasons": " | ".join(fails),
        "warnings": " | ".join(warns),
        "ra": rec["ra"],
        "dec": rec["dec"],
        "tmag": tmag,
        "teff": teff,
        "radius_rsun": rad,
        "crowdsap": crowdsap,
        "period_d": p_d,
        "epoch_btjd": t0,
        "ephemeris_refit": ephem_shifted,
        "ephem_sectors_dropped": n_ephem_dropped,
        "duration_hr": dur_hr,
        "duration_ratio": dur_ratio,
        "n_transits_stitched": n_transits_total,
        "n_odd_even_transits": f"{n_odd_tr}/{n_even_tr}",
        "tce_model_snr": float(rec["tce_model_snr"]),
        "tce_depth_ppm": tce_depth,
        "tce_prad": _flt(rec.get("tce_prad")),
        "tce_impact": _flt(rec.get("tce_impact")),
        "pdc_depth_ppm": pdc_depth_ppm,
        "pdc_snr": pdc_snr,
        "sec_depth_ratio": depth_ratio_secs,
        "sec_depth_diff_sig": depth_diff_sig,
        "sap_depth_ppm": sap_depth * 1e6,
        "sap_depth_sig": sap_depth_sig,
        "sap_pdc_ratio": sap_pdc_ratio,
        "rp_rearth": rp_rearth,
        "v_ratio": v_ratio,
        "odd_even_sig": odd_even_sig,
        "odd_even_frac": odd_even_frac,
        "oe_transit_sig": oe.sig,
        "oe_transit_frac": oe.frac,
        "oe_n_odd_even": f"{oe.n_odd}/{oe.n_even}",
        "oe_timing_min": oet.offset_min,
        "oe_timing_sig": oet.sig,
        "oe_timing_n": f"{oet.n_odd}/{oet.n_even}",
        "sec_snr": sec_snr,
        "sec_ratio": sec_ratio,
        "sec_depth_ppm": sec_depth * 1e6,
        "sec_any_phase": scan.phase,
        "sec_any_snr": scan.snr,
        "sec_any_ratio": scan.ratio,
        "sec_any_depth_ppm": scan.depth * 1e6,
        "sec_any_orbits": f"{recur.n_orbits_dip}/{recur.n_orbits}",
        "sec_any_recurs": recur.recurs,
        "sec_any_snr_loo": recur.snr_without_deepest,
        "max_occultation_ppm": max_occ_ppm,
        "bkg_sig": med_bkg_sig,
        "mom_dr_sig": med_mom_sig,
        "mom_offset_px": mom_offset_px,
        "gaia_source_id": rec.get("gaia_source_id", ""),
        "gaia_ruwe": rec["gaia_ruwe"],
        "ruwe_flag": rec.get("ruwe_flag", ""),
        "gaia_nss": rec["gaia_nss"],
        "gaia_gmag": rec["gaia_gmag"],
        "gaia_rv_status": rec.get("gaia_rv_status", "UNVERIFIED"),
        "gaia_rv_detail": rec.get("gaia_rv_detail", ""),
        "gaia_dist_pc": rec.get("gaia_dist_pc", np.nan),
        "gaia_bp_rp": rec.get("gaia_bp_rp", np.nan),
        "cmd_excess_mag": rec.get("cmd_excess_mag", np.nan),
        "cmd_excess_sigma": rec.get("cmd_excess_sigma", np.nan),
        "cmd_flag": rec.get("cmd_flag", ""),
        "tic_contratio": rec.get("tic_contratio", np.nan),
        "tic_lumclass": rec.get("tic_lumclass", ""),
        "gaia_bright_nb": rec["gaia_bright_nb"],
        "gaia_worst_nb": rec["gaia_worst_nb"],
        "simbad": rec["simbad"],
        "simbad_otype": rec["simbad_otype"],
        "exofop_url": f"https://exofop.ipac.caltech.edu/tess/target.php?id={int(rec['tic'])}",
        "_stitched": (t_all, f_all, sap_all, bkg_all, bad_all),
        "_confirming": confirming,
        "_spoc_sectors": list(rec["spoc_sectors_list"]),
        "_ffi_sectors": sorted(rec.get("ffi_sectors") or {}),
        "_gaia_df": rec["_gaia_df"],
    }
    if not fails:
        return cand, "MULTISEC_PASS"
    return (cand if return_failed else None), fails[0]


def vet_with_log(sess, rec):
    """Light-curve vetting of one star, plus its row for lightcurve_results.csv.

    The row holds every measurement and the full list of failed tests, so a threshold can
    be re-examined afterwards without downloading the light curves again.  The candidate
    (with its arrays) is returned only when it passed.
    """
    cand, reason = vet_multisector_candidate(sess, rec, return_failed=True)
    row = {"tic": int(rec["tic"]), "result": reason}
    if cand is not None:
        row.update({k: v for k, v in cand.items() if not k.startswith("_")})
        if cand["fail_reasons"]:
            cand = None
    return cand, reason, row


def _read_tpf(sess, lc_uri):
    """(time, flux cube, aperture, WCS) of the 2-min TPF that goes with a SPOC light curve; quality-zero frames."""
    tp_url = MAST_DL_BASE + lc_uri.replace("_lc.fits", "_tp.fits")
    raw_bytes = _with_retries(
        lambda: safe_get_bytes(sess, tp_url, connect_timeout=10, read_timeout=20, max_total_sec=40),
        attempts=2, wait=3.0)
    with fits.open(BytesIO(raw_bytes)) as hdul:
        data = hdul[1].data
        t = np.array(data["TIME"], dtype=float)
        flux_cube = np.array(data["FLUX"], dtype=float)
        q = np.array(data["QUALITY"], dtype=int)
        aperture = np.array(hdul[2].data, dtype=int)
        wcs = WCS(hdul[2].header)
    valid = np.isfinite(t) & (q == 0)
    return t[valid], flux_cube[valid], aperture, wcs


def _read_ffi_cutout(sess, ra, dec, sector, size=TPF_FFI_CUTOUT_PX):
    """(time, flux cube, WCS) of a full-frame-image cutout around a position (TESSCut); quality-zero frames.

    The cutout is calibrated but its sky is not subtracted: difference images come from
    eb_guards.ffi_transit_diff_stack, never from eb_guards.transit_diff_stack directly.
    """
    url = f"{TESSCUT_URL}?ra={ra:.6f}&dec={dec:.6f}&y={int(size)}&x={int(size)}&units=px&sector={int(sector)}"
    raw_bytes = _with_retries(
        lambda: safe_get_bytes(sess, url, connect_timeout=10, read_timeout=60, max_total_sec=240),
        attempts=2, wait=3.0)
    with zipfile.ZipFile(BytesIO(raw_bytes)) as zf:
        name = next(n for n in zf.namelist() if n.endswith(".fits"))
        with fits.open(BytesIO(zf.read(name))) as hdul:
            data = hdul[1].data
            t = np.array(data["TIME"], dtype=float)
            flux_cube = np.array(data["FLUX"], dtype=float)
            q = np.array(data["QUALITY"], dtype=int)
            wcs = WCS(hdul[2].header)
    valid = np.isfinite(t) & (q == 0) & np.isfinite(flux_cube).any(axis=(1, 2))
    return t[valid], flux_cube[valid], wcs


def _sky_stack(stack, wcs, ra_tgt, dec_tgt):
    """Per-transit difference images of one sector on the common, star-centred sky grid."""
    def world2pix(ra, dec):
        return wcs.all_world2pix(np.column_stack([ra, dec]), 0).T

    return np.stack([eb_guards.resample_to_sky_grid(img, world2pix, ra_tgt, dec_tgt, TPF_GRID_HALF) for img in stack])


def _multi_sector_centroid(sess, lc_uri, cand, first_stack, first_wcs, ra_tgt, dec_tgt, decided=None):
    """Centroid from the transits of every 2-min sector, stacked on a common sky grid.

    With ``USE_FFI_PIXELS``, a stack that is still too weak for a verdict is joined by
    full-frame-image cutouts of the sectors in ``cand["_ffi_sectors"]`` -- unless
    ``decided(centroid)`` says the 2-min stack already gives one.  Cutouts are noisier than
    2-min pixels and every transit counts the same in the stack, so they can settle an
    open case but must not undo a settled one (they turned two clear off-target sources
    of the December 2026 hunt into INCONCLUSIVE before this rule).

    Returns ``(CentroidResult, n_sectors, n_failed_downloads, n_ffi_sectors)``, or None when
    all the sectors together hold fewer than ``TPF_MIN_STACK_TRANSITS`` transits.
    """
    p_d, t0, dur_d = cand["period_d"], cand["epoch_btjd"], cand["duration_hr"] / 24.0
    parts = [_sky_stack(first_stack, first_wcs, ra_tgt, dec_tgt)] if first_stack.shape[0] else []
    n_failed = 0
    others = [uri for _, uri in cand.get("_spoc_sectors", []) if uri != lc_uri][:TPF_MAX_SECTORS - 1]
    for uri in others:
        try:
            t2, cube2, _, wcs2 = _read_tpf(sess, uri)
        except Exception:
            n_failed += 1       # reported in the method string; the other sectors still count
            continue
        stack2 = eb_guards.transit_diff_stack(cube2, t2, p_d, t0, dur_d)
        if not stack2.shape[0]:
            continue
        gaia2, label2 = eb_guards.gaia_at_epoch(
            cand.get("_gaia_df"), cand["ra"], cand["dec"], eb_guards.btjd_to_year(float(np.nanmedian(t2))))
        if label2 is not None:
            ra2, dec2 = float(gaia2.loc[label2, "ra"]), float(gaia2.loc[label2, "dec"])
        else:
            ra2, dec2 = cand["ra"], cand["dec"]
        parts.append(_sky_stack(stack2, wcs2, ra2, dec2))

    def stacked():
        if sum(part.shape[0] for part in parts) < TPF_MIN_STACK_TRANSITS:
            return None
        return eb_guards.centroid_from_stack(np.concatenate(parts), float(TPF_GRID_HALF), float(TPF_GRID_HALF))

    cres = stacked()
    n_ffi = 0
    if USE_FFI_PIXELS and (cres is None or (_stack_is_weak(cres) and not (decided is not None and decided(cres)))):
        ffi_parts, ffi_noise = [], []
        for sec in sorted(cand.get("_ffi_sectors", []), reverse=True)[:TPF_MAX_FFI_SECTORS]:
            try:
                t2, cube2, wcs2 = _read_ffi_cutout(sess, cand["ra"], cand["dec"], sec)
            except Exception:
                n_failed += 1
                continue
            stack2, noise2 = eb_guards.ffi_transit_diff_stack(cube2, t2, p_d, t0, dur_d)
            if not stack2.shape[0]:
                continue
            gaia2, label2 = eb_guards.gaia_at_epoch(
                cand.get("_gaia_df"), cand["ra"], cand["dec"], eb_guards.btjd_to_year(float(np.nanmedian(t2))))
            if label2 is not None:
                ra2, dec2 = float(gaia2.loc[label2, "ra"]), float(gaia2.loc[label2, "dec"])
            else:
                ra2, dec2 = cand["ra"], cand["dec"]
            ffi_parts.append(_sky_stack(stack2, wcs2, ra2, dec2))
            ffi_noise.append(noise2)
        for part, keep in zip(ffi_parts, eb_guards.quiet_transits(ffi_noise)):
            if keep.any():
                parts.append(part[keep])
                n_ffi += 1
        if n_ffi:
            cres = stacked()
    if cres is None:
        return None
    cres.method = "multi"
    return cres, len(parts), n_failed, n_ffi


def neighbour_warning(tpf_res):
    """Warning text for an ON-TARGET verdict whose position does not rule out a neighbour.

    The verdict stands: on the benchmark it is right for confirmed planets.  The warning
    says that the same position would be likely for a dip on the star next door, so
    the pixel data alone do not tell the two apart (eb_guards.least_excluded_neighbour).
    """
    if tpf_res.get("flag") != "ON-TARGET" or not tpf_res.get("has_viable_neighbour"):
        return ""
    sigma = tpf_res.get("neighbour_sigma", np.nan)
    if np.isfinite(sigma) and sigma >= eb_guards.NEIGHBOUR_EXCLUDED_SIGMA:
        return ""
    how = f"{sigma:.1f}s" if np.isfinite(sigma) else "no usable error"
    return (f"NEIGHBOUR_NOT_EXCLUDED(G={tpf_res.get('neighbour_gmag', np.nan):.1f} at "
            f"{tpf_res.get('neighbour_sep_arcsec', np.nan):.1f}\":{how})")


def _stack_is_weak(cres):
    """True when one sector's stack cannot settle where the dip comes from.

    Its peak is too faint for a rejection (eb_guards.STACK_MIN_PEAK_SNR) or its position
    too loose for a pass (TPF_WEAK_ERR_PX): the usual state of a shallow signal with three
    or four transits in the sector.
    """
    err = float(np.hypot(cres.sigma_row, cres.sigma_col))
    return not (cres.peak_snr >= eb_guards.STACK_MIN_PEAK_SNR) or not (err <= TPF_WEAK_ERR_PX)


def compute_tpf_diff(sess, lc_uri, cand):
    """Difference-image centroid of one candidate from its 2-min target pixel files.

    The best confirming sector is imaged first.  With three or more transits there, the
    per-transit difference images are stacked on that sector's own pixels.  With fewer
    (every signal longer than about nine days), or when that stack is too weak for a
    verdict, the other 2-min sectors listed in ``cand["_spoc_sectors"]`` are added: each
    transit's difference image is resampled onto a common sky grid centred on the star
    and the stack is made there, so the error still comes from resampling whole transits.
    Only when all sectors together hold fewer than three transits does the phase-folded
    estimate of the best sector remain; its error comes from resampling single frames
    and is too small.
    """
    try:
        t, flux_cube, aperture, wcs = _read_tpf(sess, lc_uri)
    except Exception as e:
        return {"flag": f"TPF_ERR:{str(e)[:20]}", "offset_px": np.nan, "offset_arcsec": np.nan}

    p_d = cand["period_d"]
    t0 = cand["epoch_btjd"]
    dur_d = cand["duration_hr"] / 24.0

    phase = ((t - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d
    in_tr = np.abs(phase) <= 0.45 * dur_d
    oot = (np.abs(phase) > 1.2 * dur_d) & (np.abs(phase) <= max(0.6, 3.5 * dur_d))
    if np.sum(in_tr) < 5 or np.sum(oot) < 15:
        return {"flag": "TOO_FEW_FRAMES", "offset_px": np.nan, "offset_arcsec": np.nan}

    oot_img = np.nanmedian(flux_cube[oot], axis=0)
    in_img = np.nanmedian(flux_cube[in_tr], axis=0)
    diff_img = oot_img - in_img

    # Move Gaia positions to this sector's epoch: TIC coordinates are J2000, and a
    # star moving ~1"/yr is a whole TESS pixel away from them 20+ years later.
    gaia_now, tgt_label = eb_guards.gaia_at_epoch(
        cand.get("_gaia_df"), cand["ra"], cand["dec"], eb_guards.btjd_to_year(float(np.nanmedian(t))))
    if tgt_label is not None:
        ra_tgt, dec_tgt = float(gaia_now.loc[tgt_label, "ra"]), float(gaia_now.loc[tgt_label, "dec"])
    else:
        ra_tgt, dec_tgt = cand["ra"], cand["dec"]
    tgt_col, tgt_row = wcs.all_world2pix([[ra_tgt, dec_tgt]], 0)[0]
    # Per-transit differences with local baselines (robust to a wandering bright
    # neighbour).  With fewer than three transits here, or a stack too weak to decide, the
    # other sectors join on a common sky grid; the phase-folded estimate is the last resort.
    stack = eb_guards.transit_diff_stack(flux_cube, t, p_d, t0, dur_d)
    cosd = np.cos(np.radians(dec_tgt))
    single = None
    if stack.shape[0] >= TPF_MIN_STACK_TRANSITS:
        single = eb_guards.centroid_from_stack(stack, float(tgt_row), float(tgt_col))
    def decided(sky_cres):
        """True when a centroid on the sky grid already gives a verdict: cutouts then stay out."""
        east, north = eb_guards.sky_grid_offset_arcsec(sky_cres.cent_row, sky_cres.cent_col, TPF_GRID_HALF)
        host, _ = eb_guards.localize_host(
            ra_tgt + east / 3600.0 / cosd, dec_tgt + north / 3600.0, ra_tgt, dec_tgt,
            _flt(cand.get("gaia_gmag")), gaia_now, _flt(cand.get("pdc_depth_ppm")))
        return eb_guards.tpf_verdict(sky_cres, host) in ("ON-TARGET", "NEB")

    multi = None
    if single is None or _stack_is_weak(single):
        multi = _multi_sector_centroid(sess, lc_uri, cand, stack, wcs, ra_tgt, dec_tgt, decided)
        # Nothing gained when no other sector held a transit: keep this sector's own pixels.
        if multi is not None and single is not None and multi[0].n_transits <= single.n_transits:
            multi = None
    method_detail = ""
    if multi is None and single is not None:
        cres = single
        diff_img = np.nanmean(stack, axis=0)
        cent_r, cent_c = cres.cent_row, cres.cent_col
        ra_diff, dec_diff = wcs.all_pix2world([[cent_c, cent_r]], 0)[0]
    elif multi is not None:
        cres, n_sec, n_failed, n_ffi = multi
        method_detail = f":{n_sec}sec" + (f":{n_ffi}ffi" if n_ffi else "") + (f":{n_failed}missing" if n_failed else "")
        east, north = eb_guards.sky_grid_offset_arcsec(cres.cent_row, cres.cent_col, TPF_GRID_HALF)
        ra_diff, dec_diff = ra_tgt + east / 3600.0 / cosd, dec_tgt + north / 3600.0
        # Where that sky position falls on the plotted sector (the image shown is this sector's).
        cent_c, cent_r = (float(v) for v in wcs.all_world2pix([[ra_diff, dec_diff]], 0)[0])
    else:
        transit_id = np.round((t - t0) / p_d).astype(int)
        cres = eb_guards.centroid_with_uncertainty(flux_cube, in_tr, oot, transit_id, float(tgt_row), float(tgt_col))
        cent_r, cent_c = cres.cent_row, cres.cent_col
        ra_diff, dec_diff = wcs.all_pix2world([[cent_c, cent_r]], 0)[0]
    offset_px = cres.offset_px

    offset_arcsec = float(np.hypot((ra_diff - ra_tgt) * cosd, dec_diff - dec_tgt) * 3600.0)
    host_flag, host_detail = eb_guards.localize_host(
        float(ra_diff), float(dec_diff), ra_tgt, dec_tgt, _flt(cand.get("gaia_gmag")),
        gaia_now, _flt(cand.get("pdc_depth_ppm")),
    )
    flag = eb_guards.tpf_verdict(cres, host_flag)
    # How firmly the position rules out the neighbours that could make the dip.  The error
    # of a folded estimate from one or two transits is too small to be used for that.
    frame_errors = cres.method == "folded" and cres.n_transits < 3
    err_axis = np.nan if frame_errors else (
        float(np.hypot(cres.sigma_row, cres.sigma_col)) / np.sqrt(2.0) * eb_guards.TESS_PIXEL_ARCSEC)
    neighbour = eb_guards.least_excluded_neighbour(
        float(ra_diff), float(dec_diff), err_axis, ra_tgt, dec_tgt, _flt(cand.get("gaia_gmag")),
        gaia_now, _flt(cand.get("pdc_depth_ppm")))

    return {
        "flag": flag,
        "offset_px": offset_px,
        "offset_arcsec": offset_arcsec,
        "offset_sigma": cres.offset_sigma,
        "offset_err_px": float(np.hypot(cres.sigma_row, cres.sigma_col)),
        "peak_snr": cres.peak_snr,
        "centroid_method": f"{cres.method}:{cres.n_transits}tr{method_detail}" + (":pm" if tgt_label is not None else ""),
        "host_flag": host_flag,
        "host_detail": host_detail,
        "has_viable_neighbour": bool(neighbour),
        "neighbour_sigma": neighbour.get("sigma", np.nan),
        "neighbour_sep_arcsec": neighbour.get("sep_arcsec", np.nan),
        "neighbour_gmag": neighbour.get("gmag", np.nan),
        # where the dip was found, east and north of the star (tools/pixel_injection_test.py)
        "cent_east_arcsec": float((ra_diff - ra_tgt) * cosd * 3600.0),
        "cent_north_arcsec": float((dec_diff - dec_tgt) * 3600.0),
        "oot_img": oot_img,
        "diff_img": diff_img,
        "aperture": aperture,
        "wcs": wcs,
        "tgt_col": float(tgt_col),
        "tgt_row": float(tgt_row),
        "cent_c": cent_c,
        "cent_r": cent_r,
    }


def describe_centroid_method(method) -> str:
    """'multi:297tr:9sec:6ffi:pm' -> '297 transits in 9 sectors'; '' for anything but a multi-sector stack.

    The plots show the difference image of one sector.  When the verdict comes from a stack
    of several sectors their titles have to say so: for a shallow signal the single image
    cannot carry the verdict printed above it (VETTING_ROADMAP.md 4.4, lesson 17).
    """
    parts = str(method or "").split(":")
    if parts[0] != "multi":
        return ""
    n = next((x[:-2] for x in parts if x.endswith("tr") and x[:-2].isdigit()), None)
    k = next((x[:-3] for x in parts if x.endswith("sec") and x[:-3].isdigit()), None)
    if n is None or k is None:
        return ""
    return f"{n} transits in {k} sectors"


def make_multisector_4panel_plot(cand, tpf_res, gaia_df, out_path):
    """4-panel Multi-Sector cTOI plot: Stitched Phase-Fold, Per-Sector Overlay, BKG/Secondary, TPF Diff."""
    t_all, f_all, sap_all, bkg_all, bad_all = cand["_stitched"]
    t_c, f_c, sap_c, bkg_c = t_all[~bad_all], f_all[~bad_all], sap_all[~bad_all], bkg_all[~bad_all]

    tic = cand["tic"]
    p_d = cand["period_d"]
    t0 = cand["epoch_btjd"]
    dur_hr = cand["duration_hr"]
    win_hr = max(6.0, 4.0 * dur_hr)

    x_hr = (((t_c - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
    zm = np.abs(x_hr) <= win_hr
    bins = np.arange(-win_hr, win_hr + 0.25, 0.25)

    def _bin(x, y):
        bx, by = [], []
        for b0, b1 in zip(bins[:-1], bins[1:]):
            m = (x >= b0) & (x < b1)
            if np.sum(m) >= 2:
                bx.append(0.5 * (b0 + b1))
                by.append(np.median(y[m]))
        return bx, by

    fig, axes = plt.subplots(2, 2, figsize=(14.2, 9.4))
    flag = cand.get("tpf_flag", "N/A")
    fig.suptitle(
        f"TIC {tic} ({cand['n_confirming_sectors']}-Sector Confirmed, {cand['ms_span']}) | "
        f"P={p_d:.5f} d, T0={t0:.4f} BTJD, Dur={dur_hr:.2f} hr | "
        f"T={cand['tmag']:.2f}, Teff={cand['teff']:.0f}K, R*={cand['radius_rsun']:.2f}Rs, Rp={cand['rp_rearth']:.2f}Re\n"
        f"TPF({describe_centroid_method(cand.get('tpf_centroid_method')) or 'S' + str(cand['best_sector'])}): "
        f"{flag} ({cand.get('tpf_offset_px', np.nan):.2f}px / {cand.get('tpf_offset_arcsec', np.nan):.1f}\") | "
        f"RUWE={cand['gaia_ruwe']:.2f} (NSS={cand['gaia_nss']}) | CROWDSAP={cand['crowdsap']:.3f} | "
        f"SIMBAD: {cand['simbad']} | ExoFOP: {cand.get('exofop_status', 'N/A')}",
        fontsize=8.8,
        fontweight="bold",
        color="darkgreen" if flag == "ON-TARGET" else "crimson",
    )

    # Panel 1: Stitched Multi-Sector Phase-Folded PDCSAP vs SAP
    ax = axes[0, 0]
    ax.scatter(x_hr[zm], f_c[zm], s=3, c="steelblue", alpha=0.28, label="Stitched PDCSAP 2-min")
    bx, by = _bin(x_hr[zm], f_c[zm])
    ax.plot(bx, by, c="crimson", lw=2.2, label="PDCSAP 15-min")
    bx_s, by_s = _bin(x_hr[zm], sap_c[zm])
    ax.plot(bx_s, by_s, c="darkorange", lw=1.6, ls="--", label="SAP 15-min")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(
        f"Stitched Phase-Folded ({cand['n_transits_stitched']} transits) | "
        f"Depth={cand['pdc_depth_ppm']:.0f}ppm (SNR={cand['pdc_snr']:.1f}) | SAP/PDC={cand['sap_pdc_ratio']:.2f} | V={cand['v_ratio']:.2f}",
        fontsize=8.4,
    )
    ax.set_xlabel("Hours from Mid-Transit", fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 2: Sector-by-Sector Binned Overlay (Proving Multi-Sector Repeatability!)
    ax = axes[0, 1]
    colors = ["crimson", "navy", "forestgreen", "darkorchid"]
    for i_s, s in enumerate(cand["_confirming"]):
        ts, fs, _, _, bs = s["_data"]
        ts, fs = ts[~bs], fs[~bs]
        xs = (((ts - t0 + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
        ms = np.abs(xs) <= win_hr
        bxs, bys = _bin(xs[ms], fs[ms])
        ax.plot(
            bxs, bys, lw=1.9, color=colors[i_s % len(colors)],
            label=f"S{s['sector']}: {s['pdc_depth_ppm']:.0f}ppm ({s['pdc_snr']:.1f}s)",
        )
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="crimson", alpha=0.08)
    ax.set_title(
        f"Sector-by-Sector Consistency | Odd/Even={cand.get('odd_even_sig', np.nan):.1f}s | Sec@0.5={cand.get('sec_snr', np.nan):+.1f}s",
        fontsize=8.4,
    )
    ax.set_xlabel("Hours from Mid-Transit", fontsize=8.5)
    ax.set_ylabel("Normalized PDCSAP Flux (15-min bin)", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 3: Phase-0.5 Secondary Eclipse & Background Diagnostics
    ax = axes[1, 0]
    x_sec = (((t_c - (t0 + 0.5 * p_d) + 0.5 * p_d) % p_d) - 0.5 * p_d) * 24.0
    zs = np.abs(x_sec) <= win_hr
    ax.scatter(x_sec[zs], f_c[zs], s=3, c="dimgray", alpha=0.25, label="Phase 0.5 PDCSAP")
    bxs, bys = _bin(x_sec[zs], f_c[zs])
    ax.plot(bxs, bys, c="black", lw=1.8, label="Phase 0.5 15-min")
    ax.axhline(1.0, color="gray", lw=0.8, ls=":")
    ax.axvspan(-0.5 * dur_hr, 0.5 * dur_hr, color="steelblue", alpha=0.10, label="Secondary window")
    ax.set_title(
        f"Phase-0.5 Secondary Check (Sec={cand.get('sec_snr', np.nan):+.1f}s) | "
        f"BKG={cand['bkg_sig']:+.2f}s | MOM dR={cand.get('mom_dr_sig', np.nan):.1f}s",
        fontsize=8.4,
    )
    ax.set_xlabel("Hours from Phase 0.5", fontsize=8.5)
    ax.set_ylabel("Normalized Flux", fontsize=8.5)
    ax.legend(fontsize=7.5, loc="lower right")

    # Panel 4: TPF Out-minus-In Difference Image
    ax = axes[1, 1]
    if tpf_res and "diff_img" in tpf_res:
        im = ax.imshow(tpf_res["diff_img"], origin="lower", cmap="inferno", aspect="equal")
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        ap_mask = (tpf_res["aperture"] & 2) > 0
        for r_i in range(ap_mask.shape[0]):
            for c_i in range(ap_mask.shape[1]):
                if ap_mask[r_i, c_i]:
                    rect = plt.Rectangle((c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.1, alpha=0.8)
                    ax.add_patch(rect)
        if gaia_df is not None and not gaia_df.empty:
            g_sub = gaia_df[gaia_df["phot_g_mean_mag"] < 17.0]
            if not g_sub.empty:
                g_pix = tpf_res["wcs"].all_world2pix(np.column_stack([g_sub["ra"], g_sub["dec"]]), 0)
                ax.scatter(g_pix[:, 0], g_pix[:, 1], s=25, facecolors="none", edgecolors="white", lw=1.0, label="Gaia G<17")
        ax.scatter([tpf_res["tgt_col"]], [tpf_res["tgt_row"]], marker="*", s=160, c="lime", edgecolors="black", lw=0.8, label="Target TIC")
        ax.scatter([tpf_res["cent_c"]], [tpf_res["cent_r"]], marker="x", s=110, c="red", lw=2.0, label=f"Diff Peak ({tpf_res['offset_px']:.2f} px)")
        stacked = describe_centroid_method(tpf_res.get("centroid_method"))
        verdict = f"Offset={tpf_res['offset_px']:.2f} px ({tpf_res['offset_arcsec']:.1f}\") => {tpf_res['flag']}"
        ax.set_title(
            f"S{cand['best_sector']} TPF Out-In Diff (one sector)\nFrom {stacked}: {verdict}" if stacked
            else f"S{cand['best_sector']} TPF Out-In Diff | {verdict}",
            fontsize=8.5,
        )
        ax.set_xlabel("TPF Column (px)", fontsize=8.5)
        ax.set_ylabel("TPF Row (px)", fontsize=8.5)
        ax.legend(fontsize=7.3, loc="upper right")
    else:
        ax.text(0.5, 0.5, f"TPF unavailable ({flag})", ha="center", va="center", transform=ax.transAxes)
        ax.set_title("TPF Out - In Difference Image", fontsize=8.5)

    plt.tight_layout(rect=[0, 0, 1, 0.91])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def make_standalone_tpf_plot(cand, tpf_res, gaia_df, out_path):
    if not (tpf_res and "diff_img" in tpf_res):
        return ""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.2))
    flag = tpf_res["flag"]
    stacked = describe_centroid_method(tpf_res.get("centroid_method"))
    fig.suptitle(
        f"TIC {cand['tic']} (S{cand['best_sector']}) TPF Difference-Image | "
        + (f"From {stacked}: " if stacked else "")
        + f"Offset = {tpf_res['offset_px']:.2f} px ({tpf_res['offset_arcsec']:.1f}\") => {flag}",
        fontsize=10.5,
        fontweight="bold",
        color="darkgreen" if flag == "ON-TARGET" else "crimson",
    )
    ap_mask = (tpf_res["aperture"] & 2) > 0
    for ax, img, title, cmap in [
        (axes[0], tpf_res["oot_img"], "Out-of-Transit Median Image (e-/s)", "viridis"),
        (axes[1], tpf_res["diff_img"], "Out - In Transit Difference Image (e-/s)", "inferno"),
    ]:
        im = ax.imshow(img, origin="lower", cmap=cmap, aspect="equal")
        plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        for r_i in range(ap_mask.shape[0]):
            for c_i in range(ap_mask.shape[1]):
                if ap_mask[r_i, c_i]:
                    rect = plt.Rectangle((c_i - 0.5, r_i - 0.5), 1, 1, fill=False, ec="cyan", lw=1.1, alpha=0.8)
                    ax.add_patch(rect)
        if gaia_df is not None and not gaia_df.empty:
            g_sub = gaia_df[gaia_df["phot_g_mean_mag"] < 17.0]
            if not g_sub.empty:
                g_pix = tpf_res["wcs"].all_world2pix(np.column_stack([g_sub["ra"], g_sub["dec"]]), 0)
                ax.scatter(g_pix[:, 0], g_pix[:, 1], s=25, facecolors="none", edgecolors="white", lw=1.0, label="Gaia G<17")
        ax.scatter([tpf_res["tgt_col"]], [tpf_res["tgt_row"]], marker="*", s=160, c="lime", edgecolors="black", lw=0.8, label="Target TIC")
        ax.scatter([tpf_res["cent_c"]], [tpf_res["cent_r"]], marker="x", s=110, c="red", lw=2.0, label=f"Diff Peak ({tpf_res['offset_px']:.2f} px)")
        ax.set_title(title, fontsize=9.5)
        ax.set_xlabel("TPF Column (px)")
        ax.set_ylabel("TPF Row (px)")
        ax.legend(fontsize=7.5, loc="upper right")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Wave 3 Angle A: Multi-Sector SPOC TCE Rescue")
    parser.add_argument("--max-files", type=int, default=0,
                        help="Hunt only the N newest/widest multi-sector tables (0 = all); the rest stay as context")
    parser.add_argument("--legacy-cuts", action="store_true",
                        help="Use the catalog cuts of the sweeps up to 2026-12-08 (keeps 53%% of confirmed planets)")
    parser.add_argument("--allow-missing-tables", action="store_true",
                        help="Go on when a SPOC TCE table cannot be downloaded (default: stop)")
    parser.add_argument("--max-candidates", type=int, default=200, help="Top N unpromoted multi-sector TCEs to prefilter & vet")
    parser.add_argument("--max-workers", type=int, default=MAX_WORKERS, help="Parallel threads for MAST/Gaia/SIMBAD")
    parser.add_argument("--refresh-catalog", action="store_true", help="Re-download multi-sector TCE CSVs & rebuild shortlist")
    parser.add_argument(
        "--single-sector-range", default="",
        help="e.g. 100-109: hunt the newest SINGLE-sector TCE tables in this range instead, using the "
             "multi-sector releases only as eclipsing-binary sibling context",
    )
    parser.add_argument("--all-tables", action="store_true",
                        help="Hunt every single- and multi-sector table in one run (each star is vetted once)")
    parser.add_argument("--catalog-only", action="store_true", help="Stop after writing the shortlist")
    parser.add_argument("--only-tics", default="",
                        help="Comma-separated TIC IDs, or a file with one per line: vet only these shortlisted stars")
    parser.add_argument("--no-ffi", action="store_true", help="Only use 2-min SPOC light curves for confirmation")
    parser.add_argument("--ffi-pixels", action="store_true",
                        help="Pixel test: add full-frame-image cutouts when the 2-minute pixels cannot decide (not yet benchmarked)")
    args = parser.parse_args()
    global USE_FFI, USE_FFI_PIXELS, ACTIVE_CUTS
    USE_FFI = not args.no_ffi
    USE_FFI_PIXELS = USE_FFI_PIXELS or args.ffi_pixels
    if args.all_tables and args.single_sector_range:
        parser.error("--all-tables and --single-sector-range exclude each other")
    mode_tag = "all" if args.all_tables else (
        f"single{args.single_sector_range}" if args.single_sector_range else f"multi{args.max_files}")
    cuts = tce_cuts.LEGACY_CUTS if args.legacy_cuts else CATALOG_CUTS
    ACTIVE_CUTS = cuts
    version = f"{SHORTLIST_VERSION}:{mode_tag}:{'legacy' if args.legacy_cuts else 'default'}"

    t_start = time.time()
    sess = make_session(pool_size=args.max_workers + 6)

    shortlist_csv = os.path.join(
        OUT_DIR, "all_tables_tce_shortlist.csv" if args.all_tables else (
            "multisector_tce_shortlist.csv" if not args.single_sector_range else "single_sector_tce_shortlist.csv")
    )
    cached_ok = False
    if (not args.refresh_catalog) and os.path.exists(shortlist_csv) and os.path.getsize(shortlist_csv) > 500:
        tce_df = pd.read_csv(shortlist_csv)
        cached_ok = (
            "shortlist_version" in tce_df.columns
            and (tce_df["shortlist_version"].astype(str) == version).all()
        )
        if not cached_ok:
            print("[1-3/6] Cached shortlist predates the EB sibling check; rebuilding.", flush=True)
    if cached_ok:
        stats = {"loaded_from_cache": True, "unique_dv_clean": len(tce_df)}
        print(f"[1-3/6] Loaded {len(tce_df)} cached multi-sector DV-clean TCEs from {shortlist_csv}", flush=True)
    else:
        known_tics = fetch_known_exofop_tics(sess)
        single, multi = discover_tce_tables(sess)
        if args.all_tables:
            selected = single + multi
        elif args.single_sector_range:
            lo, hi = (int(x) for x in args.single_sector_range.split("-"))
            selected = [e for e in single if lo <= e[2] <= hi]
        else:
            selected = multi[:args.max_files] if args.max_files > 0 else multi
        if not selected:
            raise RuntimeError("No SPOC TCE tables match the requested sectors!")
        # Every other table is context: a deep eclipse or an off-target centroid seen in
        # any sector counts against a signal, whichever table it is hunted in.
        context = [e for e in single + multi if e not in selected]
        print(f"    Hunting {len(selected)} tables; {len(context)} more loaded as context.", flush=True)
        tce_df, stats = load_and_filter_multisector_tces(
            sess, selected, known_tics, context_csvs=context, cuts=cuts,
            allow_missing_tables=args.allow_missing_tables,
        )
        if tce_df.empty:
            print("[DONE] No unpromoted multi-sector DV-clean TCEs survived catalog filtering.", flush=True)
            pd.DataFrame().to_csv(os.path.join(OUT_DIR, "vetted_multisector_tce_planets.csv"), index=False)
            return
        tce_df["shortlist_version"] = version
        tce_df.to_csv(shortlist_csv, index=False)
        stats["unique_dv_clean"] = len(tce_df)

    if args.only_tics:
        if os.path.exists(args.only_tics):
            with open(args.only_tics) as fh:
                wanted = {int(x) for x in re.findall(r"\d+", fh.read())}
        else:
            wanted = {int(x) for x in re.findall(r"\d+", args.only_tics)}
        tce_df = tce_df[tce_df["tic"].isin(wanted)]
        print(f"    --only-tics: {len(tce_df)} of {len(wanted)} requested stars are on the shortlist.", flush=True)
    if args.catalog_only:
        print(f"[DONE] --catalog-only: {len(tce_df)} stars on the shortlist ({shortlist_csv}).", flush=True)
        return
    to_check = tce_df.head(args.max_candidates).copy()

    def reject_key(reason):
        return reason.split("(")[0].split("=")[0]

    # Step 4: Fast pre-filter (Gaia single-star gates, >=1 SPOC 2-min + >=2 sectors incl. FFI, SIMBAD clean)
    print(
        f"\n[4/6] Pre-filtering top {len(to_check)} TCE stars "
        f"(Gaia RUWE<2.5, NSS==0, no RV binary; >=2 sectors incl. FFI; SIMBAD clean; workers={args.max_workers})...",
        flush=True,
    )
    bulk = bulk_star_prescreen(sess, to_check["tic"])
    print(f"    Bulk TIC + Gaia DR3 match: {len(bulk)} of {len(to_check)} stars "
          f"({len(to_check) - len(bulk)} will be looked up one by one).", flush=True)
    prefiltered = []
    pre_rej = {}
    pre_log = []
    with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
        futs = {ex.submit(prefilter_one_candidate, sess, row, bulk): int(row["tic"]) for _, row in to_check.iterrows()}
        done = 0
        for fut in as_completed(futs):
            done += 1
            try:
                rec, reason = fut.result()
            except Exception as e:
                rec, reason = None, f"WORKER_ERR({type(e).__name__}: {str(e)[:60]})"
            pre_log.append({"tic": futs[fut], "result": reason})
            if rec is not None:
                prefiltered.append(rec)
            else:
                pre_rej[reject_key(reason)] = pre_rej.get(reject_key(reason), 0) + 1
            if done % 100 == 0 or done == len(to_check):
                print(f"    ...Pre-filter progress: {done}/{len(to_check)} ({len(prefiltered)} passed)", flush=True)
    pd.DataFrame(pre_log).to_csv(os.path.join(OUT_DIR, "prefilter_results.csv"), index=False)
    print(f"    Pre-filter complete: {len(prefiltered)}/{len(to_check)} passed. Rejections: {pre_rej}", flush=True)

    # Step 5: Mandatory >= 2-sector light-curve confirmation
    print(
        f"\n[5/6] Running >=2-sector light-curve confirmation on {len(prefiltered)} single-star candidates "
        f"(workers={args.max_workers})...",
        flush=True,
    )
    ms_passed = []
    ms_rej = {}
    lc_log = []
    with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
        futs = {ex.submit(vet_with_log, sess, rec): int(rec["tic"]) for rec in prefiltered}
        done = 0
        for fut in as_completed(futs):
            done += 1
            try:
                cand, reason, log_row = fut.result()
            except Exception as e:
                cand, reason = None, f"WORKER_ERR({type(e).__name__}: {str(e)[:60]})"
                log_row = {"tic": futs[fut], "result": reason}
            lc_log.append(log_row)
            if cand is not None:
                ms_passed.append(cand)
                print(
                    f"    [2+SEC PASS] TIC {cand['tic']} ({cand['n_confirming_sectors']} secs: {cand['confirming_sectors']}) | "
                    f"P={cand['period_d']:.5f}d, Rp={cand['rp_rearth']:.2f}Re, Depth={cand['pdc_depth_ppm']:.0f}ppm, "
                    f"SNR={cand['pdc_snr']:.1f}, RUWE={cand['gaia_ruwe']:.2f}",
                    flush=True,
                )
            else:
                ms_rej[reject_key(reason)] = ms_rej.get(reject_key(reason), 0) + 1
            if done % 50 == 0 or done == len(prefiltered):
                print(f"    ...Multi-sector LC progress: {done}/{len(prefiltered)} ({len(ms_passed)} passed)", flush=True)
                pd.DataFrame(lc_log).to_csv(os.path.join(OUT_DIR, "lightcurve_results.csv"), index=False)
    pd.DataFrame(lc_log).to_csv(os.path.join(OUT_DIR, "lightcurve_results.csv"), index=False)
    print(f"    Multi-sector LC complete: {len(ms_passed)} passed. Rejections: {ms_rej}", flush=True)

    # Step 6: ExoFOP JSON + NASA Exoplanet Archive + TPF Out-minus-In Centroid (<0.50 px)
    print(f"\n[6/6] Running ExoFOP JSON, NASA Exoplanet Archive & TPF Out-In (<0.50 px) on {len(ms_passed)} candidates...", flush=True)
    vetted_rows = []
    rejected_rows = []
    vetted_csv = os.path.join(OUT_DIR, "vetted_multisector_tce_planets.csv")
    rej_csv = os.path.join(OUT_DIR, "rejected_multisector_tce.csv")

    ms_passed.sort(key=lambda c: c["pdc_snr"], reverse=True)

    def final_checks(c):
        """Catalogue look-ups and pixel imaging for one candidate (no plotting: thread-safe)."""
        out = {"gaia_reason": "", "error": ""}
        try:
            # The Gaia neighbour table (and, if still missing, the RV statistics) is
            # fetched here for the stars that got this far.
            if c.get("_gaia_df") is None or c.get("gaia_rv_status") == "UNVERIFIED":
                _, _, _, n_bright, nb_str, gdf = query_gaia_dr3(sess, c["ra"], c["dec"])
                if gdf.empty:
                    out["gaia_reason"] = f"GAIA_UNAVAILABLE({nb_str})"
                    return out
                c["_gaia_df"], c["gaia_bright_nb"], c["gaia_worst_nb"] = gdf, n_bright, nb_str
                reason, fields = gaia_single_star_gate(gdf.iloc[0], rv_columns=gdf.attrs.get("rv_columns", False))
                c.update(fields)
                if not reason and c["gaia_rv_status"] == "UNVERIFIED":
                    reason = "GAIA_RV_UNVERIFIED(ESA archive unreachable)"
                if reason:
                    out["gaia_reason"] = reason
                    return out
            out["exofop"] = query_exofop_json(sess, c["tic"])
            out["nea"] = query_nea_novelty(sess, c["ra"], c["dec"])
            out["tpf"] = compute_tpf_diff(sess, c["best_lc_uri"], c)
        except Exception as e:
            out["error"] = f"STEP6_ERR:{type(e).__name__}: {str(e)[:40]}"
        return out

    # The look-ups run in parallel (a few at a time: the Gaia archive is shared); the
    # verdicts and plots follow in order of SNR.
    checks = [None] * len(ms_passed)
    with ThreadPoolExecutor(max_workers=max(1, min(args.max_workers, 4))) as ex:
        futs = {ex.submit(final_checks, c): i for i, c in enumerate(ms_passed)}
        for n_done, fut in enumerate(as_completed(futs), 1):
            checks[futs[fut]] = fut.result()
            if n_done % 25 == 0 or n_done == len(ms_passed):
                print(f"    ...final look-ups: {n_done}/{len(ms_passed)}", flush=True)

    for idx_c, (c, chk) in enumerate(zip(ms_passed, checks), 1):
        tic = c["tic"]
        sec = c["best_sector"]
        print(
            f"    [6/6] ({idx_c}/{len(ms_passed)}) Final vetting TIC {tic} (S{sec}, {c['n_confirming_sectors']} secs, "
            f"P={c['period_d']:.5f}d, Rp={c['rp_rearth']:.2f}Re)...",
            flush=True,
        )
        try:
            if chk["error"]:
                raise RuntimeError(chk["error"])
            if chk["gaia_reason"]:
                row_out = {k: v for k, v in c.items() if not k.startswith("_")}
                row_out["reject_reason"] = chk["gaia_reason"]
                rejected_rows.append(row_out)
                print(f"    --- [REJECTED] TIC {tic}: {chk['gaia_reason']}", flush=True)
                continue

            exofop_status, exofop_clean = chk["exofop"]
            nea_status, nea_clean = chk["nea"]
            tpf_res = chk["tpf"]

            c["exofop_status"] = exofop_status
            c["nea_status"] = nea_status
            c["tpf_offset_px"] = tpf_res["offset_px"]
            c["tpf_offset_arcsec"] = tpf_res["offset_arcsec"]
            c["tpf_flag"] = tpf_res["flag"]
            c["tpf_offset_sigma"] = tpf_res.get("offset_sigma", np.nan)
            c["tpf_offset_err_px"] = tpf_res.get("offset_err_px", np.nan)
            c["tpf_peak_snr"] = tpf_res.get("peak_snr", np.nan)
            c["tpf_host_flag"] = tpf_res.get("host_flag", "")
            c["tpf_host_detail"] = tpf_res.get("host_detail", "")
            c["tpf_centroid_method"] = tpf_res.get("centroid_method", "")
            c["tpf_neighbour_sep_arcsec"] = tpf_res.get("neighbour_sep_arcsec", np.nan)
            c["tpf_neighbour_gmag"] = tpf_res.get("neighbour_gmag", np.nan)
            c["tpf_neighbour_sigma"] = tpf_res.get("neighbour_sigma", np.nan)
            note = neighbour_warning(tpf_res)
            if note:
                c["warnings"] = " | ".join(w for w in (c.get("warnings", ""), note) if w)

            # Candidates announced outside ExoFOP (data deposits, preprints) are on no TOI/CTOI list.
            published, is_published = published_candidates.lookup(tic, c["period_d"])
            c["published_elsewhere"] = published
            passed_all = (tpf_res["flag"] == "ON-TARGET") and exofop_clean and nea_clean and not is_published
            if passed_all:
                plot_4p = os.path.join(PLOT_DIR, f"tic_{tic}_ms_ctoi_4panel.png")
                plot_tpf = os.path.join(PLOT_DIR, f"tic_{tic}_s{sec}_tpf.png")
                make_multisector_4panel_plot(c, tpf_res, c["_gaia_df"], plot_4p)
                make_standalone_tpf_plot(c, tpf_res, c["_gaia_df"], plot_tpf)
                c["plot_4panel_path"] = plot_4p
                c["plot_tpf_path"] = plot_tpf if os.path.exists(plot_tpf) else ""
                row_out = {k: v for k, v in c.items() if not k.startswith("_")}
                vetted_rows.append(row_out)
                print(
                    f"    >>> [VETTED MULTI-SECTOR cTOI] TIC {tic} ({c['n_confirming_sectors']} secs, "
                    f"P={c['period_d']:.5f}d, Rp={c['rp_rearth']:.2f}Re, Depth={c['pdc_depth_ppm']:.0f}ppm, "
                    f"SNR={c['pdc_snr']:.1f}) | TPF={tpf_res['offset_px']:.2f}px ({tpf_res['offset_arcsec']:.1f}\") | "
                    f"RUWE={c['gaia_ruwe']:.2f} | ExoFOP={exofop_status} | NEA={nea_status}",
                    flush=True,
                )
            else:
                row_out = {k: v for k, v in c.items() if not k.startswith("_")}
                row_out["reject_reason"] = (
                    f"TPF={tpf_res['flag']}({tpf_res['offset_px']:.2f}px);"
                    f"ExoFOP={exofop_status};NEA={nea_status}"
                )
                if is_published:
                    row_out["reject_reason"] = f"ALREADY_PUBLISHED[{published}];" + row_out["reject_reason"]
                elif tpf_res["flag"] == "INCONCLUSIVE" and exofop_clean and nea_clean:
                    # Not vetted, but uncatalogued and not shown to be off target: worth a
                    # closer look (another sector's TPF, or ground-based follow-up).
                    row_out["reject_reason"] = "NEEDS_CENTROID_FOLLOWUP;" + row_out["reject_reason"]
                rejected_rows.append(row_out)
                print(f"    --- [REJECTED] TIC {tic}: {row_out['reject_reason']}", flush=True)
        except Exception as e:
            row_out = {k: v for k, v in c.items() if not k.startswith("_")}
            msg = str(e)
            row_out["reject_reason"] = msg if msg.startswith("STEP6_ERR") else f"STEP6_ERR:{msg[:40]}"
            rejected_rows.append(row_out)
            print(f"    --- [STEP6 ERR] TIC {tic}: {e}", flush=True)
        finally:
            if idx_c % 25 == 0:
                pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
                if rejected_rows:
                    pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)

    pd.DataFrame(vetted_rows).to_csv(vetted_csv, index=False)
    if rejected_rows:
        pd.DataFrame(rejected_rows).to_csv(rej_csv, index=False)

    service_errors = {k: v for d in (pre_rej, ms_rej) for k, v in d.items() if k in SERVICE_ERROR_KEYS}
    service_errors["FINAL_STAGE"] = sum(
        1 for r in rejected_rows
        if any(tag in str(r.get("reject_reason", "")) for tag in ("GAIA_UNAVAILABLE", "GAIA_RV_UNVERIFIED", "STEP6_ERR",
                                                                  "TPF_ERR", "ERR:", "UNVERIFIED(")))
    service_errors = {k: v for k, v in service_errors.items() if v}
    if service_errors:
        print(f"\n    WARNING: {sum(service_errors.values())} stars were not judged because a service did not answer: "
              f"{service_errors}. They are listed in prefilter_results.csv / lightcurve_results.csv / "
              f"rejected_multisector_tce.csv; re-run them with --only-tics.", flush=True)
    stats.update({
        "cuts": "legacy" if args.legacy_cuts else "default",
        "prefilter_attempted": len(to_check),
        "prefilter_bulk_matched": len(bulk),
        "prefilter_passed": len(prefiltered),
        "prefilter_rejects": pre_rej,
        "multisec_lc_passed": len(ms_passed),
        "multisec_lc_rejects": ms_rej,
        "service_errors": service_errors,
        "static_fallback_stars": len(STATIC_FALLBACK_TICS),
        "vetted_final": len(vetted_rows),
        "rejected_final": len(rejected_rows),
        "elapsed_sec": round(time.time() - t_start, 1),
    })
    with open(os.path.join(OUT_DIR, "multisector_tce_summary.json"), "w") as fh:
        json.dump(stats, fh, indent=2)

    print(
        f"\n[DONE] Wave 3 Angle A Multi-Sector SPOC TCE Rescue finished in {stats['elapsed_sec']}s! "
        f"Unique DV-clean={len(tce_df)} -> Pre-filtered(Gaia+SIMBAD+2sec)={len(prefiltered)} -> "
        f"2+Sec Confirmed={len(ms_passed)} -> FINAL VETTED MULTI-SECTOR cTOIs={len(vetted_rows)} "
        f"({len(rejected_rows)} rejected at TPF/ExoFOP/NEA). Saved to {vetted_csv}",
        flush=True,
    )


if __name__ == "__main__":
    main()
