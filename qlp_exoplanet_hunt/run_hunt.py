"""CLI runner for the isolated TESS QLP FFI M/K-dwarf exoplanet transit hunt."""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from .config import (
    CACHE_DIR,
    CHECKPOINT_DIR,
    FALLBACK_NCVZ_SECTORS,
    FALLBACK_SOUTHERN_SECTORS,
    HUNT_ROOT,
    MAX_WORKERS,
    NCVZ_TILES,
    PLOTS_DIR,
    PRIMARY_SECTORS,
    SCVZ_TILES,
    TESSCUT_DIR,
    configure_environment,
    ensure_max_workers,
)

configure_environment()

import numpy as np

from . import catalogs
from .catalogs import (
    SandboxNetworkBlockedError,
    create_session,
    fetch_known_exofop_tics,
    query_tic_mk_dwarfs,
)
from .dossiers import write_all_dossiers_and_tables
from .plotting import make_4panel_lc_plot, make_tpf_diff_plot
from .qlp_io import fetch_and_stitch_qlp
from .transit_search import search_transits
from .vetting import vet_candidate


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items() if not str(k).startswith("_")}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, Path):
        return obj.as_posix()
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        v = float(obj)
        return v if math.isfinite(v) else None
    if isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    return obj


def _tiles_for_mode(mode: str) -> list[dict[str, Any]]:
    if mode == "scvz":
        return list(SCVZ_TILES)
    if mode == "ncvz":
        return list(NCVZ_TILES)
    if mode == "both":
        return list(SCVZ_TILES) + list(NCVZ_TILES)
    raise ValueError(f"Unsupported tiles mode: {mode}")


def _load_checkpoint(checkpoint_file: Path) -> tuple[set[int], list[dict[str, Any]], list[dict[str, Any]]]:
    done_tics: set[int] = set()
    audit_rows: list[dict[str, Any]] = []
    vetted_rows: list[dict[str, Any]] = []
    if not checkpoint_file.exists():
        return done_tics, audit_rows, vetted_rows

    with checkpoint_file.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            tic_val = rec.get("tic")
            if tic_val is not None:
                done_tics.add(int(tic_val))
            ar = rec.get("audit_row")
            if isinstance(ar, dict):
                audit_rows.append(ar)
                if ar.get("vet_status") == "PASS":
                    vetted_rows.append(ar)
    return done_tics, audit_rows, vetted_rows


def _append_checkpoint(
    checkpoint_file: Path,
    *,
    tic: int,
    sectors: list[int],
    status: str,
    audit_row: dict[str, Any] | None = None,
) -> None:
    checkpoint_file.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "tic": int(tic),
        "sectors": [int(s) for s in sectors],
        "status": status,
        "audit_row": _json_safe(audit_row) if audit_row is not None else None,
    }
    with checkpoint_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(payload, allow_nan=False) + "\n")
        fh.flush()


def _scan_one_tic(
    sess: Any,
    tic_row: dict[str, Any],
    sectors: list[int],
) -> tuple[int, str, dict[str, Any] | None]:
    tic = int(tic_row["tic"])
    lc_bundle = fetch_and_stitch_qlp(sess, tic_row, sectors, max_workers=1)
    if lc_bundle is None:
        return tic, "NO_LC", None
    cand = search_transits(lc_bundle)
    if cand is None:
        return tic, "NO_TRANSIT", None
    return tic, "HIT", cand


def _generate_pass_plots(
    vetted_row: dict[str, Any],
    cand: dict[str, Any],
    *,
    plots_dir: Path = PLOTS_DIR,
    hunt_root: Path = HUNT_ROOT,
) -> None:
    plots_dir.mkdir(parents=True, exist_ok=True)
    tic = int(vetted_row["tic"])
    sec_tokens = [s.strip() for s in str(vetted_row.get("sectors", "")).split(",") if s.strip()]
    sectors_slug = "_".join(sec_tokens) if sec_tokens else "multi"

    lc_plot_path = plots_dir / f"tic_{tic}_s{sectors_slug}_lc.png"
    make_4panel_lc_plot(vetted_row, cand["lc_bundle"], lc_plot_path)
    vetted_row["lc_plot_path"] = lc_plot_path.relative_to(hunt_root).as_posix()

    tpf_res = vetted_row.get("_tpf_result")
    gaia_df = vetted_row.get("_gaia_df")
    tpf_sec = vetted_row.get("tpf_sector") or sectors_slug
    tpf_plot_path = plots_dir / f"tic_{tic}_s{tpf_sec}_tpf.png"

    if isinstance(tpf_res, dict) and tpf_res.get("diff_img") is not None:
        make_tpf_diff_plot(tpf_res, vetted_row, gaia_df, tpf_plot_path)
        vetted_row["tpf_plot_path"] = tpf_plot_path.relative_to(hunt_root).as_posix()


