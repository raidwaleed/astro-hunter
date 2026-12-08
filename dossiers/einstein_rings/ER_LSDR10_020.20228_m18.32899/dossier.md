# Candidate Dossier: `ER_LSDR10_020.20228_m18.32899`

- **Track:** `einstein_rings` (Track 2 — Einstein Rings / Strong Gravitational Lenses)
- **Vetting Status:** `VETTED_SUBMISSION_READY`
- **Novelty Status:** `NOVEL_CANDIDATE`
- **Generated (UTC):** `2026-12-08T11:41:29Z`

## 1. Exact ICRS Coordinates

| Reference Frame / Epoch | RA (deg) | Dec (deg) | RA (HMS) | Dec (DMS) |
| :--- | ---: | ---: | :--- | :--- |
| Primary (`J2000.0`) | 20.20228023 | -18.32898702 | `01:20:48.547` | `-18:19:44.35` |
| ICRS J2000.0 | 20.20228023 | -18.32898702 | `01:20:48.547` | `-18:19:44.35` |

## 2. Catalog Identifiers & Cross-Match Status

| Field | Value |
| :--- | :--- |
| Primary Catalog ID | `DR10_227026_10699` |
| Secondary Catalog IDs | `brickid=227026;objid=10699` |
| SIMBAD Status | `NOT_IN_SIMBAD` |
| SIMBAD Main ID | `N/A` |
| SIMBAD Object Type | `N/A` |
| SIMBAD Separation (arcsec) | `N/A` |

## 3. Quantitative Measurements & Uncertainties

| Metric | Value |
| :--- | :--- |
| `ls_id` | `DR10_227026_10699` |
| `brickid` | `227026` |
| `objid` | `10699` |
| `morph_type` | `SER` |
| `sersic` | `4.401` |
| `shape_r_arcsec` | `2.003` |
| `ellipticity` | `0.3496` |
| `maskbits` | `0` |
| `ebv` | `0.0243` |
| `dered_mag_g` | `20.288` |
| `dered_mag_r` | `18.895` |
| `dered_mag_z` | `18.066` |
| `g_minus_r` | `1.393` |
| `r_minus_z` | `0.829` |
| `rchisq_g` | `1.541` |
| `rchisq_r` | `1.559` |
| `rchisq_z` | `1.513` |
| `rchisq_g_z_ratio` | `1.018` |
| `selection_channel` | `SUBQUERY_B_COMPANION` |
| `companion_sep_arcsec` | `3.369` |
| `companion_g_mag` | `22.577` |
| `companion_g_minus_r` | `0.403` |
| `residual_mode` | `ls_dr10_resid` |
| `core_resid_z_snr` | `1.731` |
| `arc_peak_snr` | `10.428` |
| `ring_az_coverage` | `0.75` |
| `arc_clump_contrast` | `0.625` |
| `delta_gr_color` | `2.878` |
| `tangential_alignment` | `0.715` |

## 4. Vetting & Artifact Rubric Summary

- **Artifact Rubric Pass:** `True`
- **Artifact Rubric Notes:** PASS
- **Track Selection Thresholds:** `allowed_maskbits=[0, 4096]`, `allowed_morph_types=['DEV', 'SER(sersic>=3.0)']`, `dec_max_deg=32.0`, `dec_min_deg=-65.0`, `dered_mag_r_max=20.5`, `dered_mag_r_min=16.5`, `gaia_foreground_star_arcsec=5.0`, `known_lens_match_arcsec=10.0`, `max_abs_core_resid_z_snr=5.0`, `max_ebv=0.15`, `max_ellipticity=0.45`, `max_rchisq_z=2.0`, `min_abs_galactic_b_deg=20.0`, `min_arc_clump_contrast=0.3`, `min_arc_peak_snr=5.0`, `min_arc_to_etg_g_ratio=0.25`, `min_core_mean_g_snr=-4.5`, `min_delta_gr_color=0.35`, `min_delta_gr_total=0.3`, `min_g_minus_r=1.1`, `min_nobs_grz=2`, `min_r_minus_z=0.55`, `min_ring_az_coverage=0.25`, `min_sci_diff_arc_peak_snr=4.0`, `min_tangential_alignment=0.55`, `min_unsmoothed_arc_peak_snr=3.0`, `sector_peak_snr_threshold=2.5`, `shape_r_max_arcsec=3.5`, `shape_r_min_arcsec=0.6`, `subquery_a_min_rchisq_g=1.8`, `subquery_a_min_rchisq_g_z_ratio=1.25`, `subquery_b_g_max=23.8`, `subquery_b_g_min=19.5`, `subquery_b_max_g_minus_r=0.7`, `subquery_b_sep_max_arcsec=4.5`, `subquery_b_sep_min_arcsec=1.0`
- **Track Funnel Summary:** 4 selection steps; final_vetted_count=`12`, known_recovered_count=`1`

## 5. Visual Verification Artifacts

- **Cutout PNG (workspace-relative):** `track_einstein_rings/cutouts/ER_LSDR10_020.20228_m18.32899.png`
- **Cutout PNG (dossier-relative):** `../../../track_einstein_rings/cutouts/ER_LSDR10_020.20228_m18.32899.png`
- **Cutout PNG (absolute):** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/track_einstein_rings/cutouts/ER_LSDR10_020.20228_m18.32899.png` (exists=True)
- **Light-Curve PNG:** `N/A`

## 6. Target Portal & Pre-Filled Submission Payload

- **Primary Target Portal:** `SPACE_WARPS` — **Space Warps**
- **Portal URL:** https://www.zooniverse.org/projects/aprajita/space-warps-esa-euclid
- **Secondary Portals:** None

### Pre-Filled Form Fields (`portal_form_fields`)

```json
{
  "project_url": "https://www.zooniverse.org/projects/aprajita/space-warps-esa-euclid",
  "legacy_url": "https://www.zooniverse.org/projects/aprajita/space-warps-hsc",
  "candidate_id": "ER_LSDR10_020.20228_m18.32899",
  "ls_dr10_id": "DR10_227026_10699",
  "brickid": 227026,
  "objid": 10699,
  "ra_j2000_deg": 20.20228023,
  "dec_j2000_deg": -18.32898702,
  "ra_j2000_hms": "01:20:48.547",
  "dec_j2000_dms": "-18:19:44.35",
  "dered_mag_g": 20.288,
  "dered_mag_r": 18.895,
  "dered_mag_z": 18.066,
  "sersic": 4.401,
  "ellipticity": 0.3496,
  "arc_peak_snr": 10.428,
  "ring_az_coverage": 0.75,
  "arc_clump_contrast": 0.625,
  "delta_gr_color": 2.878,
  "tangential_alignment": 0.715,
  "simbad_status": "NOT_IN_SIMBAD",
  "recommended_talk_tags": [
    "#einstein-ring",
    "#strong-lens",
    "#ls-dr10"
  ],
  "notes": "Strong-lensing Einstein ring candidate ER_LSDR10_020.20228_m18.32899 in LS-DR10."
}
```

### Step-by-Step Submission Instructions

1. Sign in to Zooniverse via OAuth (https://www.zooniverse.org/users/sign_in) and open Space Warps (https://www.zooniverse.org/projects/aprajita/space-warps-esa-euclid).
2. Submit or annotate the candidate on the Space Warps Talk board with tags #einstein-ring #strong-lens.
3. Provide Legacy Survey DR10 coordinates, deflector photometry/Sersic index, residual arc S/N, azimuthal coverage, tangential alignment, and attach the 4-panel LS-DR10 + Tractor residual PNG.
