"""ExoFOP-TESS cTOI submission dossiers, summary tables, and index generation."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from .config import DOSSIERS_DIR, HUNT_ROOT, configure_environment

configure_environment()

import numpy as np
import pandas as pd

VETTED_COLUMNS = [
    "tic",
    "sectors",
    "ra_deg",
    "dec_deg",
    "ra_hms",
    "dec_dms",
    "tmag",
    "teff",
    "radius_rsun",
    "transit_type",
    "n_transits",
    "period_d",
    "epoch_btjd",
    "epoch_bjd_tdb",
    "duration_hr",
    "depth_ppm",
    "depth_err_ppm",
    "rp_rearth",
    "snr",
    "bls_sde",
    "oot_sigma_ppm",
    "v_ratio",
    "sym_ratio",
    "sap_depth_ppm",
    "sap_depth_sig",
    "sap_det_ratio",
    "bkg_shift",
    "bkg_sig",
    "bkg_peak_sig",
    "oot_step_ppm",
    "edge_dist_hr",
    "min_gap_dist_hr",
    "odd_depth_ppm",
    "even_depth_ppm",
    "odd_even_diff_frac",
    "odd_even_sig",
    "sec_depth_ppm",
    "sec_snr",
    "sap_centroid_px",
    "sap_centroid_sig",
    "tpf_sector",
    "tpf_offset_px",
    "tpf_offset_arcsec",
    "tpf_diff_snr",
    "tpf_ra_deg",
    "tpf_dec_deg",
    "tpf_flag",
    "simbad_status",
    "simbad_main_id",
    "simbad_otype",
    "simbad_sep_arcsec",
    "gaia_status",
    "gaia_source_id",
    "gaia_ruwe",
    "gaia_gmag",
    "gaia_mg",
    "gaia_bprp",
    "gaia_bright_nb_21arcsec",
    "gaia_bright_nb_42arcsec",
    "gaia_worst_nb",
    "exofop_status",
    "exofop_url",
    "vet_status",
    "reject_reasons",
    "clean_score",
    "lc_plot_path",
    "tpf_plot_path",
    "dossier_md_path",
    "ctoi_payload_path",
]

CTOI_UPLOAD_COLUMNS = [
    "TIC ID",
    "RA",
    "Dec",
    "TESS Mag",
    "Transit Epoch (BJD)",
    "Period (days)",
    "Depth ppm",
    "Duration (hrs)",
    "Planet Radius (R_Earth)",
    "Stellar Eff Temp (K)",
    "Stellar Radius (R_Sun)",
    "User Disposition",
    "Discovery Data Source",
    "Notes",
]


def _to_float(val: Any) -> float:
    try:
        v = float(val)
        return v if math.isfinite(v) else float("nan")
    except (TypeError, ValueError):
        return float("nan")


def _json_safe(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items() if not str(k).startswith("_")}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, Path):
        return obj.as_posix()
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        v = float(obj)
        return v if math.isfinite(v) else None
    if isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    return obj


def _rel_posix(path_val: Any, base_dir: Path) -> str:
    if not path_val:
        return ""
    s = str(path_val).strip()
    if not s or s.lower() == "nan":
        return ""
    p = Path(s)
    if p.is_absolute():
        try:
            return p.resolve().relative_to(base_dir.resolve()).as_posix()
        except ValueError:
            return p.as_posix()
    return p.as_posix()


def _fmt(val: Any, fmt: str = ".4f", default: str = "N/A") -> str:
    v = _to_float(val)
    if not math.isfinite(v):
        return default
    return format(v, fmt)


def build_ctoi_row(cand: dict[str, Any]) -> dict[str, Any]:
    """Build one ExoFOP-TESS cTOI upload row with exact schema and single-transit rules."""
    tic = int(cand["tic"])
    ttype = str(cand.get("transit_type", "SINGLE-TRANSIT"))
    p_d = _to_float(cand.get("period_d"))
    epoch_btjd = _to_float(cand.get("epoch_btjd"))
    epoch_bjd = _to_float(cand.get("epoch_bjd_tdb"))
    if not math.isfinite(epoch_bjd) and math.isfinite(epoch_btjd):
        epoch_bjd = epoch_btjd + 2457000.0

    is_single = ttype == "SINGLE-TRANSIT" or not (math.isfinite(p_d) and p_d > 0)
    period_out: Any = "" if is_single else round(p_d, 6)

    sectors = str(cand.get("sectors", ""))
    tpf_sec = cand.get("tpf_sector", "")
    tpf_off = _fmt(cand.get("tpf_offset_px"), ".3f")
    tpf_snr = _fmt(cand.get("tpf_diff_snr"), ".1f")
    snr = _fmt(cand.get("snr"), ".1f")
    v_rat = _fmt(cand.get("v_ratio"), ".2f")
    ruwe = _fmt(cand.get("gaia_ruwe"), ".2f")

    notes = (
        f"TESS QLP FFI {ttype} (S{sectors}); SNR={snr}, V-ratio={v_rat}, "
        f"TESSCut S{tpf_sec} offset={tpf_off}px (diff SNR={tpf_snr}), "
        f"Gaia DR3 RUWE={ruwe}, SIMBAD={cand.get('simbad_otype') or 'not matched'}."
    )

    return {
        "TIC ID": tic,
        "RA": round(_to_float(cand.get("ra_deg")), 6) if math.isfinite(_to_float(cand.get("ra_deg"))) else "",
        "Dec": round(_to_float(cand.get("dec_deg")), 6) if math.isfinite(_to_float(cand.get("dec_deg"))) else "",
        "TESS Mag": round(_to_float(cand.get("tmag")), 3) if math.isfinite(_to_float(cand.get("tmag"))) else "",
        "Transit Epoch (BJD)": round(epoch_bjd, 6) if math.isfinite(epoch_bjd) else "",
        "Period (days)": period_out,
        "Depth ppm": round(_to_float(cand.get("depth_ppm")), 1) if math.isfinite(_to_float(cand.get("depth_ppm"))) else "",
        "Duration (hrs)": round(_to_float(cand.get("duration_hr")), 3) if math.isfinite(_to_float(cand.get("duration_hr"))) else "",
        "Planet Radius (R_Earth)": round(_to_float(cand.get("rp_rearth")), 2) if math.isfinite(_to_float(cand.get("rp_rearth"))) else "",
        "Stellar Eff Temp (K)": round(_to_float(cand.get("teff")), 1) if math.isfinite(_to_float(cand.get("teff"))) else "",
        "Stellar Radius (R_Sun)": round(_to_float(cand.get("radius_rsun")), 3) if math.isfinite(_to_float(cand.get("radius_rsun"))) else "",
        "User Disposition": "PC",
        "Discovery Data Source": "TESS QLP FFI",
        "Notes": notes,
    }


def write_candidate_dossier(
    cand: dict[str, Any],
    *,
    dossiers_dir: str | Path = DOSSIERS_DIR,
) -> dict[str, Any]:
    """Write ExoFOP-TESS cTOI dossier.md and ctoi_submission.json for one surviving candidate."""
    tic = int(cand["tic"])
    d_root = Path(dossiers_dir)
    tic_dir = d_root / f"TIC_{tic}"
    tic_dir.mkdir(parents=True, exist_ok=True)

    ctoi_row = build_ctoi_row(cand)
    ttype = str(cand.get("transit_type", "SINGLE-TRANSIT"))
    p_d = _to_float(cand.get("period_d"))
    p_str = f"{p_d:.6f} d" if (ttype != "SINGLE-TRANSIT" and math.isfinite(p_d)) else "Single-Transit (unconstrained)"

    json_payload = {
        "tic": tic,
        "exofop_ctoi_fields": _json_safe(ctoi_row),
        "host_star": _json_safe(
            {
                "tic": tic,
                "ra_deg": cand.get("ra_deg"),
                "dec_deg": cand.get("dec_deg"),
                "ra_hms": cand.get("ra_hms"),
                "dec_dms": cand.get("dec_dms"),
                "tmag": cand.get("tmag"),
                "teff": cand.get("teff"),
                "radius_rsun": cand.get("radius_rsun"),
                "gaia_source_id": cand.get("gaia_source_id"),
                "gaia_ruwe": cand.get("gaia_ruwe"),
                "gaia_gmag": cand.get("gaia_gmag"),
                "gaia_mg": cand.get("gaia_mg"),
                "gaia_bprp": cand.get("gaia_bprp"),
            }
        ),
        "transit_fit": _json_safe(
            {
                "sectors": cand.get("sectors"),
                "transit_type": ttype,
                "n_transits": cand.get("n_transits"),
                "period_d": None if ttype == "SINGLE-TRANSIT" else cand.get("period_d"),
                "epoch_btjd": cand.get("epoch_btjd"),
                "epoch_bjd_tdb": ctoi_row["Transit Epoch (BJD)"],
                "duration_hr": cand.get("duration_hr"),
                "depth_ppm": cand.get("depth_ppm"),
                "depth_err_ppm": cand.get("depth_err_ppm"),
                "rp_rearth": cand.get("rp_rearth"),
                "snr": cand.get("snr"),
                "bls_sde": cand.get("bls_sde"),
            }
        ),
        "vetting": _json_safe(
            {
                "vet_status": cand.get("vet_status"),
                "clean_score": cand.get("clean_score"),
                "reject_reasons": cand.get("reject_reasons"),
                "v_ratio": cand.get("v_ratio"),
                "sym_ratio": cand.get("sym_ratio"),
                "sap_depth_ppm": cand.get("sap_depth_ppm"),
                "sap_depth_sig": cand.get("sap_depth_sig"),
                "sap_det_ratio": cand.get("sap_det_ratio"),
                "bkg_sig": cand.get("bkg_sig"),
                "bkg_peak_sig": cand.get("bkg_peak_sig"),
                "oot_step_ppm": cand.get("oot_step_ppm"),
                "odd_even_diff_frac": cand.get("odd_even_diff_frac"),
                "odd_even_sig": cand.get("odd_even_sig"),
                "sec_depth_ppm": cand.get("sec_depth_ppm"),
                "sec_snr": cand.get("sec_snr"),
                "sap_centroid_px": cand.get("sap_centroid_px"),
                "sap_centroid_sig": cand.get("sap_centroid_sig"),
                "tpf_sector": cand.get("tpf_sector"),
                "tpf_offset_px": cand.get("tpf_offset_px"),
                "tpf_offset_arcsec": cand.get("tpf_offset_arcsec"),
                "tpf_diff_snr": cand.get("tpf_diff_snr"),
                "tpf_flag": cand.get("tpf_flag"),
                "simbad_status": cand.get("simbad_status"),
                "simbad_main_id": cand.get("simbad_main_id"),
                "simbad_otype": cand.get("simbad_otype"),
                "gaia_status": cand.get("gaia_status"),
                "gaia_bright_nb_21arcsec": cand.get("gaia_bright_nb_21arcsec"),
                "gaia_bright_nb_42arcsec": cand.get("gaia_bright_nb_42arcsec"),
                "gaia_worst_nb": cand.get("gaia_worst_nb"),
                "exofop_status": cand.get("exofop_status"),
            }
        ),
        "artifacts": {
            "lc_plot_path": str(cand.get("lc_plot_path") or ""),
            "tpf_plot_path": str(cand.get("tpf_plot_path") or ""),
            "exofop_url": str(cand.get("exofop_url") or f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}"),
        },
    }

    ctoi_json_path = tic_dir / "ctoi_submission.json"
    ctoi_json_path.write_text(json.dumps(json_payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    exofop_url = cand.get("exofop_url") or f"https://exofop.ipac.caltech.edu/tess/target.php?id={tic}"
    md_lines = [
        f"# ExoFOP-TESS cTOI Candidate Dossier: TIC {tic}",
        "",
        f"- **Vetting Status:** `{cand.get('vet_status', 'N/A')}` (Cleanliness Score: `{_fmt(cand.get('clean_score'), '.1f')}`)",
        f"- **ExoFOP Target Page:** {exofop_url}",
        f"- **TESS Sectors Observed:** `{cand.get('sectors', '')}`",
        f"- **Transit Classification:** `{ttype}` (`n_transits = {cand.get('n_transits', 'N/A')}`)",
        "",
        "## 1. Host Star Properties (Cool M/K Dwarf)",
        "",
        "| Parameter | Value |",
        "| :--- | :--- |",
        f"| TIC ID | `{tic}` |",
        f"| Coordinates (ICRS, J2000) | `{_fmt(cand.get('ra_deg'), '.6f')} deg, {_fmt(cand.get('dec_deg'), '.6f')} deg` (`{cand.get('ra_hms', '')} {cand.get('dec_dms', '')}`) |",
        f"| TESS Magnitude (`Tmag`) | `{_fmt(cand.get('tmag'), '.3f')}` |",
        f"| Effective Temp (`Teff`) | `{_fmt(cand.get('teff'), '.1f')} K` |",
        f"| Stellar Radius (`R_star`) | `{_fmt(cand.get('radius_rsun'), '.3f')} R_sun` |",
        f"| Gaia DR3 `source_id` | `{cand.get('gaia_source_id', '') or 'N/A'}` |",
        f"| Gaia DR3 `Gmag` / `M_G` / `BP-RP` | `{_fmt(cand.get('gaia_gmag'), '.3f')}` / `{_fmt(cand.get('gaia_mg'), '.2f')}` / `{_fmt(cand.get('gaia_bprp'), '.2f')}` |",
        f"| Gaia DR3 `RUWE` | `{_fmt(cand.get('gaia_ruwe'), '.3f')}` |",
        "",
        "## 2. Transit & Planet Candidate Parameters",
        "",
        "| Parameter | Value |",
        "| :--- | :--- |",
        f"| Period | `{p_str}` |",
        f"| Transit Epoch (`BTJD`) | `{_fmt(cand.get('epoch_btjd'), '.5f')}` |",
        f"| Transit Epoch (`BJD_TDB`) | `{_fmt(ctoi_row['Transit Epoch (BJD)'], '.6f')}` |",
        f"| Transit Duration | `{_fmt(cand.get('duration_hr'), '.3f')} hr` |",
        f"| Transit Depth | `{_fmt(cand.get('depth_ppm'), '.1f')} +/- {_fmt(cand.get('depth_err_ppm'), '.1f')} ppm` |",
        f"| Estimated Planet Radius | `{_fmt(cand.get('rp_rearth'), '.2f')} R_earth` |",
        f"| Folded / Local SNR | `{_fmt(cand.get('snr'), '.2f')}` |",
        f"| BLS SDE | `{_fmt(cand.get('bls_sde'), '.2f')}` |",
        f"| OOT Scatter (`1.4826*MAD`) | `{_fmt(cand.get('oot_sigma_ppm'), '.1f')} ppm` |",
        "",
        "## 3. Hardened 11-Gate Vetting Evidence",
        "",
        "| Gate | Diagnostic Metric(s) | Result |",
        "| :--- | :--- | :--- |",
        f"| 1. Host Cuts | `Tmag={_fmt(cand.get('tmag'), '.2f')}`, `Teff={_fmt(cand.get('teff'), '.0f')} K`, `R*={_fmt(cand.get('radius_rsun'), '.3f')} Rsun` | PASS |",
        f"| 2. Depth & Radius | `depth={_fmt(cand.get('depth_ppm'), '.0f')} ppm`, `Rp={_fmt(cand.get('rp_rearth'), '.2f')} R_earth` | PASS |",
        f"| 3. SAP Confirmation | `SAP={_fmt(cand.get('sap_depth_ppm'), '.0f')} ppm` (`{_fmt(cand.get('sap_depth_sig'), '.1f')} sig`), `SAP/DET={_fmt(cand.get('sap_det_ratio'), '.2f')}` | PASS |",
        f"| 4. Background / Step / Pulsator | `bkg_sig={_fmt(cand.get('bkg_sig'), '+.2f')}`, `bkg_peak={_fmt(cand.get('bkg_peak_sig'), '.2f')}`, `oot_step={_fmt(cand.get('oot_step_ppm'), '+.0f')} ppm` | PASS |",
        f"| 5. Morphology | `v_ratio={_fmt(cand.get('v_ratio'), '.2f')}`, `sym_ratio={_fmt(cand.get('sym_ratio'), '.2f')}` | PASS |",
        f"| 6. Odd/Even Match | `odd={_fmt(cand.get('odd_depth_ppm'), '.0f')}`, `even={_fmt(cand.get('even_depth_ppm'), '.0f')} ppm` (`diff={_fmt(cand.get('odd_even_diff_frac'), '.2f')}`, `{_fmt(cand.get('odd_even_sig'), '.2f')} sig`) | PASS |",
        f"| 7. Phase-0.5 Secondary | `sec={_fmt(cand.get('sec_depth_ppm'), '.0f')} ppm` (`{_fmt(cand.get('sec_snr'), '.2f')} sig`) | PASS |",
        f"| 8. QLP Centroid | `sap_centroid={_fmt(cand.get('sap_centroid_px'), '.4f')} px` (`{_fmt(cand.get('sap_centroid_sig'), '.2f')} sig`) | PASS |",
        f"| 9. ExoFOP Novelty | `{cand.get('exofop_status', 'N/A')}` | PASS |",
        f"| 10. SIMBAD (Harvard TAP, 15\") | `status={cand.get('simbad_status', 'N/A')}`, `id={cand.get('simbad_main_id') or 'NONE'}`, `otype={cand.get('simbad_otype') or 'NONE'}` | PASS |",
        f"| 11. Gaia DR3 + TESSCut Diff-Image | `S{cand.get('tpf_sector', 'N/A')}`, `offset={_fmt(cand.get('tpf_offset_px'), '.3f')} px ({_fmt(cand.get('tpf_offset_arcsec'), '.2f')}\")`, `diff_SNR={_fmt(cand.get('tpf_diff_snr'), '.1f')}`, `flag={cand.get('tpf_flag', 'N/A')}`, `nb21={cand.get('gaia_bright_nb_21arcsec', 0)}`, `worst={cand.get('gaia_worst_nb', 'NONE')}` | PASS |",
        "",
        "## 4. Diagnostic Figures & ExoFOP cTOI Payload",
        "",
        f"- **Light-Curve Diagnostic PNG:** `{cand.get('lc_plot_path') or 'N/A'}`",
        f"- **TESSCut Difference-Image PNG:** `{cand.get('tpf_plot_path') or 'N/A'}`",
        f"- **ExoFOP User Disposition:** `PC`",
        f"- **Discovery Data Source:** `TESS QLP FFI`",
        f"- **Submission Notes:** `{ctoi_row['Notes']}`",
        "",
    ]

    dossier_md_path = tic_dir / "dossier.md"
    dossier_md_path.write_text("\n".join(md_lines), encoding="utf-8")

    return {
        "dossier_md_path": dossier_md_path,
        "ctoi_payload_path": ctoi_json_path,
        "ctoi_row": ctoi_row,
    }


def _normalize_row_for_csv(row: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for col in VETTED_COLUMNS:
        val = row.get(col, "")
        if col in ("lc_plot_path", "tpf_plot_path", "dossier_md_path", "ctoi_payload_path"):
            out[col] = _rel_posix(val, out_dir)
        elif val is None:
            out[col] = np.nan if col not in (
                "sectors", "ra_hms", "dec_dms", "transit_type", "tpf_flag",
                "simbad_status", "simbad_main_id", "simbad_otype", "gaia_status",
                "gaia_source_id", "gaia_worst_nb", "exofop_status", "exofop_url",
                "vet_status", "reject_reasons",
            ) else ""
        else:
            out[col] = val
    return out


def write_all_dossiers_and_tables(
    vetted_rows: list[dict[str, Any]],
    audit_rows: list[dict[str, Any]],
    *,
    out_dir: str | Path = HUNT_ROOT,
) -> dict[str, Path]:
    """Write vetted/audit CSVs, ExoFOP cTOI upload table, candidate dossiers, and README_INDEX.md."""
    root = Path(out_dir)
    root.mkdir(parents=True, exist_ok=True)
    dossiers_dir = root / "dossiers"
    dossiers_dir.mkdir(parents=True, exist_ok=True)

    sorted_vetted = sorted(
        vetted_rows,
        key=lambda r: _to_float(r.get("clean_score")) if math.isfinite(_to_float(r.get("clean_score"))) else -9999.0,
        reverse=True,
    )

    audit_by_tic: dict[int, list[dict[str, Any]]] = {}
    for r in audit_rows:
        audit_by_tic.setdefault(int(r["tic"]), []).append(r)

    ctoi_rows: list[dict[str, Any]] = []
    for cand in sorted_vetted:
        cand["lc_plot_path"] = _rel_posix(cand.get("lc_plot_path"), root)
        cand["tpf_plot_path"] = _rel_posix(cand.get("tpf_plot_path"), root)
        res = write_candidate_dossier(cand, dossiers_dir=dossiers_dir)
        md_rel = _rel_posix(res["dossier_md_path"], root)
        json_rel = _rel_posix(res["ctoi_payload_path"], root)
        cand["dossier_md_path"] = md_rel
        cand["ctoi_payload_path"] = json_rel
        ctoi_rows.append(res["ctoi_row"])

        for ar in audit_by_tic.get(int(cand["tic"]), []):
            ar["lc_plot_path"] = cand["lc_plot_path"]
            ar["tpf_plot_path"] = cand["tpf_plot_path"]
            ar["dossier_md_path"] = md_rel
            ar["ctoi_payload_path"] = json_rel

    vetted_csv_path = root / "vetted_qlp_exoplanets.csv"
    audit_csv_path = root / "vetting_audit.csv"
    ctoi_csv_path = dossiers_dir / "exofop_ctoi_upload.csv"
    readme_path = dossiers_dir / "README_INDEX.md"

    df_vetted = pd.DataFrame(
        [_normalize_row_for_csv(r, root) for r in sorted_vetted],
        columns=VETTED_COLUMNS,
    )
    df_vetted.to_csv(vetted_csv_path, index=False)

    df_audit = pd.DataFrame(
        [_normalize_row_for_csv(r, root) for r in audit_rows],
        columns=VETTED_COLUMNS,
    )
    df_audit.to_csv(audit_csv_path, index=False)

    df_ctoi = pd.DataFrame(ctoi_rows, columns=CTOI_UPLOAD_COLUMNS)
    df_ctoi.to_csv(ctoi_csv_path, index=False)

    # Rejection summary across audit_rows
    rej_counts: dict[str, int] = {}
    for r in audit_rows:
        if r.get("vet_status") != "PASS":
            for code in str(r.get("reject_reasons") or "").split(";"):
                code = code.strip()
                if code:
                    rej_counts[code] = rej_counts.get(code, 0) + 1

    idx_lines = [
        "# TESS QLP FFI M/K-Dwarf Exoplanet Hunt — Dossier Index",
        "",
        f"- **Total Candidates Audited:** {len(audit_rows)}",
        f"- **Surviving On-Target Planet Candidates (`PASS`):** {len(sorted_vetted)}",
        f"- **Vetted Table:** `vetted_qlp_exoplanets.csv`",
        f"- **Full Audit Table:** `vetting_audit.csv`",
        f"- **ExoFOP-TESS Batch cTOI Upload CSV:** `dossiers/exofop_ctoi_upload.csv`",
        "",
        "## Surviving Candidates",
        "",
    ]

    if sorted_vetted:
        idx_lines.extend(
            [
                "| TIC | Sectors | Type | Period (d) | Depth (ppm) | Rp (R_earth) | SNR | TPF Offset (px) | Clean Score | Dossier |",
                "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for cand in sorted_vetted:
            tic = int(cand["tic"])
            ttype = str(cand.get("transit_type", ""))
            p_str = _fmt(cand.get("period_d"), ".5f") if ttype != "SINGLE-TRANSIT" else "SINGLE"
            idx_lines.append(
                f"| `{tic}` | `{cand.get('sectors', '')}` | `{ttype}` | `{p_str}` | "
                f"`{_fmt(cand.get('depth_ppm'), '.0f')}` | `{_fmt(cand.get('rp_rearth'), '.2f')}` | "
                f"`{_fmt(cand.get('snr'), '.1f')}` | `{_fmt(cand.get('tpf_offset_px'), '.3f')}` | "
                f"`{_fmt(cand.get('clean_score'), '.1f')}` | `TIC_{tic}/dossier.md` |"
            )
    else:
        idx_lines.append("_No surviving `PASS` candidates in this run._")

    idx_lines.extend(["", "## Rejection Breakdown", ""])
    if rej_counts:
        idx_lines.extend(["| Reject Code | Count |", "| :--- | :--- |"])
        for code, cnt in sorted(rej_counts.items(), key=lambda kv: (-kv[1], kv[0])):
            idx_lines.append(f"| `{code}` | {cnt} |")
    else:
        idx_lines.append("_No rejections recorded._")
    idx_lines.append("")

    readme_path.write_text("\n".join(idx_lines), encoding="utf-8")

    return {
        "vetted_csv": vetted_csv_path,
        "audit_csv": audit_csv_path,
        "ctoi_upload_csv": ctoi_csv_path,
        "readme_index": readme_path,
    }