def _run_wave(
    *,
    wave_name: str,
    sess: Any,
    sectors: list[int],
    tiles: list[dict[str, Any]],
    known_exofop_tics: set[int],
    done_tics: set[int],
    max_targets: int,
    max_workers: int,
    checkpoint_file: Path,
    audit_rows: list[dict[str, Any]],
    vetted_rows: list[dict[str, Any]],
) -> None:
    print(f"\n[{wave_name}] Querying MAST TIC v8.2 M/K dwarfs (sectors={sectors}, max_targets={max_targets})...", flush=True)
    exclude_set = set(known_exofop_tics) | set(done_tics)
    tic_df = query_tic_mk_dwarfs(
        tiles,
        exclude_tics=exclude_set,
        max_targets=max_targets,
    )
    if tic_df.empty:
        print(f"[{wave_name}] 0 unsearched TIC targets matched criteria.", flush=True)
        return

    targets = tic_df.to_dict(orient="records")
    print(
        f"[{wave_name}] Scanning {len(targets)} M/K dwarfs across sectors {sectors} (max_workers={max_workers})...",
        flush=True,
    )

    hits: list[dict[str, Any]] = []
    n_no_lc = 0
    n_no_transit = 0
    t_start = time.time()

    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        fut_map = {pool.submit(_scan_one_tic, sess, row, sectors): int(row["tic"]) for row in targets}
        completed = 0
        for fut in as_completed(fut_map):
            completed += 1
            tic = fut_map[fut]
            try:
                _, status, cand = fut.result()
            except SandboxNetworkBlockedError:
                raise
            except Exception as exc:
                print(f"  [WARN] TIC {tic} scan failed: {exc}", flush=True)
                status, cand = "SCAN_ERR", None

            if status == "HIT" and cand is not None:
                hits.append(cand)
            else:
                if status == "NO_LC":
                    n_no_lc += 1
                else:
                    n_no_transit += 1
                done_tics.add(tic)
                _append_checkpoint(checkpoint_file, tic=tic, sectors=sectors, status=status, audit_row=None)

            if completed % 100 == 0 or completed == len(targets):
                elapsed = time.time() - t_start
                print(
                    f"  [{wave_name}] {completed}/{len(targets)} scanned ({elapsed:.1f}s) | "
                    f"hits={len(hits)}, no_lc={n_no_lc}, no_transit={n_no_transit}",
                    flush=True,
                )

    print(f"[{wave_name}] Stage-1 complete: {len(hits)} transit hit(s) proceeding to 11-gate vetting...", flush=True)
    for idx, cand in enumerate(hits, 1):
        tic = int(cand["tic"])
        vrow = vet_candidate(cand, sess=sess, known_exofop_tics=known_exofop_tics)
        if vrow["vet_status"] == "PASS":
            _generate_pass_plots(vrow, cand)
            vetted_rows.append(vrow)

        vrow.pop("_tpf_result", None)
        vrow.pop("_gaia_df", None)
        audit_rows.append(vrow)
        done_tics.add(tic)
        _append_checkpoint(checkpoint_file, tic=tic, sectors=sectors, status="VETTED", audit_row=vrow)

        p_txt = f"P={vrow['period_d']:.5f}d" if np.isfinite(vrow["period_d"]) else "SINGLE"
        print(
            f"  [VET {idx}/{len(hits)}] TIC {tic} ({vrow['transit_type']} {p_txt}, S{vrow['sectors']}) | "
            f"depth={vrow['depth_ppm']:.0f}ppm, SNR={vrow['snr']:.1f}, TPF={vrow['tpf_flag']} "
            f"=> {vrow['vet_status']} ({vrow['reject_reasons'] or 'CLEAN'})",
            flush=True,
        )


def _parse_record_sectors(rec: dict[str, Any], audit_row: dict[str, Any] | None) -> list[int]:
    secs: list[int] = []
    raw_rec = rec.get("sectors")
    if isinstance(raw_rec, (list, tuple)):
        for s in raw_rec:
            try:
                secs.append(int(s))
            except (TypeError, ValueError):
                pass
    if not secs and isinstance(audit_row, dict):
        raw_ar = str(audit_row.get("sectors") or "")
        for tok in raw_ar.replace(";", ",").split(","):
            tok = tok.strip()
            if tok:
                try:
                    secs.append(int(tok))
                except ValueError:
                    pass
    return sorted(set(secs))


