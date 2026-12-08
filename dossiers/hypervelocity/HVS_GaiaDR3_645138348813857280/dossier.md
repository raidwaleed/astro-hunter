# Candidate Dossier: `HVS_GaiaDR3_645138348813857280`

- **Track:** `hypervelocity` (Track 3 — Hypervelocity 'Runaway' Stars)
- **Vetting Status:** `VETTED_SUBMISSION_READY`
- **Novelty Status:** `NOVEL_CANDIDATE`
- **Generated (UTC):** `2026-12-08T11:41:29Z`

## 1. Exact ICRS Coordinates

| Reference Frame / Epoch | RA (deg) | Dec (deg) | RA (HMS) | Dec (DMS) |
| :--- | ---: | ---: | :--- | :--- |
| Primary (`J2016.0`) | 144.76046129 | 25.83942441 | `09:39:02.511` | `+25:50:21.93` |
| ICRS J2000.0 | 144.76041411 | 25.83974248 | `09:39:02.499` | `+25:50:23.07` |
| Gaia DR3 J2016.0 | 144.76046129 | 25.83942441 | `—` | `—` |

## 2. Catalog Identifiers & Cross-Match Status

| Field | Value |
| :--- | :--- |
| Primary Catalog ID | `Gaia DR3 645138348813857280` |
| Secondary Catalog IDs | `N/A` |
| SIMBAD Status | `NOT_IN_SIMBAD` |
| SIMBAD Main ID | `N/A` |
| SIMBAD Object Type | `N/A` |
| SIMBAD Separation (arcsec) | `N/A` |

## 3. Quantitative Measurements & Uncertainties

| Metric | Value |
| :--- | :--- |
| `source_id` | `645138348813857280` |
| `parallax_mas` | `0.52627` |
| `parallax_error_mas` | `0.03589` |
| `parallax_over_error` | `14.66` |
| `pmra_mas_yr` | `9.554` |
| `pmra_error_mas_yr` | `0.045855` |
| `pmdec_mas_yr` | `-71.5643` |
| `pmdec_error_mas_yr` | `0.0403625` |
| `pm_tot_mas_yr` | `72.1992` |
| `ruwe` | `1.0359` |
| `astrometric_params_solved` | `31` |
| `visibility_periods_used` | `19` |
| `astrometric_matched_transits` | `49` |
| `astrometric_excess_noise` | `0.0654` |
| `astrometric_excess_noise_sig` | `0.9954` |
| `ipd_frac_multi_peak` | `1` |
| `ipd_gof_harmonic_amplitude` | `0.0227` |
| `duplicated_source` | `False` |
| `phot_g_mean_mag` | `15.2236` |
| `bp_rp` | `0.6433` |
| `phot_bp_rp_excess_factor` | `1.189` |
| `abs_mag_g` | `3.8296` |
| `is_wd_locus` | `False` |
| `galactic_l_deg` | `203.289` |
| `galactic_b_deg` | `47.1966` |
| `v_tan_km_s` | `650.35` |
| `v_tan_low1sig_km_s` | `608.83` |
| `v_tan_zp_km_s` | `615.27` |
| `v_gal_min_km_s` | `427.87` |
| `v_gal_vrad_at_min_km_s` | `70` |
| `velocity_tier` | `HIGH_VTAN_HALO_TIER` |
| `dss2_epoch_year` | `1991.25` |
| `dss2_epoch_source` | `FALLBACK:1991.25` |
| `recent_epoch_survey` | `LS-DR10` |
| `recent_epoch_year` | `2019` |
| `epoch_baseline_yr` | `27.75` |
| `predicted_dss2_offset_arcsec` | `1.788` |
| `dss2_detected_snr` | `40.35` |

## 4. Vetting & Artifact Rubric Summary

