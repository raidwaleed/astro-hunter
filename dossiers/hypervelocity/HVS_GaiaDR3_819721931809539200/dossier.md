# Candidate Dossier: `HVS_GaiaDR3_819721931809539200`

- **Track:** `hypervelocity` (Track 3 — Hypervelocity 'Runaway' Stars)
- **Vetting Status:** `VETTED_SUBMISSION_READY`
- **Novelty Status:** `NOVEL_CANDIDATE`
- **Generated (UTC):** `2026-12-08T11:41:29Z`

## 1. Exact ICRS Coordinates

| Reference Frame / Epoch | RA (deg) | Dec (deg) | RA (HMS) | Dec (DMS) |
| :--- | ---: | ---: | :--- | :--- |
| Primary (`J2016.0`) | 146.76412447 | 42.80217338 | `09:47:03.390` | `+42:48:07.82` |
| ICRS J2000.0 | 146.76418120 | 42.80247242 | `09:47:03.403` | `+42:48:08.90` |
| Gaia DR3 J2016.0 | 146.76412447 | 42.80217338 | `—` | `—` |

## 2. Catalog Identifiers & Cross-Match Status

| Field | Value |
| :--- | :--- |
| Primary Catalog ID | `Gaia DR3 819721931809539200` |
| Secondary Catalog IDs | `N/A` |
| SIMBAD Status | `NOT_IN_SIMBAD` |
| SIMBAD Main ID | `N/A` |
| SIMBAD Object Type | `N/A` |
| SIMBAD Separation (arcsec) | `N/A` |

## 3. Quantitative Measurements & Uncertainties

| Metric | Value |
| :--- | :--- |
| `source_id` | `819721931809539200` |
| `parallax_mas` | `0.46539` |
| `parallax_error_mas` | `0.02419` |
| `parallax_over_error` | `19.24` |
| `pmra_mas_yr` | `-9.3656` |
| `pmra_error_mas_yr` | `0.021428` |
| `pmdec_mas_yr` | `-67.283` |
| `pmdec_error_mas_yr` | `0.0200396` |
| `pm_tot_mas_yr` | `67.9317` |
| `ruwe` | `0.9352` |
| `astrometric_params_solved` | `31` |
| `visibility_periods_used` | `22` |
| `astrometric_matched_transits` | `66` |
| `astrometric_excess_noise` | `0` |
| `astrometric_excess_noise_sig` | `0` |
| `ipd_frac_multi_peak` | `0` |
| `ipd_gof_harmonic_amplitude` | `0.0253` |
| `duplicated_source` | `False` |
| `phot_g_mean_mag` | `14.8173` |
| `bp_rp` | `0.6843` |
| `phot_bp_rp_excess_factor` | `1.1971` |
| `abs_mag_g` | `3.1563` |
| `is_wd_locus` | `False` |
| `galactic_l_deg` | `177.746` |
| `galactic_b_deg` | `49.6982` |
| `v_tan_km_s` | `691.96` |
| `v_tan_low1sig_km_s` | `657.77` |
| `v_tan_zp_km_s` | `650.05` |
| `v_gal_min_km_s` | `446.05` |
| `v_gal_vrad_at_min_km_s` | `0` |
| `velocity_tier` | `HIGH_VTAN_HALO_TIER` |
| `dss2_epoch_year` | `1991.25` |
| `dss2_epoch_source` | `FALLBACK:1991.25` |
| `recent_epoch_survey` | `PS1` |
| `recent_epoch_year` | `2012.4` |
| `epoch_baseline_yr` | `21.154` |
| `predicted_dss2_offset_arcsec` | `1.683` |
| `dss2_detected_snr` | `72.27` |

## 4. Vetting & Artifact Rubric Summary