def _fetch_tic_metadata_map(
    tic_ids: list[int],
    audit_by_tic: dict[int, dict[str, Any]],
) -> dict[int, dict[str, Any]]:
    """Fetch full TIC metadata via catalogs.query_tic_by_ids (with fallback to stored audit_row)."""
    meta_map: dict[int, dict[str, Any]] = {}
    if not tic_ids:
        return meta_map

    query_fn = getattr(catalogs, "query_tic_by_ids", None)
    df = None
    if callable(query_fn):
        df = query_fn(tic_ids)
    else:
        # Fallback if catalogs.query_tic_by_ids is not present
        try:
            from astroquery.mast import Catalogs
            import pandas as pd

            frames = []
            for i in range(0, len(tic_ids), 100):
                chunk = [str(int(t)) for t in tic_ids[i : i + 100]]
                tbl = Catalogs.query_criteria(catalog="Tic", ID=chunk)
                if tbl is not None and len(tbl) > 0:
                    cdf = tbl if isinstance(tbl, pd.DataFrame) else tbl.to_pandas()
                    frames.append(cdf)
            if frames:
                raw_df = pd.concat(frames, ignore_index=True)
                df = pd.DataFrame(
                    {
                        "tic": catalogs._extract_tic_series(raw_df, ("ID", "tic", "TIC", "TICID")),
                        "ra_deg": catalogs._extract_tic_series(raw_df, ("ra", "ra_deg", "RA")),
                        "dec_deg": catalogs._extract_tic_series(raw_df, ("dec", "dec_deg", "DEC")),
                        "tmag": catalogs._extract_tic_series(raw_df, ("Tmag", "tmag", "TESSMAG")),
                        "teff": catalogs._extract_tic_series(raw_df, ("Teff", "teff")),
                        "radius_rsun": catalogs._extract_tic_series(raw_df, ("rad", "radius_rsun", "RADIUS")),
                        "gaia_id": catalogs._extract_tic_series(raw_df, ("GAIA", "gaia_id", "gaia"), as_str=True),
                        "pmra": catalogs._extract_tic_series(raw_df, ("pmRA", "pmra")),
                        "pmdec": catalogs._extract_tic_series(raw_df, ("pmDEC", "pmdec")),
                        "dist_pc": catalogs._extract_tic_series(raw_df, ("d", "dist_pc")),
                    }
                )
        except Exception as exc:
            msg = str(exc).lower()
            if "403" in msg and "not allowed by policy" in msg:
                raise SandboxNetworkBlockedError(f"Sandbox blocked TIC ID query: {exc}") from exc
            print(f"[REVET WARN] query_tic_by_ids fallback failed ({exc}); using checkpoint audit metadata.", flush=True)
            df = None

    if df is not None and not df.empty:
        for _, row in df.iterrows():
            try:
                t_val = int(float(row["tic"]))
            except (TypeError, ValueError):
                continue
            meta_map[t_val] = dict(row)

    for tic in tic_ids:
        if tic not in meta_map:
            ar = audit_by_tic.get(tic) or {}
            meta_map[tic] = {
                "tic": int(tic),
                "ra_deg": ar.get("ra_deg", np.nan),
                "dec_deg": ar.get("dec_deg", np.nan),
                "tmag": ar.get("tmag", np.nan),
                "teff": ar.get("teff", np.nan),
                "radius_rsun": ar.get("radius_rsun", np.nan),
                "gaia_id": str(ar.get("gaia_source_id") or ""),
                "pmra": np.nan,
                "pmdec": np.nan,
                "dist_pc": np.nan,
            }
    return meta_map