- **Artifact Rubric Pass:** `True`
- **Artifact Rubric Notes:** recent(LS-DR10): PASS
- **Track Selection Thresholds:** `abs_gal_b_min_deg=15.0`, `astrometric_excess_noise_max=1.0`, `astrometric_excess_noise_sig_max=2.0`, `astrometric_matched_transits_min=12`, `astrometric_params_solved=[31, 95]`, `default_top_eval_cap=150`, `default_vetted_cutout_cap=20`, `duplicated_source=False`, `gaia_neighbor_reject_arcsec=4.0`, `gaia_zp_offset_mas=0.03`, `ipd_frac_multi_peak_max=2`, `ipd_gof_harmonic_amplitude_max=0.1`, `max_per_parallax_shell=1000`, `parallax_min_mas=0.1`, `parallax_over_error_min=10.0`, `phot_g_mean_mag_max=19.0`, `riello_bp_rp_excess_guard=True`, `ruwe_max=1.4`, `simbad_cone_arcsec=15.0`, `simbad_direct_reject_arcsec=5.0`, `simbad_high_pm_epoch_match_arcsec=3.0`, `v_gal_escape_tier_min_km_s=500.0`, `v_tan_low1sig_min_km_s=400.0`, `v_tan_min_km_s=450.0`, `v_tan_zp_min_km_s_if_plx_lt_0.5=400.0`, `visibility_periods_used_min=12`, `vizier_hvs_cone_arcsec=10.0`
- **Track Funnel Summary:** 5 selection steps; final_vetted_count=`20`, known_recovered_count=`23`

## 5. Visual Verification Artifacts

- **Cutout PNG (workspace-relative):** `track_hypervelocity/cutouts/HVS_GaiaDR3_645138348813857280.png`
- **Cutout PNG (dossier-relative):** `../../../track_hypervelocity/cutouts/HVS_GaiaDR3_645138348813857280.png`
- **Cutout PNG (absolute):** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/track_hypervelocity/cutouts/HVS_GaiaDR3_645138348813857280.png` (exists=True)
- **Light-Curve PNG:** `N/A`

## 6. Target Portal & Pre-Filled Submission Payload

- **Primary Target Portal:** `GAIA_SIMBAD_FOLLOWUP_DOSSIER` — **Gaia / SIMBAD Follow-Up Spectroscopy Dossier**
- **Portal URL:** https://simbad.cds.unistra.fr/simbad/
- **Secondary Portals:** None

### Pre-Filled Form Fields (`portal_form_fields`)

```json
{
  "reference_url": "https://simbad.cds.unistra.fr/simbad/",
  "candidate_id": "HVS_GaiaDR3_645138348813857280",
  "gaia_dr3_source_id": 645138348813857280,
  "ra_j2016_deg": 144.76046129,
  "dec_j2016_deg": 25.83942441,
  "ra_j2000_deg": 144.76041411,
  "dec_j2000_deg": 25.83974248,
  "ra_j2000_hms": "09:39:02.499",
  "dec_j2000_dms": "+25:50:23.07",
  "parallax_mas": 0.52627,
  "parallax_error_mas": 0.03589,
  "parallax_over_error": 14.66,
  "pmra_mas_yr": 9.554,
  "pmdec_mas_yr": -71.5643,
  "v_tan_km_s": 650.35,
  "v_tan_low1sig_km_s": 608.83,
  "v_tan_zp_km_s": 615.27,
  "v_gal_min_km_s": 427.87,
  "velocity_tier": "HIGH_VTAN_HALO_TIER",
  "ruwe": 1.0359,
  "phot_g_mean_mag": 15.2236,
  "bp_rp": 0.6433,
  "simbad_status": "NOT_IN_SIMBAD",
  "followup_notes": "Uncatalogued high-tangential-velocity star HVS_GaiaDR3_645138348813857280; recommended for radial-velocity and spectroscopic abundance follow-up."
}
```

### Step-by-Step Submission Instructions

1. No citizen-science portal ingestion applies to non-WD hypervelocity stars; retain this local follow-up spectroscopy dossier for telescope/proposal submission.
2. Verify SIMBAD status at https://simbad.cds.unistra.fr/simbad/ using both J2016.0 and J2000.0 coordinates.
3. Use the Gaia DR3 astrometry (v_tan, v_tan_low1sig, v_tan_zp, v_gal_min, RUWE) and multi-epoch DSS2 vs LS-DR10/PS1 PNGs to propose spectroscopic radial-velocity confirmation.
