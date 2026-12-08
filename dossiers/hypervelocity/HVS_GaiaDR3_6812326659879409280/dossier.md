# Candidate Dossier: `HVS_GaiaDR3_6812326659879409280`

- **Track:** `hypervelocity` (Track 3 — Hypervelocity 'Runaway' Stars)
- **Vetting Status:** `VETTED_SUBMISSION_READY`
- **Novelty Status:** `NOVEL_CANDIDATE`
- **Generated (UTC):** `2026-12-08T11:41:29Z`

## 1. Exact ICRS Coordinates

| Reference Frame / Epoch | RA (deg) | Dec (deg) | RA (HMS) | Dec (DMS) |
| :--- | ---: | ---: | :--- | :--- |
| Primary (`J2016.0`) | 330.77565968 | -25.07568616 | `22:03:06.158` | `-25:04:32.47` |
| ICRS J2000.0 | 330.77572820 | -25.07539574 | `22:03:06.175` | `-25:04:31.42` |
| Gaia DR3 J2016.0 | 330.77565968 | -25.07568616 | `—` | `—` |

## 2. Catalog Identifiers & Cross-Match Status

| Field | Value |
| :--- | :--- |
| Primary Catalog ID | `Gaia DR3 6812326659879409280` |
| Secondary Catalog IDs | `N/A` |
| SIMBAD Status | `NOT_IN_SIMBAD` |
| SIMBAD Main ID | `N/A` |
| SIMBAD Object Type | `N/A` |
| SIMBAD Separation (arcsec) | `N/A` |

## 3. Quantitative Measurements & Uncertainties

| Metric | Value |
| :--- | :--- |
| `source_id` | `6812326659879409280` |
| `parallax_mas` | `0.47277` |
| `parallax_error_mas` | `0.03012` |
| `parallax_over_error` | `15.69` |
| `pmra_mas_yr` | `-13.9654` |
| `pmra_error_mas_yr` | `0.0295897` |
| `pmdec_mas_yr` | `-65.3449` |
| `pmdec_error_mas_yr` | `0.0273403` |
| `pm_tot_mas_yr` | `66.8205` |
| `ruwe` | `1.0404` |
| `astrometric_params_solved` | `31` |
| `visibility_periods_used` | `16` |
| `astrometric_matched_transits` | `30` |
| `astrometric_excess_noise` | `0.0405` |
| `astrometric_excess_noise_sig` | `0.337` |
| `ipd_frac_multi_peak` | `0` |
| `ipd_gof_harmonic_amplitude` | `0.0274` |
| `duplicated_source` | `False` |
| `phot_g_mean_mag` | `15.1661` |
| `bp_rp` | `0.637` |
| `phot_bp_rp_excess_factor` | `1.1896` |
| `abs_mag_g` | `3.5394` |
| `is_wd_locus` | `False` |
| `galactic_l_deg` | `26.2916` |
| `galactic_b_deg` | `-52.3274` |
| `v_tan_km_s` | `670.01` |
| `v_tan_low1sig_km_s` | `629.87` |
| `v_tan_zp_km_s` | `630.03` |
| `v_gal_min_km_s` | `465.1` |
| `v_gal_vrad_at_min_km_s` | `-70` |
| `velocity_tier` | `HIGH_VTAN_HALO_TIER` |
| `dss2_epoch_year` | `1991.25` |
| `dss2_epoch_source` | `FALLBACK:1991.25` |
| `recent_epoch_survey` | `PS1` |
| `recent_epoch_year` | `2012.27` |
| `epoch_baseline_yr` | `21.02` |
| `predicted_dss2_offset_arcsec` | `1.653` |
| `dss2_detected_snr` | `55.83` |

## 4. Vetting & Artifact Rubric Summary

