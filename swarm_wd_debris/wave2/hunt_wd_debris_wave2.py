#!/usr/bin/env python3
"""Wave 2 White Dwarf Planetary Debris Disk Hunter.

Targets +25 NEW visually-clean, isolated Gaia DR3 + AllWISE/CatWISE2020
IR-excess white dwarfs for Backyard Worlds & NASA Disk Detective.

Workspace: /Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_wd_debris/wave2/
Reuses proven vetting & cutout helpers from discovery_pipeline without modifying it.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
import time
from typing import Any

import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u

# Add workspace root to sys.path so we can import discovery_pipeline read-only
WORKSPACE_ROOT = Path("/Users/a2251/.gemini/antigravity/scratch/astro-hunter")
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from discovery_pipeline.common.config import (
    GAIA_TAP_ASYNC,
    GAIA_TAP_SYNC,
    configure_matplotlib_agg,
    propagate_coordinates,
)
from discovery_pipeline.common.schemas import CandidateRecord
from discovery_pipeline.common.tap_client import (
    SandboxNetworkBlockedError,
    get_shared_session,
    run_tap_async,
    run_tap_sync,
)
from discovery_pipeline.tracks.wd_debris import (
    CUT_THRESHOLDS,
    WD_EXTRA_COLUMNS,
    _build_candidate_record,
    _fetch_and_evaluate_cutouts,
    _format_source_id,
    _fval,
    _query_irsa_allwise_and_catwise,
    _sval,
    allwise_quality_ok,
    catwise_quality_ok,
    check_simbad_debris_bib,
    classify_simbad_wd_match,
    classify_vizier_novelty,
    compute_ir_excess_metrics,
    filter_gaia_neighbors,
    normalize_wise_columns,
)

# Output paths (strictly inside swarm_wd_debris/wave2/)
OUT_DIR = WORKSPACE_ROOT / "swarm_wd_debris" / "wave2"
CUTOUTS_DIR = OUT_DIR / "cutouts"
VETTED_CSV = OUT_DIR / "vetted_wd_debris.csv"
RAW_POOL_CSV = OUT_DIR / "raw_gaia_pool.csv"
EVAL_STATE_JSON = OUT_DIR / "eval_state.json"

TARGET_VETTED_COUNT = 25

# Wave 1 calibrated Theil-Sen WD photospheric locus (n=194 clean nearby WDs)
G_W1_SLOPE = 1.9207
G_W1_INTERCEPT = -0.1092

# Reachable endpoints ONLY (Strasbourg CDS 130.79.128.* times out on this network)
HARVARD_SIMBAD_TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"

# Explicit Wave 1 exclusions from brief + dynamic load from track_wd_debris/vetted_candidates.csv
HARDCODED_EXCLUDE_IDS = {
    "2266816879074358272",
    "2962220325372239872",
    "3186241382826673280",
    "3190698734246105344",
    "2908195134345338496",
    "4873413663224827776",
    "6147071715043982080",
}


def load_excluded_source_ids() -> set[str]:
    excluded = set(HARDCODED_EXCLUDE_IDS)
    wave1_csv = WORKSPACE_ROOT / "track_wd_debris" / "vetted_candidates.csv"
    if wave1_csv.exists():
        try:
            df = pd.read_csv(wave1_csv, dtype=str)
            if "gaia_source_id" in df.columns:
                for val in df["gaia_source_id"].dropna():
                    excluded.add(_format_source_id(val))
        except Exception as exc:
            print(f"[WARN] Could not read Wave 1 CSV: {exc}", flush=True)
    return excluded


def query_gaia_neighbors_fast(ra_deg: float, dec_deg: float, radius_arcsec: float, session: Any) -> pd.DataFrame:
    rad_deg = float(radius_arcsec) / 3600.0
    adql = (
        "SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, pmra, pmdec "
        "FROM gaiadr3.gaia_source "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {rad_deg:.8f}))"
    )
    return run_tap_sync(
        adql,
        GAIA_TAP_SYNC,
        fallback_endpoints=(),
        session=session,
        timeout=30.0,
        max_attempts=2,
    )


def query_harvard_simbad_cone(
    ra_2016: float,
    dec_2016: float,
    ra_2000: float,
    dec_2000: float,
    radius_arcsec: float,
    session: Any,
) -> pd.DataFrame:
    rad_deg = float(radius_arcsec) / 3600.0
    frames: list[pd.DataFrame] = []
    epoch_failures = 0
    for label, ra_q, dec_q in (("J2016", ra_2016, dec_2016), ("J2000", ra_2000, dec_2000)):
        adql = (
            "SELECT oid, main_id, otype, ra, dec, "
            f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_q:.7f}, {dec_q:.7f})) * 3600.0 AS sep_arcsec "
            "FROM basic "
            f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_q:.7f}, {dec_q:.7f}, {rad_deg:.8f})) = 1"
        )
        try:
            df = run_tap_sync(
                adql,
                HARVARD_SIMBAD_TAP,
                fallback_endpoints=(),
                session=session,
                timeout=25.0,
                max_attempts=2,
            )
            if not df.empty:
                df["query_epoch"] = label
                frames.append(df)
        except SandboxNetworkBlockedError:
            raise
        except Exception as exc:
            epoch_failures += 1
            print(f"    [SIMBAD WARN {label}] {exc}", flush=True)

    if not frames:
        empty_df = pd.DataFrame()
        if epoch_failures >= 2:
            empty_df.attrs["simbad_query_failed"] = True
        return empty_df
    combined = pd.concat(frames, ignore_index=True)
    if "main_id" in combined.columns:
        combined = combined.sort_values("sep_arcsec", ascending=True).drop_duplicates(subset=["main_id"])
    return combined.reset_index(drop=True)


def query_harvard_simbad_bib(simbad_df: pd.DataFrame, session: Any) -> tuple[bool, dict[str, Any]]:
    if simbad_df.empty or "oid" not in simbad_df.columns:
        return check_simbad_debris_bib(simbad_df)
    oids = [str(int(float(v))) for v in simbad_df["oid"].dropna().tolist() if _fval(v) is not None]
    if not oids:
        return check_simbad_debris_bib(simbad_df)
    in_clause = ", ".join(oids[:10])
    adql = (
        "SELECT DISTINCT r.bibcode, r.title "
        "FROM has_ref AS hr "
        "JOIN ref AS r ON hr.oidbibref = r.oidbib "
        f"WHERE hr.oidref IN ({in_clause})"
    )
    try:
        bib_df = run_tap_sync(
            adql,
            HARVARD_SIMBAD_TAP,
            fallback_endpoints=(),
            session=session,
            timeout=25.0,
            max_attempts=2,
        )
        return check_simbad_debris_bib(simbad_df, bib_rows=bib_df)
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        print(f"    [SIMBAD BIB WARN] {exc}", flush=True)
        return False, {"debris_bib_hit": False, "matched_bibcodes": [], "matched_titles": [], "checked": False}


def allwise_wave2_ok(row: dict[str, Any]) -> tuple[bool, str]:
    """Validate AllWISE photometry (AA/AB/BA/BB, cc=00, ext=0)."""
    norm = normalize_wise_columns(row, source="auto")
    ph_qual = _sval(norm.get("ph_qual"))
    cc_flags = _sval(norm.get("cc_flags"))
    ext_flag = int(norm.get("ext_flag", 0) or 0)
    w1 = _fval(norm.get("w1mpro"))
    w2 = _fval(norm.get("w2mpro"))
    w1_err = _fval(norm.get("w1_err"))
    w2_err = _fval(norm.get("w2_err"))
    if w1 is None or w2 is None or w1_err is None or w2_err is None:
        return False, "missing_wise_photometry"
    if len(ph_qual) < 2 or ph_qual[:2] not in {"AA", "AB", "BA", "BB"}:
        return False, f"ph_qual_fail({ph_qual!r})"
    if not cc_flags.startswith("00"):
        return False, f"cc_flags_fail({cc_flags!r})"
    if ext_flag != 0:
        return False, f"ext_flag_nonzero({ext_flag})"
    return True, "ok"


def query_gaia_shell(label: str, where_slice: str, session: Any) -> pd.DataFrame:
    """Query a single parallax/RA slice via ESA Gaia TAP using fast integer allwise_oid join."""
    def _build_adql(join_clause: str) -> str:
        return f"""
