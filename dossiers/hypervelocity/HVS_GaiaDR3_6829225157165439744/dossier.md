# Candidate Dossier: `HVS_GaiaDR3_6829225157165439744`

- **Track:** `hypervelocity` (Track 3 — Hypervelocity 'Runaway' Stars)
- **Vetting Status:** `VETTED_SUBMISSION_READY`
- **Novelty Status:** `NOVEL_CANDIDATE`
- **Generated (UTC):** `2026-12-08T11:41:29Z`

## 1. Exact ICRS Coordinates

| Reference Frame / Epoch | RA (deg) | Dec (deg) | RA (HMS) | Dec (DMS) |
| :--- | ---: | ---: | :--- | :--- |
| Primary (`J2016.0`) | 320.44076358 | -21.51379837 | `21:21:45.783` | `-21:30:49.67` |
| ICRS J2000.0 | 320.44075389 | -21.51334619 | `21:21:45.781` | `-21:30:48.05` |
| Gaia DR3 J2016.0 | 320.44076358 | -21.51379837 | `—` | `—` |

## 2. Catalog Identifiers & Cross-Match Status

| Field | Value |
| :--- | :--- |
| Primary Catalog ID | `Gaia DR3 6829225157165439744` |
| Secondary Catalog IDs | `N/A` |
| SIMBAD Status | `NOT_IN_SIMBAD` |
| SIMBAD Main ID | `N/A` |
| SIMBAD Object Type | `N/A` |
| SIMBAD Separation (arcsec) | `N/A` |

## 3. Quantitative Measurements & Uncertainties

| Metric | Value |
| :--- | :--- |
| `source_id` | `6829225157165439744` |
| `parallax_mas` | `0.7442` |
| `parallax_error_mas` | `0.06912` |
| `parallax_over_error` | `10.77` |
| `pmra_mas_yr` | `2.0296` |
| `pmra_error_mas_yr` | `0.073973` |
| `pmdec_mas_yr` | `-101.74` |
| `pmdec_error_mas_yr` | `0.0669056` |
| `pm_tot_mas_yr` | `101.76` |
| `ruwe` | `1.0391` |
| `astrometric_params_solved` | `31` |
| `visibility_periods_used` | `17` |
| `astrometric_matched_transits` | `48` |
| `astrometric_excess_noise` | `0` |
| `astrometric_excess_noise_sig` | `0` |
| `ipd_frac_multi_peak` | `0` |
| `ipd_gof_harmonic_amplitude` | `0.0155` |
| `duplicated_source` | `False` |
| `phot_g_mean_mag` | `16.7589` |
| `bp_rp` | `0.9697` |
| `phot_bp_rp_excess_factor` | `1.2124` |
| `abs_mag_g` | `6.1174` |
| `is_wd_locus` | `False` |
| `galactic_l_deg` | `27.6887` |
| `galactic_b_deg` | `-42.2368` |
| `v_tan_km_s` | `648.2` |
| `v_tan_low1sig_km_s` | `593.12` |
| `v_tan_zp_km_s` | `623.09` |
| `v_gal_min_km_s` | `419.28` |
| `v_gal_vrad_at_min_km_s` | `-90` |
| `velocity_tier` | `HIGH_VTAN_HALO_TIER` |
| `dss2_epoch_year` | `1991.25` |
| `dss2_epoch_source` | `FALLBACK:1991.25` |
| `recent_epoch_survey` | `PS1` |
| `recent_epoch_year` | `2011.66` |
| `epoch_baseline_yr` | `20.409` |
| `predicted_dss2_offset_arcsec` | `2.517` |
| `dss2_detected_snr` | `40.29` |

## 4. Vetting & Artifact Rubric Summary