- **Artifact Rubric Pass:** `True`
- **Artifact Rubric Notes:** recent(PS1): PASS
- **Track Selection Thresholds:** `abs_gal_b_min_deg=15.0`, `astrometric_excess_noise_max=1.0`, `astrometric_excess_noise_sig_max=2.0`, `astrometric_matched_transits_min=12`, `astrometric_params_solved=[31, 95]`, `default_top_eval_cap=150`, `default_vetted_cutout_cap=20`, `duplicated_source=False`, `gaia_neighbor_reject_arcsec=4.0`, `gaia_zp_offset_mas=0.03`, `ipd_frac_multi_peak_max=2`, `ipd_gof_harmonic_amplitude_max=0.1`, `max_per_parallax_shell=1000`, `parallax_min_mas=0.1`, `parallax_over_error_min=10.0`, `phot_g_mean_mag_max=19.0`, `riello_bp_rp_excess_guard=True`, `ruwe_max=1.4`, `simbad_cone_arcsec=15.0`, `simbad_direct_reject_arcsec=5.0`, `simbad_high_pm_epoch_match_arcsec=3.0`, `v_gal_escape_tier_min_km_s=500.0`, `v_tan_low1sig_min_km_s=400.0`, `v_tan_min_km_s=450.0`, `v_tan_zp_min_km_s_if_plx_lt_0.5=400.0`, `visibility_periods_used_min=12`, `vizier_hvs_cone_arcsec=10.0`
- **Track Funnel Summary:** 5 selection steps; final_vetted_count=`20`, known_recovered_count=`23`

## 5. Visual Verification Artifacts

- **Cutout PNG (workspace-relative):** `track_hypervelocity/cutouts/HVS_GaiaDR3_6812326659879409280.png`
- **Cutout PNG (dossier-relative):** `../../../track_hypervelocity/cutouts/HVS_GaiaDR3_6812326659879409280.png`
- **Cutout PNG (absolute):** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/track_hypervelocity/cutouts/HVS_GaiaDR3_6812326659879409280.png` (exists=True)
- **Light-Curve PNG:** `N/A`

## 6. Target Portal & Pre-Filled Submission Payload

- **Primary Target Portal:** `GAIA_SIMBAD_FOLLOWUP_DOSSIER` — **Gaia / SIMBAD Follow-Up Spectroscopy Dossier**
- **Portal URL:** https://simbad.cds.unistra.fr/simbad/
- **Secondary Portals:** None

### Pre-Filled Form Fields (`portal_form_fields`)

```json
{
  "reference_url": "https://simbad.cds.unistra.fr/simbad/",
  "candidate_id": "HVS_GaiaDR3_6812326659879409280",
  "gaia_dr3_source_id": 6812326659879409280,
  "ra_j2016_deg": 330.77565968,
  "dec_j2016_deg": -25.07568616,
  "ra_j2000_deg": 330.7757282,
  "dec_j2000_deg": -25.07539574,
  "ra_j2000_hms": "22:03:06.175",
  "dec_j2000_dms": "-25:04:31.42",
  "parallax_mas": 0.47277,
  "parallax_error_mas": 0.03012,
  "parallax_over_error": 15.69,
  "pmra_mas_yr": -13.9654,
  "pmdec_mas_yr": -65.3449,
  "v_tan_km_s": 670.01,
  "v_tan_low1sig_km_s": 629.87,
  "v_tan_zp_km_s": 630.03,
  "v_gal_min_km_s": 465.1,
  "velocity_tier": "HIGH_VTAN_HALO_TIER",
  "ruwe": 1.0404,
  "phot_g_mean_mag": 15.1661,
  "bp_rp": 0.637,
  "simbad_status": "NOT_IN_SIMBAD",
  "followup_notes": "Uncatalogued high-tangential-velocity star HVS_GaiaDR3_6812326659879409280; recommended for radial-velocity and spectroscopic abundance follow-up."
}
```

### Step-by-Step Submission Instructions

1. No citizen-science portal ingestion applies to non-WD hypervelocity stars; retain this local follow-up spectroscopy dossier for telescope/proposal submission.
2. Verify SIMBAD status at https://simbad.cds.unistra.fr/simbad/ using both J2016.0 and J2000.0 coordinates.
3. Use the Gaia DR3 astrometry (v_tan, v_tan_low1sig, v_tan_zp, v_gal_min, RUWE) and multi-epoch DSS2 vs LS-DR10/PS1 PNGs to propose spectroscopic radial-velocity confirmation.