SELECT TOP 1000
  g.source_id, g.ra, g.dec, g.b, g.parallax, g.parallax_error, g.parallax_over_error,
  g.pmra, g.pmdec, g.phot_g_mean_mag, g.bp_rp, g.phot_bp_rp_excess_factor,
  g.ruwe, g.astrometric_excess_noise_sig, g.ipd_frac_multi_peak,
  a.designation AS wise_id, a.ra AS wise_ra, a.dec AS wise_dec,
  a.w1mpro, a.w2mpro, a.w1mpro_error, a.w2mpro_error,
  a.ph_qual, a.cc_flags, a.ext_flag, x.angular_distance
FROM gaiadr3.gaia_source AS g
JOIN gaiadr3.allwise_best_neighbour AS x ON g.source_id = x.source_id
JOIN gaiadr1.allwise_original_valid AS a ON {join_clause}
WHERE {where_slice}
  AND g.parallax_over_error > 5.0
  AND ABS(g.b) > 10.0
  AND g.phot_g_mean_mag < 18.8
  AND g.ruwe < 1.1
  AND g.astrometric_excess_noise_sig < 3.0
  AND g.ipd_frac_multi_peak <= 2
  AND g.bp_rp IS NOT NULL
  AND g.bp_rp BETWEEN -0.6 AND 1.2
  AND g.phot_bp_rp_excess_factor BETWEEN (1.0 + 0.015 * g.bp_rp * g.bp_rp) AND (1.3 + 0.06 * g.bp_rp * g.bp_rp)
  AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) > (10.0 + 2.6 * g.bp_rp)
  AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) < 16.5
  AND x.angular_distance < 2.5
  AND (a.ph_qual LIKE 'AA%' OR a.ph_qual LIKE 'AB%' OR a.ph_qual LIKE 'BA%' OR a.ph_qual LIKE 'BB%')
  AND a.cc_flags LIKE '00%'
  AND a.ext_flag = 0
  AND (a.w1mpro - a.w2mpro) > 0.25
  AND (g.phot_g_mean_mag - a.w2mpro) > (1.5 + 0.95 * g.bp_rp)