- **Artifact Rubric Pass:** `True`
- **Artifact Rubric Notes:** recent(PS1): PASS
- **Track Selection Thresholds:** `abs_gal_b_min_deg=15.0`, `astrometric_excess_noise_max=1.0`, `astrometric_excess_noise_sig_max=2.0`, `astrometric_matched_transits_min=12`, `astrometric_params_solved=[31, 95]`, `default_top_eval_cap=150`, `default_vetted_cutout_cap=20`, `duplicated_source=False`, `gaia_neighbor_reject_arcsec=4.0`, `gaia_zp_offset_mas=0.03`, `ipd_frac_multi_peak_max=2`, `ipd_gof_harmonic_amplitude_max=0.1`, `max_per_parallax_shell=1000`, `parallax_min_mas=0.1`, `parallax_over_error_min=10.0`, `phot_g_mean_mag_max=19.0`, `riello_bp_rp_excess_guard=True`, `ruwe_max=1.4`, `simbad_cone_arcsec=15.0`, `simbad_direct_reject_arcsec=5.0`, `simbad_high_pm_epoch_match_arcsec=3.0`, `v_gal_escape_tier_min_km_s=500.0`, `v_tan_low1sig_min_km_s=400.0`, `v_tan_min_km_s=450.0`, `v_tan_zp_min_km_s_if_plx_lt_0.5=400.0`, `visibility_periods_used_min=12`, `vizier_hvs_cone_arcsec=10.0`
- **Track Funnel Summary:** 5 selection steps; final_vetted_count=`20`, known_recovered_count=`23`

## 5. Visual Verification Artifacts

- **Cutout PNG (workspace-relative):** `track_hypervelocity/cutouts/HVS_GaiaDR3_6829225157165439744.png`
- **Cutout PNG (dossier-relative):** `../../../track_hypervelocity/cutouts/HVS_GaiaDR3_6829225157165439744.png`
- **Cutout PNG (absolute):** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/track_hypervelocity/cutouts/HVS_GaiaDR3_6829225157165439744.png` (exists=True)
- **Light-Curve PNG:** `N/A`

## 6. Target Portal & Pre-Filled Submission Payload

- **Primary Target Portal:** `GAIA_SIMBAD_FOLLOWUP_DOSSIER` — **Gaia / SIMBAD Follow-Up Spectroscopy Dossier**
- **Portal URL:** https://simbad.cds.unistra.fr/simbad/
- **Secondary Portals:** None

### Pre-Filled Form Fields (`portal_form_fields`)

```json
{
  "reference_url": "https://simbad.cds.unistra.fr/simbad/",
  "candidate_id": "HVS_GaiaDR3_6829225157165439744",
  "gaia_dr3_source_id": 6829225157165439744,
  "ra_j2016_deg": 320.44076358,
  "dec_j2016_deg": -21.51379837,
  "ra_j2000_deg": 320.44075389,
  "dec_j2000_deg": -21.51334619,
  "ra_j2000_hms": "21:21:45.781",
  "dec_j2000_dms": "-21:30:48.05",
  "parallax_mas": 0.7442,
  "parallax_error_mas": 0.06912,
  "parallax_over_error": 10.77,
  "pmra_mas_yr": 2.0296,
  "pmdec_mas_yr": -101.7402,
  "v_tan_km_s": 648.2,
  "v_tan_low1sig_km_s": 593.12,
  "v_tan_zp_km_s": 623.09,
  "v_gal_min_km_s": 419.28,
  "velocity_tier": "HIGH_VTAN_HALO_TIER",
  "ruwe": 1.0391,
  "phot_g_mean_mag": 16.7589,
  "bp_rp": 0.9697,
  "simbad_status": "NOT_IN_SIMBAD",
  "followup_notes": "Uncatalogued high-tangential-velocity star HVS_GaiaDR3_6829225157165439744; recommended for radial-velocity and spectroscopic abundance follow-up."
}
```

### Step-by-Step Submission Instructions

1. No citizen-science portal ingestion applies to non-WD hypervelocity stars; retain this local follow-up spectroscopy dossier for telescope/proposal submission.
2. Verify SIMBAD status at https://simbad.cds.unistra.fr/simbad/ using both J2016.0 and J2000.0 coordinates.
3. Use the Gaia DR3 astrometry (v_tan, v_tan_low1sig, v_tan_zp, v_gal_min, RUWE) and multi-epoch DSS2 vs LS-DR10/PS1 PNGs to propose spectroscopic radial-velocity confirmation.
