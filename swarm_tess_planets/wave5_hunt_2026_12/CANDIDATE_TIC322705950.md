# TIC 322705950 (PM J18367+2523) — a sub-Neptune candidate around an early M dwarf, in a crowded field

> **Update 2026-12-13 (online check):** **Scored before, not published.** The ExoMiner++ catalogues score it (0.13–0.26 on 2-min data; 0.57 in the ExoMiner++ 2.0 FFI catalogue). No paper names it. The "no paper or catalogue" statement below predates this check; see the "Online check" section of [HUNT_RESULTS.md](HUNT_RESULTS.md).


**Status (2026-12-13): planet *candidate*. Not a discovery.** SPOC detected the signal (a
Threshold Crossing Event); it is not a TESS Object of Interest and I found no paper or
catalogue that lists it. It passes every check this repository has and two independent
classifiers agree. Its weak point is the field: brighter-than-needed neighbours lie 6″ and
10″ away, and TESS alone cannot say the dip is on this star rather than on one of them.

**This note replaces the one written earlier the same day**, which described a 1,750 ppm
V-shaped dip of varying depth. That was the detrending flaw of VETTING_ROADMAP.md section 4.4,
lesson 6. With the fix the transit is flat-bottomed, about 1,000 ppm deep, and the same in
every sector.

It cannot be reported to ExoFOP as a community TOI: ExoFOP-TESS accepts community candidates
only from papers accepted in the refereed literature (help page read 2026-12-13).

## The signal

| | |
|---|---|
| Star | PM J18367+2523, RA 279.191963, Dec +25.398466 (J2000); T = 10.84, G = 11.76; proper motion (−16.8, +94.6) mas/yr |
| Host (TIC v8) | Teff 3,930 K, R* 0.618 R☉ (M0 dwarf); 60.3 pc |
| Period | 10.866540 ± 0.000080 d |
| Mid-transit | BTJD 2878.92898 ± 0.00329 (epoch 44 of T0 = 2400.80124) |
| Duration | 2.8–3.1 h (box in the hunter 2.78 h; trapezoid fit 3.12 h, ingress 29% of it) |
| Depth | 1,063 ppm (hunter, stitched), 1,027 ± 115 ppm (mean of 6 single transits), 1,094 ppm (trapezoid fit) |
| Radius | ≈ 2.1–2.2 R⊕ |
| Detection | stitched S/N 12.4; 8 transits in 4 sectors, 2021–2024 (6 of them measured one by one, below) |

| Sector | Transits | Depth (ppm) |
|---|---|---|
| S40 | 2 | 1,194 ± 185 |
| S54 | 1 of 3 | 976 ± 282 |
| S74 | 2 | 783 ± 203 |
| S80 | 1 | 1,194 ± 321 |

The 6 transits with data on both sides: 1,027 ± 115 ppm (8.9σ), χ² = 2.8 for 5 degrees of
freedom against a constant depth, all 6 seen at more than 2σ on their own
(`candidates/tic322705950_transits.csv`; made with `tools/transit_depth_check.py`).

Two transits of S54 lie at the edge of a gap in the data and can only be compared with the
flux on one side; measured that way they read 267 ± 273 and 1,084 ± 273 ppm. Since the
afternoon of 2026-12-13 the tool does not measure such transits (`VETTING_ROADMAP.md` 4.4,
lesson 15). With them the mean was 928 ± 99 ppm and χ² 9.5 for 7.

## Checks passed

