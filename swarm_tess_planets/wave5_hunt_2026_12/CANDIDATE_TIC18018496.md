# TIC 18018496 (TYC 3013-2379-1) — a small-planet candidate around a K0 dwarf, from two sectors

> **Update 2026-12-13 (online check):** **Already published as a candidate.** ExoMiner++ (arXiv 2502.09790) lists it in Table 16 (6.25 d, score 0.91). This is not a first detection. The "no paper or catalogue" statement below predates this check; see the "Online check" section of [HUNT_RESULTS.md](HUNT_RESULTS.md).


**Status (2026-12-13): planet *candidate*, the weakest of this hunt's five small-planet leads.
Not a discovery.** SPOC detected the signal (a Threshold Crossing Event); it is not a TESS
Object of Interest and I found no paper or catalogue that lists it. It passes every check this
repository has and an independent machine-learning vetter scores it 0.97. But TESS has only
seven transits of it, in two sectors, and the detection is just above this repository's
threshold.

It cannot be reported to ExoFOP as a community TOI: ExoFOP-TESS accepts community candidates
only from papers accepted in the refereed literature (help page read 2026-12-13).

## The signal

| | |
|---|---|
| Star | TYC 3013-2379-1, RA 171.857998, Dec +37.854323 (J2000); T = 10.26, G = 10.74 |
| Host (TIC v8) | Teff 5,458 K, R* 0.810 R☉ (K0 dwarf); 114.6 pc |
| Period | 6.250567 ± 0.000050 d |
| Mid-transit | BTJD 2309.73940 ± 0.00287 (epoch 65 of T0 = 1903.45254) |
| Duration | 2.2–2.3 h (box in the hunter 2.15 h; trapezoid fit 2.33 h, ingress 24% of it) |
| Depth | 464 ppm (hunter, stitched), 486 ± 70 ppm (mean of 7 single transits), 548 ppm (trapezoid fit) |
| Radius | ≈ 1.9–2.1 R⊕ |
| Orbit | a/R* ≈ 17; equilibrium temperature ≈ 940 K (zero albedo) |
| Detection | stitched S/N 8.4 (threshold 8); 7 transits in 2 sectors, 2020 and 2022 |

| Sector | Transits | Depth (ppm) |
|---|---|---|
| S22 (2020) | 4 | 399 ± 96 |
| S48 (2022) | 3 | 584 ± 102 |

All 7 transits: 486 ± 70 ppm (6.9σ), χ² = 5.6 for 6 degrees of freedom against a constant
depth, 5 of 7 seen at more than 2σ on their own
(`candidates/tic18018496_transits.csv`; made with `tools/transit_depth_check.py`).

## Checks passed

| Check | Result |
|---|---|
| In every sector | yes, both |
| Odd vs even transits | 475 ± 108 ppm (3) vs 494 ± 92 ppm (4): 0.1σ. Odd transits 19 min late against even ones: 1.2σ |
| Secondary eclipse at phase 0.5 / anywhere in the orbit | −25 ppm / nothing recurring |
| Duration vs host density | 0.66 of a central transit |
| Transit times | 6 of 7 timed, on a straight line, rms 8 min, χ² = 3.4 for 4 degrees of freedom |
| Raw (SAP) flux, 7 transits | 551 ± 62 ppm |
| Flux-weighted centroid in transit | no shift |
| Pixel-level difference image (7 transits, 2 sectors) | ON-TARGET: 0.20 px (4.2″) from the star, 0.4σ, error 0.31 px, peak 4.0σ |
| Gaia DR3 neighbours within 42″ | two: G = 21.1 at 15″ (too faint even with a total eclipse) and G = 19.5 at 21″ (would need a 97% eclipse) |
| Gaia DR3 astrometry | RUWE 0.94, non_single_star = 0 |
| Catalogues | not a TOI or CTOI (ExoFOP, 2026-12-13); not in the NASA Exoplanet Archive; SIMBAD type "high proper-motion star" |

## Second opinions

| Source | What it says |
|---|---|
| SPOC multi-sector search S14–S50 | TCE at 6.2505 d, 544 ppm, S/N 8.2, 1.95 R⊕, impact parameter 0.50 |
| ExoMiner++ 2.0 (Zenodo 17707413) | 0.97: planet candidate |

## Caveats (why this is only a candidate, and the weakest of the five)

1. **Seven transits, S/N 8.4.** The two weakest (153 ± 193 and 301 ± 193 ppm) are both in S22.
2. **Scattered light in S22.** The hunter warned about the background (BKG_SIG +3.7). Looked
   at transit by transit: one transit (BTJD 1915.95) falls in a scattered-light episode in
   which the background rises by 1% of the star's flux, and it is the weakest one. The other
   six have a quiet background and are what the depth rests on. The raw-to-corrected depth
   ratio is 1.28, higher than for the other leads.
3. **Gaia has too few radial-velocity visits (7) for its variability test**, so a stellar
   companion in a wide orbit is less well excluded than for the other small-planet leads.
4. **No ground-based observation yet**, and at 0.5 mmag the transit needs a 1 m class
   telescope or exceptional small-telescope photometry.
5. **A companion within about 1″ is not excluded.** Chance alignment is unlikely: Gaia lists
   18 stars bright enough to matter within 5′ (0.001 expected within 2″).

## What would settle it

* **More TESS data.** Two more sectors would double the transit count.
* **Radial velocities** (a 4 M⊕ planet gives a semi-amplitude of about 1.5 m/s) and
  **high-resolution imaging**.

Predicted mid-transit times (UTC at Earth, ± 25 min): 2026-12-16 16:13, 12-22 22:13,
12-29 04:13, 2027-01-04 10:13, 01-10 16:13, 01-16 22:14, 01-23 04:14, 01-29 10:14.

## Reproduce

    python tools/transit_depth_check.py 18018496 6.250567 1903.45254 2.15 --csv out.csv
    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --all-tables \
        --max-candidates 4000 --only-tics <file with the TIC number>

The hunter's row for this star is in `final_stage/vetted_multisector_tce_planets.csv`; its plots
are `candidates/tic_18018496_ms_ctoi_4panel.png` and `candidates/tic_18018496_s48_tpf.png`.
