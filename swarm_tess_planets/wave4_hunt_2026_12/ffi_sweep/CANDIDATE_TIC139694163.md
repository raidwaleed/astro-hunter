# TIC 139694163 — an uncatalogued ultra-short-period transit candidate

**Status: planet *candidate*, not a confirmed planet.** It passes every automated check this
repository has. It has not been followed up from the ground, and its host is a hot star where
a planet of this size would be surprising. Treat it as a candidate worth reporting to ExoFOP as a
community TOI (CTOI) with the caveats below, not as a discovery.

## The signal

| | |
|---|---|
| Star | TYC 8154-2690-1, RA 126.561823, Dec −46.994621 (J2000), T = 10.29, G = 10.59 |
| Host (TIC v8) | Teff 7372 K, R* 1.45 R☉ (early F / late A) |
| Period | 0.691883 d (16.6 h), from SPOC's multi-sector S1–S96 fit |
| Epoch | BTJD 2963.45 |
| Duration | 2.14 h |
| Depth | 334 ppm (crowding-corrected PDCSAP, stitched) |
| Radius | ≈ 2.9 R⊕ (with R* = 1.45 R☉) |
| Stitched SNR | 33.5 over 262 transits |
| Catalogues | not a TOI or cTOI (ExoFOP lists of 2026-12-08); not in the NASA Exoplanet Archive; SIMBAD type `*` |

The same ephemeris recovers the transit in **13 light curves from three independent pipelines
spanning 2019–2025**: SPOC 2-min S61, S62, S88, S89 (SNR 6.6–14.8); TESS-SPOC FFI S8, S9, S34,
S35, S36, S61, S62 (SNR 8.3–17.4); QLP FFI S88, S89 (SNR 7.9–9.7). See
`plots/tic_139694163_ms_ctoi_4panel.png`.

## Checks passed

| Check | Result |
|---|---|
| Odd vs even transits (per-transit Welch t) | 1.6σ (gate: ≥ 4σ); old stitched statistic 3.4σ, 22% |
| Secondary eclipse at phase 0.5 / anywhere in the orbit | +0.3σ / 2.0σ |
| Duration vs host density | 2.14 h vs ≤ 2.25 h for a central transit of a 1.45 R☉ star (ratio 0.95) |
| SAP vs PDCSAP depth | 0.92 |
| Background flux in transit | +0.13σ |
| SPOC flux-weighted centroid (MOM_CENTR) shift | 1.4σ (3.2σ in the S60–S99 run's subset of sectors; gate 4.5σ) |
| TPF difference-image centroid | ON-TARGET in each of S61, S62, S88, S89. S89: 0.04 ± 0.41 px. All four sectors combined: 3.9″ from the star, about 2.8″ error per axis |
| Gaia DR3 | RUWE 0.93, non_single_star = 0 |
| Recovered by two independent sweeps | multi-sector rescue and S60–S99 single-sector rescue |

## Caveats (why this is only a candidate)

1. **Faint neighbours inside the centroid error.** Two Gaia DR3 sources lie 5.3–5.4″ away:
   G = 17.45 (ΔG = 6.9) and G = 18.09 (ΔG = 7.5). Either could produce 334 ppm with a 13–24% deep
   eclipse, and TESS centroids (≈ 3″ per axis here) cannot exclude them. The two brighter
   neighbours (G = 13.8 at 16″, G = 15.2 at 17″) are excluded at about 6σ. Seeing-limited
   photometry at better than ~2″ resolution would settle this.
2. **The host is crowded.** CROWDSAP is 0.83, so 17% of the aperture flux is from other stars;
   the depth is corrected for that, but an error in the crowding model changes the radius.
3. **Physically unusual.** For a 1.45 R☉, ~1.6 M☉ host, a/R* ≈ 2.65 and the planet's equilibrium
   temperature would be ≈ 3200 K. A 2.9 R⊕ planet that hot should be losing any gas envelope
   quickly; very few known planets resemble it. That raises the prior odds of a false positive.
4. **Per-sector depths vary** (200–441 ppm in the 2-min sectors; ratio 2.2, under the 2.5 limit),
   more than their error bars suggest. That could be noise or crowding differences between
   apertures, or a sign of a blend.
5. **Radial velocities will be hard.** Hot F/A stars usually rotate fast, so mass measurement
   may not be possible.

## Reproduce

    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --max-candidates 400 --refresh-catalog
    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --single-sector-range 60-99 --max-candidates 600 --refresh-catalog

Outputs of the 2026-12-08 run are in `multisector/`, `s60_s99/` and `s100_s109/` here.