| Check | Result |
|---|---|
| In every sector | yes: all four 2-min sectors (S54 confirms at 3.9σ, just under the hunter's 4σ bar, with the same depth) |
| Odd vs even transits | 1,012 ± 166 ppm (3) vs 1,040 ± 160 ppm (3): 0.1σ; 1.3σ if the two S54 transits at the edge of a gap are counted |
| Secondary eclipse at phase 0.5 / anywhere in the orbit | 139 ppm at 1.8σ / nothing recurring |
| Duration vs host density | 0.83 of a central transit |
| Transit times | 8 of 8 on a straight line, rms 14 min, χ² = 8.3 for 6 degrees of freedom |
| Raw (SAP) flux, 8 transits | 955 ± 71 ppm |
| Background flux | scattered light changes the background during the transits of S40 and S54; the four transits with a quiet background (901, 997, 768, 1,114 ppm) are as deep as the other four (1,173, 1,079, 722, 442 ppm) |
| Flux-weighted centroid in transit | (+0.08 ± 0.08, +0.09 ± 0.10) millipixel: no shift |
| Pixel-level difference image (8 transits, 4 sectors) | ON-TARGET: 0.06 px (1.2″) from the star, error 0.41 px, peak 3.6σ |
| Gaia DR3 astrometry and radial velocities | RUWE 1.20, non_single_star = 0; 31 RV visits, amplitude 6.1 km/s, variability p-value 0.31: no sign of a stellar companion |
| Colour–magnitude position | on the main sequence (+0.11 mag) |
| Catalogues | not a TOI or CTOI (ExoFOP, 2026-12-13); not in the NASA Exoplanet Archive; SIMBAD type "high proper-motion star" |

## Second opinions

| Source | What it says |
|---|---|
| SPOC multi-sector search S14–S86 | TCE at 10.867 d, 1,145 ppm, S/N 11.5, 2.11 R⊕, impact parameter 0.30 |
| ExoMiner++ 2.0 (Zenodo 17707413) | 0.75: planet candidate |
| TESS-ExoClass triage (tev.mit.edu) | Tier 1: passed every test |

## Caveats (why this is only a candidate)

1. **Neighbours inside the same TESS pixel.** Gaia DR3 lists a G = 18.0 star 6.0″ north (it
   would need 34% eclipses to make this dip) and a G = 15.45 star 9.7″ north (3.6% eclipses).
   Twelve of the 32 Gaia sources within 42″ are bright enough to do it. If the 9.7″ star were
   the source, the flux-weighted centroid should move by about 0.44 millipixel in transit, and
   by about 0.27 for the 6.0″ star; the measured shift is (0.08 ± 0.08, 0.09 ± 0.10)
   millipixel, 0.12 in total. That is a 3σ hint against the 9.7″ star and says nothing about
   the 6.0″ one, on a statistic that misleads on confirmed planets. The pixel-level image puts
   the source 1.2″ from the target, with an error of 8.6″ and a peak of only 3.6σ, just over
   the 3.5σ this repository asks before it believes a position.
2. **Crowded aperture.** CROWDSAP is 0.90 and the TIC contamination ratio 0.16: a tenth of the
   light in the aperture is from other stars. The depth is corrected for that, so an error in
   the crowding model changes the radius.
3. **The field is dense** (Galactic latitude +14°): 530 Gaia stars bright enough to matter
   within 5′, so 0.02 are expected by chance within 2″ of the star: ten to twenty times more
   than for HD 224762, TIC 459928783 and TIC 18018496, and the same as for TIC 394278368.
4. **No ground-based observation yet.**

## What would settle it

* **A ground-based transit with seeing-limited resolution** (any telescope that separates
  stars 6″ apart). The dip is 1 mmag over three hours on an 11.8 mag star. Seeing it on the
  target, and not on the stars 6″ and 10″ north, would remove caveat 1; seeing a deep eclipse
  on one of those would end the candidate.
* **High-resolution imaging** and **radial velocities** (a 5 M⊕ planet gives about 2.0 m/s on
  this star).

Predicted mid-transit times (UTC at Earth, ± 18 min): 2026-12-14 21:08, 12-25 17:56,
2027-01-05 14:44, 01-16 11:31, 01-27 08:19, 02-07 05:06, 02-18 01:53, 02-28 22:40.
From December to February the star is too close to the Sun for a whole transit to be observed; it is a morning object from March.

## Reproduce

    python tools/transit_depth_check.py 322705950 10.866540 2400.80124 2.78 --csv out.csv
    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --all-tables \
        --max-candidates 4000 --only-tics <file with the TIC number>

The hunter's row for this star is in `final_stage/vetted_multisector_tce_planets.csv`; its plots
are `candidates/tic_322705950_ms_ctoi_4panel.png` and `candidates/tic_322705950_s40_tpf.png`.