def _run_revet_checkpoint(
    *,
    sess: Any,
    known_exofop_tics: set[int],
    checkpoint_file: Path,
    max_workers: int,
    out_dir: Path = HUNT_ROOT,
    plots_dir: Path = PLOTS_DIR,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Re-scan and re-vet only previously VETTED checkpoint records, preserving NO_LC/NO_TRANSIT."""
    if not checkpoint_file.exists():
        raise FileNotFoundError(f"Checkpoint file not found for --revet-checkpoint: {checkpoint_file}")

    preserved_records: list[dict[str, Any]] = []
    vetted_entries: dict[int, tuple[list[int], dict[str, Any]]] = {}

    with checkpoint_file.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            tic_val = rec.get("tic")
            if tic_val is None:
                continue
            tic_int = int(tic_val)
            status = str(rec.get("status") or "")
            ar = rec.get("audit_row")
            if status == "VETTED" and isinstance(ar, dict):
                secs = _parse_record_sectors(rec, ar)
                vetted_entries[tic_int] = (secs, ar)
            else:
                preserved_records.append(rec)

    tic_ids = list(vetted_entries.keys())
    print(
        f"[REVET] Loaded {len(preserved_records)} non-VETTED records and {len(tic_ids)} unique VETTED TIC(s) from {checkpoint_file}.",
        flush=True,
    )

    audit_by_tic = {tic: ar for tic, (_, ar) in vetted_entries.items()}
    meta_map = _fetch_tic_metadata_map(tic_ids, audit_by_tic)

    hits: list[tuple[list[int], dict[str, Any]]] = []
    updated_records: list[dict[str, Any]] = []

    if tic_ids:
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            fut_map = {
                pool.submit(_scan_one_tic, sess, meta_map[tic], vetted_entries[tic][0]): tic
                for tic in tic_ids
            }
            for fut in as_completed(fut_map):
                tic = fut_map[fut]
                secs = vetted_entries[tic][0]
                try:
                    _, status, cand = fut.result()
                except SandboxNetworkBlockedError:
                    raise
                except Exception as exc:
                    print(f"  [REVET WARN] TIC {tic} re-scan failed: {exc}", flush=True)
                    status, cand = "SCAN_ERR", None

                if status == "HIT" and cand is not None:
                    hits.append((secs, cand))
                else:
                    updated_records.append(
                        {
                            "tic": int(tic),
                            "sectors": [int(s) for s in secs],
                            "status": status,
                            "audit_row": None,
                        }
                    )

    hits.sort(key=lambda item: int(item[1]["tic"]))
    audit_rows: list[dict[str, Any]] = []
    vetted_rows: list[dict[str, Any]] = []

    for idx, (secs, cand) in enumerate(hits, 1):
        tic = int(cand["tic"])
        vrow = vet_candidate(cand, sess=sess, known_exofop_tics=known_exofop_tics)
        if vrow["vet_status"] == "PASS":
            _generate_pass_plots(vrow, cand, plots_dir=plots_dir, hunt_root=out_dir)
            vetted_rows.append(vrow)

        vrow.pop("_tpf_result", None)
        vrow.pop("_gaia_df", None)
        audit_rows.append(vrow)
        updated_records.append(
            {
                "tic": int(tic),
                "sectors": [int(s) for s in secs],
                "status": "VETTED",
                "audit_row": _json_safe(vrow),
            }
        )
        p_txt = f"P={vrow['period_d']:.5f}d" if np.isfinite(vrow["period_d"]) else "SINGLE"
        print(
            f"  [REVET {idx}/{len(hits)}] TIC {tic} ({vrow['transit_type']} {p_txt}, S{vrow['sectors']}) | "
            f"depth={vrow['depth_ppm']:.0f}ppm, SNR={vrow['snr']:.1f}, BKG={vrow['bkg_sig']:+.2f}s, TPF={vrow['tpf_flag']} "
            f"=> {vrow['vet_status']} ({vrow['reject_reasons'] or 'CLEAN'})",
            flush=True,
        )

    tmp_ckpt = checkpoint_file.with_suffix(".jsonl.tmp")
    with tmp_ckpt.open("w", encoding="utf-8") as fh:
        for rec in preserved_records:
            fh.write(json.dumps(_json_safe(rec), allow_nan=False) + "\n")
        for rec in updated_records:
            fh.write(json.dumps(_json_safe(rec), allow_nan=False) + "\n")
        fh.flush()
    os.replace(tmp_ckpt, checkpoint_file)

    outputs = write_all_dossiers_and_tables(vetted_rows, audit_rows, out_dir=out_dir)
    print(
        f"\n[REVET DONE] Audited={len(audit_rows)}, PASS={len(vetted_rows)} | "
        f"vetted_csv={outputs['vetted_csv']}, audit_csv={outputs['audit_csv']}, "
        f"ctoi_csv={outputs['ctoi_upload_csv']}",
        flush=True,
    )
    return vetted_rows, audit_rows


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TESS QLP FFI M/K-Dwarf Exoplanet Transit Hunt")
    parser.add_argument("--sectors", nargs="+", type=int, default=list(PRIMARY_SECTORS), help="TESS sectors to search")
    parser.add_argument("--max-targets", type=int, default=1500, help="Maximum unique TIC targets per wave")
    parser.add_argument("--max-workers", type=int, default=MAX_WORKERS, help="Thread pool size (1..8)")
    parser.add_argument("--refresh-catalogs", action="store_true", help="Force refresh of ExoFOP TOI/cTOI caches")
    parser.add_argument("--tiles", choices=("scvz", "ncvz", "both"), default="scvz", help="Sky tile region")
    parser.add_argument("--auto-expand", action="store_true", help="Expand to fallback sectors if 0 PASS candidates")
    parser.add_argument("--resume", action="store_true", help="Resume from existing checkpoint JSONL")
    parser.add_argument(
        "--revet-checkpoint",
        action="store_true",
        help="Re-scan and re-vet only VETTED records in --checkpoint-file",
    )
    parser.add_argument(
        "--checkpoint-file",
        type=Path,
        default=CHECKPOINT_DIR / "scan_checkpoint.jsonl",
        help="Path to incremental JSONL checkpoint file",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    max_workers = ensure_max_workers(args.max_workers)
    TESSCUT_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    sess = create_session()
    print("[INIT] Fetching ExoFOP-TESS TOI & cTOI exclusion catalogs...", flush=True)
    known_exofop_tics = fetch_known_exofop_tics(sess, cache_dir=CACHE_DIR, refresh=args.refresh_catalogs)
    print(f"[INIT] Loaded {len(known_exofop_tics)} excluded TIC IDs.", flush=True)

    checkpoint_file = Path(args.checkpoint_file)
    if args.revet_checkpoint:
        _run_revet_checkpoint(
            sess=sess,
            known_exofop_tics=known_exofop_tics,
            checkpoint_file=checkpoint_file,
            max_workers=max_workers,
            out_dir=HUNT_ROOT,
            plots_dir=PLOTS_DIR,
        )
        return 0

    if args.resume and checkpoint_file.exists():
        done_tics, audit_rows, vetted_rows = _load_checkpoint(checkpoint_file)
        print(
            f"[RESUME] Loaded {len(done_tics)} processed TICs "
            f"({len(audit_rows)} audited, {len(vetted_rows)} PASS) from {checkpoint_file}.",
            flush=True,
        )
    else:
        done_tics, audit_rows, vetted_rows = set(), [], []
        if checkpoint_file.exists():
            checkpoint_file.unlink()

    primary_tiles = _tiles_for_mode(args.tiles)
    _run_wave(
        wave_name="PRIMARY",
        sess=sess,
        sectors=[int(s) for s in args.sectors],
        tiles=primary_tiles,
        known_exofop_tics=known_exofop_tics,
        done_tics=done_tics,
        max_targets=args.max_targets,
        max_workers=max_workers,
        checkpoint_file=checkpoint_file,
        audit_rows=audit_rows,
        vetted_rows=vetted_rows,
    )

    if args.auto_expand and len(vetted_rows) == 0:
        fallback_south = [s for s in FALLBACK_SOUTHERN_SECTORS if s not in args.sectors]
        if fallback_south:
            _run_wave(
                wave_name="EXPAND_SOUTH",
                sess=sess,
                sectors=fallback_south,
                tiles=list(SCVZ_TILES),
                known_exofop_tics=known_exofop_tics,
                done_tics=done_tics,
                max_targets=args.max_targets,
                max_workers=max_workers,
                checkpoint_file=checkpoint_file,
                audit_rows=audit_rows,
                vetted_rows=vetted_rows,
            )

    if args.auto_expand and len(vetted_rows) == 0:
        fallback_north = [s for s in FALLBACK_NCVZ_SECTORS if s not in args.sectors]
        if fallback_north:
            _run_wave(
                wave_name="EXPAND_NCVZ",
                sess=sess,
                sectors=fallback_north,
                tiles=list(NCVZ_TILES),
                known_exofop_tics=known_exofop_tics,
                done_tics=done_tics,
                max_targets=args.max_targets,
                max_workers=max_workers,
                checkpoint_file=checkpoint_file,
                audit_rows=audit_rows,
                vetted_rows=vetted_rows,
            )

    outputs = write_all_dossiers_and_tables(vetted_rows, audit_rows, out_dir=HUNT_ROOT)
    print(
        f"\n[DONE] Audited={len(audit_rows)}, PASS={len(vetted_rows)} | "
        f"vetted_csv={outputs['vetted_csv']}, audit_csv={outputs['audit_csv']}, "
        f"ctoi_csv={outputs['ctoi_upload_csv']}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