- **Artifact Rubric Pass:** `True`
- **Artifact Rubric Notes:** recent(PS1): PASS
- **Track Selection Thresholds:** `abs_gal_b_min_deg=15.0`, `astrometric_excess_noise_max=1.0`, `astrometric_excess_noise_sig_max=2.0`, `astrometric_matched_transits_min=12`, `astrometric_params_solved=[31, 95]`, `default_top_eval_cap=150`, `default_vetted_cutout_cap=20`, `duplicated_source=False`, `gaia_neighbor_reject_arcsec=4.0`, `gaia_zp_offset_mas=0.03`, `ipd_frac_multi_peak_max=2`, `ipd_gof_harmonic_amplitude_max=0.1`, `max_per_parallax_shell=1000`, `parallax_min_mas=0.1`, `parallax_over_error_min=10.0`, `phot_g_mean_mag_max=19.0`, `riello_bp_rp_excess_guard=True`, `ruwe_max=1.4`, `simbad_cone_arcsec=15.0`, `simbad_direct_reject_arcsec=5.0`, `simbad_high_pm_epoch_match_arcsec=3.0`, `v_gal_escape_tier_min_km_s=500.0`, `v_tan_low1sig_min_km_s=400.0`, `v_tan_min_km_s=450.0`, `v_tan_zp_min_km_s_if_plx_lt_0.5=400.0`, `visibility_periods_used_min=12`, `vizier_hvs_cone_arcsec=10.0`
- **Track Funnel Summary:** 5 selection steps; final_vetted_count=`20`, known_recovered_count=`23`

## 5. Visual Verification Artifacts

- **Cutout PNG (workspace-relative):** `track_hypervelocity/cutouts/HVS_GaiaDR3_819721931809539200.png`
- **Cutout PNG (dossier-relative):** `../../../track_hypervelocity/cutouts/HVS_GaiaDR3_819721931809539200.png`
- **Cutout PNG (absolute):** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/track_hypervelocity/cutouts/HVS_GaiaDR3_819721931809539200.png` (exists=True)
- **Light-Curve PNG:** `N/A`

## 6. Target Portal & Pre-Filled Submission Payload

- **Primary Target Portal:** `GAIA_SIMBAD_FOLLOWUP_DOSSIER` — **Gaia / SIMBAD Follow-Up Spectroscopy Dossier**
- **Portal URL:** https://simbad.cds.unistra.fr/simbad/
- **Secondary Portals:** None

### Pre-Filled Form Fields (`portal_form_fields`)

```json
{
  "reference_url": "https://simbad.cds.unistra.fr/simbad/",
  "candidate_id": "HVS_GaiaDR3_819721931809539200",
  "gaia_dr3_source_id": 819721931809539200,
  "ra_j2016_deg": 146.76412447,
  "dec_j2016_deg": 42.80217338,
  "ra_j2000_deg": 146.7641812,
  "dec_j2000_deg": 42.80247242,
  "ra_j2000_hms": "09:47:03.403",
  "dec_j2000_dms": "+42:48:08.90",
  "parallax_mas": 0.46539,
  "parallax_error_mas": 0.02419,
  "parallax_over_error": 19.24,
  "pmra_mas_yr": -9.3656,
  "pmdec_mas_yr": -67.283,
  "v_tan_km_s": 691.96,
  "v_tan_low1sig_km_s": 657.77,
  "v_tan_zp_km_s": 650.05,
  "v_gal_min_km_s": 446.05,
  "velocity_tier": "HIGH_VTAN_HALO_TIER",
  "ruwe": 0.9352,
  "phot_g_mean_mag": 14.8173,
  "bp_rp": 0.6843,
  "simbad_status": "NOT_IN_SIMBAD",
  "followup_notes": "Uncatalogued high-tangential-velocity star HVS_GaiaDR3_819721931809539200; recommended for radial-velocity and spectroscopic abundance follow-up."
}
```

### Step-by-Step Submission Instructions

1. No citizen-science portal ingestion applies to non-WD hypervelocity stars; retain this local follow-up spectroscopy dossier for telescope/proposal submission.
2. Verify SIMBAD status at https://simbad.cds.unistra.fr/simbad/ using both J2016.0 and J2000.0 coordinates.
3. Use the Gaia DR3 astrometry (v_tan, v_tan_low1sig, v_tan_zp, v_gal_min, RUWE) and multi-epoch DSS2 vs LS-DR10/PS1 PNGs to propose spectroscopic radial-velocity confirmation.