""".strip()

    adql_fast = _build_adql("x.allwise_oid = a.allwise_oid")
    t0 = time.time()
    print(f"[GAIA] Querying slice {label} (sync, allwise_oid join)...", flush=True)
    try:
        df = run_tap_sync(
            adql_fast,
            GAIA_TAP_SYNC,
            fallback_endpoints=(),
            session=session,
            timeout=65.0,
            max_attempts=1,
        )
        print(f"  -> {label} (sync): {len(df)} rows in {time.time() - t0:.1f}s", flush=True)
        return df
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        print(f"  [ERROR] Slice {label} failed in {time.time() - t0:.1f}s: {str(exc)[:200]}", flush=True)
        return pd.DataFrame()


def load_eval_state() -> dict[str, Any]:
    if EVAL_STATE_JSON.exists():
        try:
            return json.loads(EVAL_STATE_JSON.read_text())
        except Exception:
            pass
    return {"evaluated": {}, "vetted_ids": [], "completed_shells": []}


def save_eval_state(state: dict[str, Any]) -> None:
    EVAL_STATE_JSON.write_text(json.dumps(state, indent=2))


def main() -> None:
    configure_matplotlib_agg()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CUTOUTS_DIR.mkdir(parents=True, exist_ok=True)

    excluded_ids = load_excluded_source_ids()
    print(f"[INIT] Loaded {len(excluded_ids)} excluded Wave 1 Gaia source IDs.", flush=True)
    print(
        f"[INIT] Using calibrated WD photospheric locus: (G-W1)_phot = {G_W1_SLOPE}*(BP-RP) + {G_W1_INTERCEPT}",
        flush=True,
    )

    session = get_shared_session()
    state = load_eval_state()

    # Load existing vetted rows if resuming
    existing_vetted_rows: list[dict[str, Any]] = []
    if VETTED_CSV.exists():
        try:
            df_existing = pd.read_csv(VETTED_CSV, dtype=str)
            existing_vetted_rows = df_existing.to_dict("records")
            print(f"[RESUME] Found {len(existing_vetted_rows)} already vetted candidates in {VETTED_CSV}", flush=True)
        except Exception:
            existing_vetted_rows = []

    vetted_count = len(existing_vetted_rows)
    if vetted_count >= TARGET_VETTED_COUNT:
        print(f"[DONE] Already reached {vetted_count} vetted candidates!", flush=True)
        return

    # Pass 3: Finish missed Galactic-bulge slices (RA 240-300 in 5-deg sub-slices) + high-PM 2.0-2.5" AllWISE matches
    # (CatWISE2020 J2015.5 still enforces strict < 1.8" separation!). Stops immediately upon hitting 25/25!
    shells: list[tuple[str, str]] = []
    for ra0 in range(240, 300, 5):
        shells.append((f"p3_ra{ra0}_{ra0+5}_N", f"g.parallax > 2.0 AND g.parallax < 20.0 AND g.ra >= {float(ra0)} AND g.ra < {float(ra0+5)} AND g.dec >= 0.0"))
        shells.append((f"p3_ra{ra0}_{ra0+5}_S", f"g.parallax > 2.0 AND g.parallax < 20.0 AND g.ra >= {float(ra0)} AND g.ra < {float(ra0+5)} AND g.dec < 0.0"))
    # Also scan high-PM WDs (AllWISE J2010.5 sep 2.0-2.5", CatWISE2020 J2015.5 < 1.8") in fast 30-deg slices
    for ra0 in range(0, 360, 30):
        ra1 = min(360, ra0 + 30)
        op = "<=" if ra1 == 360 else "<"
        shells.append((f"p3_pm_ra{ra0}_{ra1}", f"g.parallax > 2.0 AND g.parallax < 20.0 AND g.ra >= {float(ra0)} AND g.ra {op} {float(ra1)} AND x.angular_distance >= 1.9"))

    cached_df = pd.DataFrame()
    if RAW_POOL_CSV.exists():
        try:
            cached_df = pd.read_csv(RAW_POOL_CSV)
        except Exception:
            cached_df = pd.DataFrame()

    def save_incremental_csv(new_rec: CandidateRecord) -> None:
        nonlocal existing_vetted_rows
        row_dict = new_rec.to_row()
        existing_vetted_rows.append(row_dict)
        pd.DataFrame(existing_vetted_rows).to_csv(VETTED_CSV, index=False)

    # Process shell by shell so we start vetting immediately after the first shell finishes!
    for label, plx_clause in shells:
        if vetted_count >= TARGET_VETTED_COUNT:
            break

        if label not in state.get("completed_shells", []):
            shell_df = query_gaia_shell(label, plx_clause, session)
            if not shell_df.empty:
                shell_df["shell"] = label
                if cached_df.empty:
                    cached_df = shell_df
                else:
                    cached_df = (
                        pd.concat([cached_df, shell_df], ignore_index=True)
                        .drop_duplicates(subset=["source_id"])
                        .reset_index(drop=True)
                    )
                cached_df.to_csv(RAW_POOL_CSV, index=False)
                state.setdefault("completed_shells", []).append(label)
                save_eval_state(state)
        else:
            print(f"[CACHE] Shell {label} already fetched in {RAW_POOL_CSV}", flush=True)

        if cached_df.empty:
            continue

        norm_df = normalize_wise_columns(cached_df, source="esa")
        survivors: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]] = []
        for _, row_s in norm_df.iterrows():
            row_d = row_s.to_dict()
            src_id = _format_source_id(row_d["source_id"])
            if src_id in excluded_ids or src_id in state["evaluated"]:
                continue

            plx = _fval(row_d.get("parallax"))
            g_mag = _fval(row_d.get("phot_g_mean_mag"))
            ruwe = _fval(row_d.get("ruwe"))
            bp_rp = _fval(row_d.get("bp_rp"))
            if plx is None or g_mag is None or ruwe is None or bp_rp is None:
                continue
            if not (2.0 < plx < 20.0 and g_mag < 18.8 and ruwe < 1.1):
                continue

            aw_ok, _ = allwise_wave2_ok(row_d)
            if not aw_ok:
                continue

            ir_m = compute_ir_excess_metrics(
                phot_g_mean_mag=g_mag,
                bp_rp=bp_rp,
                w1mpro=float(row_d["w1mpro"]),
                w2mpro=float(row_d["w2mpro"]),
                w1_err=float(row_d["w1_err"]),
                w2_err=float(row_d["w2_err"]),
                g_w1_slope=G_W1_SLOPE,
                g_w1_intercept=G_W1_INTERCEPT,
            )
            if (
                ir_m["w1_minus_w2"] > 0.25
                and ir_m["sigma_w1_w2"] >= 3.5
                and ir_m["delta_g_w2"] > 1.8
                and ir_m["sigma_g_w2"] >= 5.0
            ):
                ir_m["ir_excess_pass"] = True
                survivors.append((row_d, normalize_wise_columns(row_d, source="esa"), ir_m))

        survivors.sort(
            key=lambda item: float(item[2]["sigma_w1_w2"]) + 0.5 * float(item[2]["sigma_g_w2"]),
            reverse=True,
        )
        print(
            f"[VET] Shell {label}: {len(survivors)} unevaluated IR-excess candidates to vet "
            f"(vetted so far: {vetted_count}/{TARGET_VETTED_COUNT})",
            flush=True,
        )

        for idx, (row_d, wise_norm, ir_m) in enumerate(survivors, start=1):
            if vetted_count >= TARGET_VETTED_COUNT:
                break

            src_id = _format_source_id(row_d["source_id"])
            cand_id = f"WD_GaiaDR3_{src_id}"
            ra_2016 = float(row_d["ra"])
            dec_2016 = float(row_d["dec"])
            pmra = _fval(row_d.get("pmra"))
            pmdec = _fval(row_d.get("pmdec"))
            plx = float(row_d["parallax"])
            g_mag = float(row_d["phot_g_mean_mag"])
            wise_ra = _fval(row_d.get("wise_ra")) or ra_2016
            wise_dec = _fval(row_d.get("wise_dec")) or dec_2016

            print(
                f"  [{idx}/{len(survivors)} | Vetted {vetted_count}/{TARGET_VETTED_COUNT}] "
                f"{cand_id} G={g_mag:.2f} plx={plx:.2f} W1-W2={ir_m['w1_minus_w2']:.2f}({ir_m['sigma_w1_w2']:.1f}s) "
                f"d(G-W2)={ir_m['delta_g_w2']:.2f}",
                flush=True,
            )

            rejection_reasons: list[str] = []

            # 1. Gaia DR3 14" neighbor cone check FIRST (fast, rejects crowded blends)
            mid_ra = 0.5 * (ra_2016 + wise_ra)
            mid_dec = 0.5 * (dec_2016 + wise_dec)
            try:
                nb_df = query_gaia_neighbors_fast(mid_ra, mid_dec, 14.0, session)
            except SandboxNetworkBlockedError:
                raise
            except Exception as exc:
                print(f"    -> SKIP (Gaia neighbor error: {exc})", flush=True)
                continue

            gaia_nb_check = filter_gaia_neighbors(
                target_source_id=src_id,
                target_g_mag=g_mag,
                target_ra_2016=ra_2016,
                target_dec_2016=dec_2016,
                neighbors=nb_df,
                wise_ra=wise_ra,
                wise_dec=wise_dec,
            )
            if not gaia_nb_check["pass"]:
                reason = gaia_nb_check["reasons"][0]
                print(f"    -> REJECT (Gaia neighbor): {reason}", flush=True)
                state["evaluated"][src_id] = reason
                save_eval_state(state)
                continue

            # 2. Harvard SIMBAD 10" cone + bibliography check
            ra_2000, dec_2000 = propagate_coordinates(
                ra_2016, dec_2016, pmra_mas_yr=pmra, pmdec_mas_yr=pmdec, parallax_mas=plx, from_epoch=2016.0, to_epoch=2000.0
            )
            simbad_df = query_harvard_simbad_cone(ra_2016, dec_2016, ra_2000, dec_2000, 10.0, session)
            if getattr(simbad_df, "attrs", {}).get("simbad_query_failed"):
                print("    -> SKIP (SIMBAD query failed)", flush=True)
                continue
            simbad_info = classify_simbad_wd_match(simbad_df)
            if simbad_info["excluded"]:
                reason = f"simbad_excluded_otype({simbad_info['simbad_otype']})"
                print(f"    -> REJECT ({reason}: {simbad_info['simbad_main_id']})", flush=True)
                state["evaluated"][src_id] = reason
                save_eval_state(state)
                continue

            simbad_bib_hit, _ = query_harvard_simbad_bib(simbad_df, session)
            if simbad_bib_hit:
                reason = "known_debris_simbad_bib"
                print(f"    -> REJECT ({reason})", flush=True)
                state["evaluated"][src_id] = reason
                save_eval_state(state)
                continue

            # 3. IRSA AllWISE + CatWISE2020 J2015.5 verification
            aw_irsa_rows, cw_rows = _query_irsa_allwise_and_catwise(ra_2016, dec_2016, session)
            catwise_info: dict[str, Any] = {"pass": False, "sep_arcsec": None, "reasons": ["no_catwise_match"]}
            catwise_name = ""
            if cw_rows:
                c_g = SkyCoord(ra=ra_2016 * u.deg, dec=dec_2016 * u.deg, frame="icrs")
                cw_best = sorted(
                    cw_rows,
                    key=lambda r: float(
                        c_g.separation(SkyCoord(ra=float(r["ra"]) * u.deg, dec=float(r["dec"]) * u.deg, frame="icrs")).arcsec
                    ),
                )[0]
                catwise_name = _sval(cw_best.get("source_name"))
                cw_ok, catwise_info = catwise_quality_ok(
                    cw_best,
                    gaia_ra=ra_2016,
                    gaia_dec=dec_2016,
                    gaia_pmra=pmra,
                    gaia_pmdec=pmdec,
                )
                if not cw_ok:
                    rejection_reasons.extend(catwise_info["reasons"])
            else:
                rejection_reasons.append("no_catwise2020_match")

            if aw_irsa_rows:
                c_g = SkyCoord(ra=ra_2016 * u.deg, dec=dec_2016 * u.deg, frame="icrs")
                aw_best = sorted(
                    aw_irsa_rows,
                    key=lambda r: float(
                        c_g.separation(SkyCoord(ra=float(r["ra"]) * u.deg, dec=float(r["dec"]) * u.deg, frame="icrs")).arcsec
                    ),
                )[0]
                aw_irsa_ok, aw_irsa_msg = allwise_wave2_ok(aw_best)
                aw_irsa_sep = float(
                    c_g.separation(SkyCoord(ra=float(aw_best["ra"]) * u.deg, dec=float(aw_best["dec"]) * u.deg, frame="icrs")).arcsec
                )
                if not aw_irsa_ok or aw_irsa_sep >= 2.5:
                    rejection_reasons.append(f"irsa_allwise_fail({aw_irsa_msg},sep={aw_irsa_sep:.2f})")

            if rejection_reasons:
                print(f"    -> REJECT (WISE/CatWISE): {rejection_reasons[0]}", flush=True)
                state["evaluated"][src_id] = rejection_reasons[0]
                save_eval_state(state)
                continue

            # 4. Novelty classification
            novelty_status, is_known_debris = classify_vizier_novelty(
                simbad_status=simbad_info["simbad_status"],
                simbad_excluded=bool(simbad_info["excluded"]),
                gf21_pwd=None,
                debris_catalog_hits=(),
                simbad_debris_bib_hit=simbad_bib_hit,
            )
            if is_known_debris:
                state["evaluated"][src_id] = "known_debris"
                save_eval_state(state)
                continue

            # 5. Multi-band cutout download (LS-DR10/PS1 + DSS2 + unWISE W1/W2) + pixel artifact rubric
            metrics_box = (
                f"W1-W2={ir_m['w1_minus_w2']:.2f} ({ir_m['sigma_w1_w2']:.1f}sig)\n"
                f"d(G-W2)={ir_m['delta_g_w2']:.2f} ({ir_m['sigma_g_w2']:.1f}sig)\n"
                f"G={g_mag:.2f} d={1000.0/plx:.1f}pc"
            )
            rubric_res, cutout_png = _fetch_and_evaluate_cutouts(
                cand_id=cand_id,
                ra_2016=ra_2016,
                dec_2016=dec_2016,
                pmra=pmra,
                pmdec=pmdec,
                parallax=plx,
                wise_ra=wise_ra,
                wise_dec=wise_dec,
                metrics_box=metrics_box,
                nearby_sources=gaia_nb_check["nearby_sources"],
                cutouts_dir=CUTOUTS_DIR,
                session=session,
            )
            if not rubric_res.get("pass", False):
                reason = f"artifact_rubric({rubric_res.get('notes', 'FAIL')})"
                print(f"    -> REJECT ({reason})", flush=True)
                try:
                    Path(cutout_png).unlink(missing_ok=True)
                except Exception:
                    pass
                state["evaluated"][src_id] = reason
                save_eval_state(state)
                continue

            # PASSED ALL VETTING!
            rec = _build_candidate_record(
                cand_id=cand_id,
                gaia_row=row_d,
                wise_norm=wise_norm,
                ir_metrics=ir_m,
                catwise_info=catwise_info,
                catwise_name=catwise_name,
                simbad_info=simbad_info,
                novelty_status=novelty_status,
                target_portal="BACKYARD_WORLDS_WD",
                secondary_portals="NASA_DISK_DETECTIVE",
                cutout_png_path=cutout_png,
                lightcurve_png_path="",
                rubric_result=rubric_res,
                vetting_status="VETTED_SUBMISSION_READY",
                tess_res=None,
                tic_id="",
                gf21_pwd=None,
            )
            save_incremental_csv(rec)
            vetted_count += 1
            state["evaluated"][src_id] = "VETTED_SUBMISSION_READY"
            state["vetted_ids"].append(src_id)
            save_eval_state(state)
            print(
                f"    ==> [VETTED #{vetted_count}/{TARGET_VETTED_COUNT}] {cand_id} "
                f"({novelty_status}, SIMBAD={simbad_info['simbad_status']}, PNG={Path(cutout_png).name})",
                flush=True,
            )

    print(f"\n[COMPLETE] Total vetted Wave 2 WD debris candidates: {vetted_count} -> {VETTED_CSV}", flush=True)


if __name__ == "__main__":
    main()
