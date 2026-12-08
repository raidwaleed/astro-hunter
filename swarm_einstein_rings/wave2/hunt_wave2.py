#!/usr/bin/env python3
"""Wave 2 Strong Gravitational Lens / Einstein Ring Hunter (Target: +40 NEW NOT_IN_SIMBAD).

Uses official NERSC Legacy Survey DR10 Tractor brick catalogs (cached survey-bricks-dr10-south index)
to avoid NOIRLab DataLab TAP timeouts, paired with ls-dr10 + ls-dr10-resid FITS cutout morphology,
Gaia DR3 foreground-star/halo rejection, VizieR 10-catalog known-lens exclusion, and strict
Harvard SIMBAD TAP (`NOT_IN_SIMBAD`) verification.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import math
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np
import pandas as pd

WORKSPACE_ROOT = Path("/Users/a2251/.gemini/antigravity/scratch/astro-hunter")
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from discovery_pipeline.common.config import SIMBAD_TAP_SYNC
from discovery_pipeline.common.cutouts import (
    evaluate_cutout_rubric,
    fetch_legacysurvey_fits,
    fetch_legacysurvey_jpeg,
)
from discovery_pipeline.common.schemas import (
    COMMON_CANDIDATE_COLUMNS,
    CandidateRecord,
)
from discovery_pipeline.common.tap_client import (
    SandboxNetworkBlockedError,
    get_shared_session,
    run_tap_sync,
)
from discovery_pipeline.tracks.einstein_rings import (
    CUT_THRESHOLDS,
    EINSTEIN_RING_EXTRA_COLUMNS,
    _build_candidate_record,
    _merge_subquery_candidates,
    build_high_b_tiles,
    classify_known_lens_and_star,
    evaluate_einstein_ring_cutout,
    fetch_nersc_bricks_index,
    fetch_nersc_tractor_brick,
    make_candidate_id,
    pair_blue_companions_local,
    query_gaia_nearby,
    query_vizier_cfa_known_lenses,
    query_vizier_known_lenses_batch,
    render_einstein_ring_4panel,
    resolve_vizier_lens_tables,
    select_etg_deflectors,
)

HARVARD_SIMBAD_TAP_SYNC = "https://simbad.harvard.edu/simbad/sim-tap/sync"

WAVE2_DIR = WORKSPACE_ROOT / "swarm_einstein_rings" / "wave2"
CUTOUTS_DIR = WAVE2_DIR / "cutouts"
VETTED_CSV = WAVE2_DIR / "vetted_einstein_rings.csv"
WAVE1_CSV = WORKSPACE_ROOT / "track_einstein_rings" / "vetted_candidates.csv"

# Brand-new high-|b| Legacy Survey DR10 strips strictly disjoint from Wave 1 (RA 18-21, Dec -34..-18)
WAVE2_STRIPS: tuple[tuple[float, float, float, float], ...] = (
    (30.0, 46.0, -35.0, -15.0),   # DES / SGC deep high-|b|
    (150.0, 176.0, 0.0, 20.0),    # DECaLS NGC high-|b|
    (195.0, 225.0, -4.0, 16.0),   # DECaLS NGC equatorial backup
)

ALL_CSV_COLUMNS: tuple[str, ...] = tuple(COMMON_CANDIDATE_COLUMNS) + tuple(EINSTEIN_RING_EXTRA_COLUMNS)


def load_existing_coords(csv_paths: list[Path]) -> list[tuple[float, float]]:
    coords: list[tuple[float, float]] = []
    for p in csv_paths:
        if not p.is_file() or p.stat().st_size == 0:
            continue
        try:
            df = pd.read_csv(p)
            if "ra_deg" in df.columns and "dec_deg" in df.columns:
                for ra, dec in zip(df["ra_deg"], df["dec_deg"]):
                    if pd.notna(ra) and pd.notna(dec):
                        coords.append((float(ra), float(dec)))
        except Exception as exc:
            print(f"[wave2] Warning: could not read {p}: {exc}", flush=True)
    return coords


def is_duplicate_coord(ra_deg: float, dec_deg: float, existing: list[tuple[float, float]], tol_arcsec: float = 15.0) -> bool:
    if not existing:
        return False
    cos_d = max(0.1, math.cos(math.radians(dec_deg)))
    tol_deg = tol_arcsec / 3600.0
    for era, edec in existing:
        if abs(dec_deg - edec) <= tol_deg:
            dra = abs(ra_deg - era)
            if dra > 180.0:
                dra = 360.0 - dra
            if math.hypot(dra * cos_d, dec_deg - edec) <= tol_deg:
                return True
    return False


def append_candidate_csv(record: CandidateRecord, csv_path: Path) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not csv_path.is_file() or csv_path.stat().st_size == 0
    row_dict = record.to_row()
    with csv_path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(ALL_CSV_COLUMNS), extrasaction="ignore")
        if write_header:
            writer.writeheader()
        writer.writerow(row_dict)


def query_harvard_simbad_cone(
    ra_deg: float,
    dec_deg: float,
    *,
    radius_arcsec: float = 10.0,
    session=None,
) -> tuple[list[dict[str, Any]], bool]:
    """Query Harvard SIMBAD TAP first (with CDS fallback) for strict NOT_IN_SIMBAD verification."""
    radius_deg = float(radius_arcsec) / 3600.0
    adql = (
        f"SELECT TOP 10 main_id, otype, ra, dec, "
        f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra_deg:.7f}, {dec_deg:.7f})) * 3600.0 AS sep_arcsec "
        f"FROM basic "
        f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra_deg:.7f}, {dec_deg:.7f}, {radius_deg:.6f})) "
        f"ORDER BY sep_arcsec ASC"
    )
    try:
        df, _ = run_tap_sync(
            adql,
            HARVARD_SIMBAD_TAP_SYNC,
            fallback_endpoints=(SIMBAD_TAP_SYNC,),
            session=session,
            timeout=15.0,
            max_attempts=2,
            return_meta=True,
        )
        rows = [] if df.empty else df.to_dict(orient="records")
        return rows, True
    except SandboxNetworkBlockedError:
        raise
    except Exception as exc:
        print(f"[wave2]   SIMBAD query failed ({ra_deg:.5f}, {dec_deg:+.5f}): {exc}", flush=True)
        return [], False


def fetch_tile_candidates_from_nersc_bricks(
    tile,
    bricks_index: pd.DataFrame,
    sess,
    *,
    bricks_per_tile: int = 12,
    max_workers: int = 6,
) -> pd.DataFrame:
    """Download official NERSC DR10 Tractor FITS bricks in tile and run Sub-query A + Sub-query B."""
    t0 = time.monotonic()
    bricks_df = bricks_index[
        bricks_index["ra"].between(tile.ra_min, tile.ra_max)
        & bricks_index["dec"].between(tile.dec_min, tile.dec_max)
        & (bricks_index["nobs_med_g"] >= 2)
        & (bricks_index["nobs_med_r"] >= 2)
        & (bricks_index["nobs_med_z"] >= 2)
    ]
    if bricks_df.empty:
        print(f"[wave2] Tile {tile.label}: 0 qualifying bricks", flush=True)
        return pd.DataFrame()

    chosen = bricks_df.head(bricks_per_tile).to_dict(orient="records")
    sub_a_parts: list[pd.DataFrame] = []
    sub_b_parts: list[pd.DataFrame] = []
    total_etgs = 0
    ok_bricks = 0

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        fut_map = {
            pool.submit(fetch_nersc_tractor_brick, str(b["brickname"]), float(b["dec"]), session=sess): b
            for b in chosen
        }
        for fut in as_completed(fut_map):
            try:
                df_brick, _ = fut.result()
                ok_bricks += 1
                if df_brick.empty:
                    continue
                etg_df = select_etg_deflectors(df_brick)
                total_etgs += len(etg_df)
                if etg_df.empty:
                    continue
                sub_a_b = etg_df[
                    (etg_df["rchisq_g"] > CUT_THRESHOLDS["subquery_a_min_rchisq_g"])
                    & (etg_df["rchisq_g_z_ratio"] > CUT_THRESHOLDS["subquery_a_min_rchisq_g_z_ratio"])
                ]
                if not sub_a_b.empty:
                    sub_a_parts.append(sub_a_b)
                blue_b = df_brick[
                    (df_brick["maskbits"].isin([0, 4096]))
                    & (df_brick["flux_g"] > 0.0)
                    & (df_brick["flux_r"] > 0.0)
                    & (df_brick["dered_mag_g"].between(19.5, 23.8))
                    & ((df_brick["dered_mag_g"] - df_brick["dered_mag_r"]) < 0.7)
                ]
                if not blue_b.empty:
                    paired = pair_blue_companions_local(etg_df, blue_b, min_sep_arcsec=1.0, max_sep_arcsec=4.5)
                    if not paired.empty:
                        sub_b_parts.append(paired)
            except SandboxNetworkBlockedError:
                raise
            except Exception as exc:
                bname = fut_map[fut]["brickname"]
                print(f"[wave2]   Brick {bname} error: {exc}", flush=True)

    df_a = pd.concat(sub_a_parts, ignore_index=True) if sub_a_parts else pd.DataFrame()
    df_b = pd.concat(sub_b_parts, ignore_index=True) if sub_b_parts else pd.DataFrame()
    merged = _merge_subquery_candidates(df_a, df_b)
    elapsed = round(time.monotonic() - t0, 1)
    print(
        f"[wave2] Tile {tile.label} (|b|={abs(tile.gal_b_center):.1f}): "
        f"bricks={ok_bricks}/{len(chosen)}, ETGs={total_etgs}, "
        f"A={len(df_a)}, B={len(df_b)}, merged={len(merged)} ({elapsed}s)",
        flush=True,
    )
    return merged


def main() -> int:
    parser = argparse.ArgumentParser(description="Wave 2 Einstein Ring Hunter")
    parser.add_argument("--target", type=int, default=40, help="Target number of vetted NOT_IN_SIMBAD candidates")
    parser.add_argument("--max-tiles", type=int, default=80, help="Maximum 2x2 deg tiles to scan")
    parser.add_argument("--bricks-per-tile", type=int, default=12, help="NERSC Tractor bricks per tile")
    parser.add_argument("--cutout-sleep", type=float, default=0.50, help="Sleep seconds between cutout pairs to avoid 429")
    args = parser.parse_args()

    WAVE2_DIR.mkdir(parents=True, exist_ok=True)
    CUTOUTS_DIR.mkdir(parents=True, exist_ok=True)

    sess = get_shared_session()

    # Load exclusion coordinates (Wave 1 + any existing Wave 2 rows for idempotent resume)
    wave1_coords = load_existing_coords([WAVE1_CSV])
    wave2_coords = load_existing_coords([VETTED_CSV])
    excluded_coords = list(wave1_coords) + list(wave2_coords)
    vetted_count = len(wave2_coords)
    print(
        f"[wave2] Starting Wave 2 Einstein Ring hunt (NERSC DR10 bricks): target={args.target}, "
        f"already_vetted={vetted_count}, wave1_excluded={len(wave1_coords)}",
        flush=True,
    )
    if vetted_count >= args.target:
        print(f"[wave2] Target already reached ({vetted_count}/{args.target})!", flush=True)
        return 0

    # Load cached NERSC DR10 South survey-bricks index
    bricks_index, nb_meta = fetch_nersc_bricks_index(session=sess)
    print(f"[wave2] Loaded NERSC DR10 South brick index: {len(bricks_index)} bricks ({nb_meta['elapsed_s']}s)", flush=True)

    # Resolve VizieR known-lens tables once
    vizier_tables: list[dict[str, str]] = []
    use_vizier_cfa = False
    try:
        vizier_tables = resolve_vizier_lens_tables(session=sess)
        if not vizier_tables:
            use_vizier_cfa = True
        print(f"[wave2] VizieR known-lens tables resolved: {len(vizier_tables)} (cfa_fallback={use_vizier_cfa})", flush=True)
    except Exception as exc:
        use_vizier_cfa = True
        print(f"[wave2] VizieR TAP unavailable ({exc}); using CfA Harvard ASU-TSV fallback", flush=True)

    # Interleave Strip 1 (DES SGC RA 30-46) and Strip 2 (DECaLS NGC RA 150-176) for sky diversity
    tiles_s1 = build_high_b_tiles([WAVE2_STRIPS[0]], tile_size_deg=2.0, min_abs_b_deg=20.0)
    tiles_s2 = build_high_b_tiles([WAVE2_STRIPS[1]], tile_size_deg=2.0, min_abs_b_deg=20.0)
    tiles_s3 = build_high_b_tiles([WAVE2_STRIPS[2]], tile_size_deg=2.0, min_abs_b_deg=20.0)

    tiles = []
    max_len = max(len(tiles_s1), len(tiles_s2))
    for i in range(max_len):
        if i < len(tiles_s1):
            tiles.append(tiles_s1[i])
        if i < len(tiles_s2):
            tiles.append(tiles_s2[i])
    tiles.extend(tiles_s3)
    tiles = tiles[: args.max_tiles]
    print(f"[wave2] Planned {len(tiles)} fresh high-|b| tiles (S1={len(tiles_s1)}, S2={len(tiles_s2)}, S3={len(tiles_s3)})", flush=True)

    seen_cids: set[str] = set()
    total_cutouts_checked = 0
    total_morph_survivors = 0
    total_simbad_rejected = 0
    total_known_lenses = 0
    consecutive_429 = 0

    for t_idx, tile in enumerate(tiles, start=1):
        if vetted_count >= args.target:
            break
        print(f"\n[wave2] === Tile {t_idx}/{len(tiles)}: {tile.label} (vetted={vetted_count}/{args.target}) ===", flush=True)
        try:
            merged_df = fetch_tile_candidates_from_nersc_bricks(
                tile, bricks_index, sess, bricks_per_tile=args.bricks_per_tile, max_workers=6
            )
        except SandboxNetworkBlockedError as exc:
            print(f"[wave2] FATAL: SandboxNetworkBlockedError: {exc}", flush=True)
            return 2
        except Exception as exc:
            print(f"[wave2] Tile error ({tile.label}): {exc}", flush=True)
            continue

        if merged_df.empty:
            continue

        for _, row in merged_df.iterrows():
            if vetted_count >= args.target:
                break
            row_d = row.to_dict()
            ra_deg = float(row_d["ra"])
            dec_deg = float(row_d["dec"])
            cid = make_candidate_id(ra_deg, dec_deg)

            if cid in seen_cids or is_duplicate_coord(ra_deg, dec_deg, excluded_coords, tol_arcsec=15.0):
                continue
            seen_cids.add(cid)

            total_cutouts_checked += 1
            try:
                sci_fits = fetch_legacysurvey_fits(ra_deg, dec_deg, layer="ls-dr10", size=96, pixscale=0.262, bands="grz", session=sess)
                res_fits = fetch_legacysurvey_fits(ra_deg, dec_deg, layer="ls-dr10-resid", size=96, pixscale=0.262, bands="grz", session=sess)
                consecutive_429 = 0
                time.sleep(args.cutout_sleep)
            except SandboxNetworkBlockedError as exc:
                print(f"[wave2] FATAL: Cutout blocked: {exc}", flush=True)
                return 2
            except Exception as exc:
                msg = str(exc)
                if "429" in msg:
                    consecutive_429 += 1
                    wait_s = min(60.0, 8.0 * consecutive_429)
                    print(f"[wave2]   HTTP 429 on {cid}; backing off {wait_s:.0f}s", flush=True)
                    time.sleep(wait_s)
                else:
                    print(f"[wave2]   Cutout fetch error on {cid}: {exc}", flush=True)
                continue

            pre_eval = evaluate_einstein_ring_cutout(
                sci_fits["data"],
                pixscale_arcsec=0.262,
                resid_cube=res_fits["data"],
                nearby_sources=[],
            )
            if not pre_eval["pass"]:
                continue

            total_morph_survivors += 1

            # Check Gaia DR3 nearby sources (foreground star + bright halo check)
            gaia_rows: list[dict[str, Any]] = []
            try:
                gaia_rows, _ = query_gaia_nearby(ra_deg, dec_deg, radius_arcsec=90.0, session=sess)
            except Exception as exc:
                print(f"[wave2]   Gaia query error on {cid}: {exc}", flush=True)

            # Check extended_lens artifact rubric with Gaia nearby sources
            full_rubric = evaluate_cutout_rubric(
                sci_fits["data"],
                pixscale_arcsec=0.262,
                mode="extended_lens",
                nearby_sources=gaia_rows,
                psf_fwhm_arcsec=1.3,
            )
            if not full_rubric["pass"]:
                continue

            # Strict Harvard SIMBAD TAP novelty check
            simbad_rows, simbad_ok = query_harvard_simbad_cone(ra_deg, dec_deg, radius_arcsec=10.0, session=sess)
            if not simbad_ok:
                print(f"[wave2]   Skipping {cid}: SIMBAD unavailable", flush=True)
                continue

            # VizieR known strong-lens check (10 catalogs)
            vizier_hits: list[dict[str, Any]] = []
            try:
                if vizier_tables and not use_vizier_cfa:
                    v_map, _, _ = query_vizier_known_lenses_batch([(cid, ra_deg, dec_deg)], vizier_tables, radius_arcsec=10.0, session=sess)
                    vizier_hits = v_map.get(cid, [])
                else:
                    v_map, _, _ = query_vizier_cfa_known_lenses([(cid, ra_deg, dec_deg)], radius_arcsec=10.0, session=sess)
                    vizier_hits = v_map.get(cid, [])
            except Exception as exc:
                print(f"[wave2]   VizieR check error on {cid}: {exc}", flush=True)

            excl = classify_known_lens_and_star(
                gaia_rows,
                simbad_rows,
                vizier_hits,
                simbad_available=True,
            )

            if excl["is_known_lens"]:
                total_known_lenses += 1
                print(f"[wave2]   Known lens recovered & excluded: {cid} ({excl['known_lens_catalog']} {excl['known_lens_id']})", flush=True)
                continue
            if excl["is_foreground_star"]:
                continue
            if excl["simbad_status"] != "NOT_IN_SIMBAD":
                total_simbad_rejected += 1
                print(f"[wave2]   SIMBAD match excluded: {cid} ({excl['simbad_status']} {excl['simbad_main_id']})", flush=True)
                continue

            # Fetch color + residual JPEGs for crisp 4-panel diagnostic PNG
            color_rgb = None
            resid_rgb = None
            try:
                color_rgb = fetch_legacysurvey_jpeg(ra_deg, dec_deg, layer="ls-dr10", size=96, pixscale=0.262, session=sess)["image"]
                resid_rgb = fetch_legacysurvey_jpeg(ra_deg, dec_deg, layer="ls-dr10-resid", size=96, pixscale=0.262, session=sess)["image"]
                time.sleep(0.35)
            except Exception:
                pass

            png_path = CUTOUTS_DIR / f"{cid}.png"
            render_einstein_ring_4panel(
                png_path,
                candidate_id=cid,
                ra_deg=ra_deg,
                dec_deg=dec_deg,
                color_rgb=color_rgb,
                resid_rgb=resid_rgb,
                science_cube=sci_fits["data"],
                eval_result=pre_eval,
                pixscale_arcsec=0.262,
            )

            cand = _build_candidate_record(
                row_d,
                simbad_status=excl["simbad_status"],
                simbad_main_id=excl["simbad_main_id"],
                simbad_otype=excl["simbad_otype"],
                simbad_sep_arcsec=excl["simbad_sep_arcsec"],
                novelty_status=excl["novelty_status"],
                cutout_png_path=str(png_path),
                artifact_rubric_pass=bool(full_rubric["pass"]),
                artifact_rubric_notes=str(full_rubric["notes"]),
                vetting_status="VETTED_SUBMISSION_READY",
                eval_metrics=pre_eval["metrics"],
                residual_mode=pre_eval["residual_mode"],
                known_info=excl,
            )
            append_candidate_csv(cand, VETTED_CSV)
            excluded_coords.append((ra_deg, dec_deg))
            vetted_count += 1
            m = pre_eval["metrics"]
            print(
                f"[wave2]   >>> VETTED #{vetted_count}/{args.target}: {cid} | "
                f"SNR={m['arc_peak_snr']} | az={m['ring_az_coverage']} | "
                f"d(g-r)={m['delta_gr_color']} | tan={m['tangential_alignment']} | "
                f"ch={row_d.get('selection_channel')}",
                flush=True,
            )

    print(
        f"\n[wave2] COMPLETE: vetted={vetted_count}/{args.target}, "
        f"cutouts_checked={total_cutouts_checked}, morph_survivors={total_morph_survivors}, "
        f"simbad_excluded={total_simbad_rejected}, known_lenses={total_known_lenses}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
