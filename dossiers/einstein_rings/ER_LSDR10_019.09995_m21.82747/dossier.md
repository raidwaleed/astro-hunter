# Candidate Dossier: `ER_LSDR10_019.09995_m21.82747`

- **Track:** `einstein_rings` (Track 2 — Einstein Rings / Strong Gravitational Lenses)
- **Vetting Status:** `VETTED_SUBMISSION_READY`
- **Novelty Status:** `NOVEL_CANDIDATE`
- **Generated (UTC):** `2026-12-08T11:41:29Z`

## 1. Exact ICRS Coordinates

| Reference Frame / Epoch | RA (deg) | Dec (deg) | RA (HMS) | Dec (DMS) |
| :--- | ---: | ---: | :--- | :--- |
| Primary (`J2000.0`) | 19.09995084 | -21.82747197 | `01:16:23.988` | `-21:49:38.90` |
| ICRS J2000.0 | 19.09995084 | -21.82747197 | `01:16:23.988` | `-21:49:38.90` |

## 2. Catalog Identifiers & Cross-Match Status

| Field | Value |
| :--- | :--- |
| Primary Catalog ID | `10995334447629419` |
| Secondary Catalog IDs | `brickid=208063;objid=1131` |
| SIMBAD Status | `NOT_IN_SIMBAD` |
| SIMBAD Main ID | `N/A` |
| SIMBAD Object Type | `N/A` |
| SIMBAD Separation (arcsec) | `N/A` |

## 3. Quantitative Measurements & Uncertainties

| Metric | Value |
| :--- | :--- |
| `ls_id` | `10995334447629419` |
| `brickid` | `208063` |
| `objid` | `1131` |
| `morph_type` | `SER` |
| `sersic` | `3.297` |
| `shape_r_arcsec` | `1.951` |
| `ellipticity` | `0.2901` |
| `maskbits` | `0` |
| `ebv` | `0.0165` |
| `dered_mag_g` | `19.998` |
| `dered_mag_r` | `18.834` |
| `dered_mag_z` | `18.072` |
| `g_minus_r` | `1.164` |
| `r_minus_z` | `0.762` |
| `rchisq_g` | `1.429` |
| `rchisq_r` | `1.714` |
| `rchisq_z` | `1.621` |
| `rchisq_g_z_ratio` | `0.881` |
| `selection_channel` | `SUBQUERY_B_COMPANION` |
| `companion_sep_arcsec` | `2.125` |
| `companion_g_mag` | `23.105` |
| `companion_g_minus_r` | `0.406` |
| `residual_mode` | `ls_dr10_resid` |
| `core_resid_z_snr` | `1.984` |
| `arc_peak_snr` | `10.354` |
| `ring_az_coverage` | `1` |
| `arc_clump_contrast` | `0.396` |
| `delta_gr_color` | `1.214` |
| `tangential_alignment` | `0.728` |

## 4. Vetting & Artifact Rubric Summary

- **Artifact Rubric Pass:** `True`
- **Artifact Rubric Notes:** PASS
- **Track Selection Thresholds:** `allowed_maskbits=[0, 4096]`, `allowed_morph_types=['DEV', 'SER(sersic>=3.0)']`, `dec_max_deg=32.0`, `dec_min_deg=-65.0`, `dered_mag_r_max=20.5`, `dered_mag_r_min=16.5`, `gaia_foreground_star_arcsec=5.0`, `known_lens_match_arcsec=10.0`, `max_abs_core_resid_z_snr=5.0`, `max_ebv=0.15`, `max_ellipticity=0.45`, `max_rchisq_z=2.0`, `min_abs_galactic_b_deg=20.0`, `min_arc_clump_contrast=0.3`, `min_arc_peak_snr=5.0`, `min_arc_to_etg_g_ratio=0.25`, `min_core_mean_g_snr=-4.5`, `min_delta_gr_color=0.35`, `min_delta_gr_total=0.3`, `min_g_minus_r=1.1`, `min_nobs_grz=2`, `min_r_minus_z=0.55`, `min_ring_az_coverage=0.25`, `min_sci_diff_arc_peak_snr=4.0`, `min_tangential_alignment=0.55`, `min_unsmoothed_arc_peak_snr=3.0`, `sector_peak_snr_threshold=2.5`, `shape_r_max_arcsec=3.5`, `shape_r_min_arcsec=0.6`, `subquery_a_min_rchisq_g=1.8`, `subquery_a_min_rchisq_g_z_ratio=1.25`, `subquery_b_g_max=23.8`, `subquery_b_g_min=19.5`, `subquery_b_max_g_minus_r=0.7`, `subquery_b_sep_max_arcsec=4.5`, `subquery_b_sep_min_arcsec=1.0`
- **Track Funnel Summary:** 4 selection steps; final_vetted_count=`12`, known_recovered_count=`1`

## 5. Visual Verification Artifacts

- **Cutout PNG (workspace-relative):** `track_einstein_rings/cutouts/ER_LSDR10_019.09995_m21.82747.png`
- **Cutout PNG (dossier-relative):** `../../../track_einstein_rings/cutouts/ER_LSDR10_019.09995_m21.82747.png`
- **Cutout PNG (absolute):** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/track_einstein_rings/cutouts/ER_LSDR10_019.09995_m21.82747.png` (exists=True)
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
  "candidate_id": "ER_LSDR10_019.09995_m21.82747",
  "ls_dr10_id": "10995334447629419",
  "brickid": 208063,
  "objid": 1131,
  "ra_j2000_deg": 19.09995084,
  "dec_j2000_deg": -21.82747197,
  "ra_j2000_hms": "01:16:23.988",
  "dec_j2000_dms": "-21:49:38.90",
  "dered_mag_g": 19.998,
  "dered_mag_r": 18.834,
  "dered_mag_z": 18.072,
  "sersic": 3.297,
  "ellipticity": 0.2901,
  "arc_peak_snr": 10.354,
  "ring_az_coverage": 1.0,
  "arc_clump_contrast": 0.396,
  "delta_gr_color": 1.214,
  "tangential_alignment": 0.728,
  "simbad_status": "NOT_IN_SIMBAD",
  "recommended_talk_tags": [
    "#einstein-ring",
    "#strong-lens",
    "#ls-dr10"
  ],
  "notes": "Strong-lensing Einstein ring candidate ER_LSDR10_019.09995_m21.82747 in LS-DR10."
}
```

### Step-by-Step Submission Instructions

1. Sign in to Zooniverse via OAuth (https://www.zooniverse.org/users/sign_in) and open Space Warps (https://www.zooniverse.org/projects/aprajita/space-warps-esa-euclid).
2. Submit or annotate the candidate on the Space Warps Talk board with tags #einstein-ring #strong-lens.
3. Provide Legacy Survey DR10 coordinates, deflector photometry/Sersic index, residual arc S/N, azimuthal coverage, tangential alignment, and attach the 4-panel LS-DR10 + Tractor residual PNG.
