# TIC 459928783 (TYC 4636-449-1) — a sub-Neptune candidate around a K dwarf near the north celestial pole

> **Update 2026-12-13 (online check):** **Already published as a candidate.** ExoMiner++ (arXiv 2502.09790) lists it in Table 16 (11.07 d, score 0.94). The star is a known rotating spotted variable (VSX ROT; Gaia DR3 SOLAR_LIKE). The "no paper or catalogue" statement below predates this check; see the "Online check" section of [HUNT_RESULTS.md](HUNT_RESULTS.md).


**Status (2026-12-13): planet *candidate*. Not a discovery.** SPOC detected the signal (a
Threshold Crossing Event); it is not a TESS Object of Interest, and I found no paper or
catalogue that lists it. It passes every check this repository has, an independent
machine-learning vetter agrees, and the dip is present in all 11 sectors TESS has of the star.
Of this hunt's leads it is the one a ground-based observer could test: the transit is 1 mmag
deep, lasts three hours, and the star never sets for northern observers.

It cannot be reported to ExoFOP as a community TOI: ExoFOP-TESS accepts community candidates
only from papers accepted in the refereed literature (help page read 2026-12-13).

## The signal

| | |
|---|---|
| Star | TYC 4636-449-1, RA 160.114619, Dec +84.787989 (J2000); T = 10.84, G = 11.42 |
| Host (TIC v8) | Teff 4,948 K, R* 0.744 R☉ (K dwarf); 114.0 pc |
| Period | 11.066765 ± 0.000055 d |
| Mid-transit | BTJD 2522.34545 ± 0.00331 (epoch 75 of T0 = 1692.33807) |
| Duration | 2.6–3.0 h (box in the hunter 2.64 h; trapezoid fit 3.04 h, ingress 26% of it) |
| Depth | 1,036 ppm (hunter, stitched, 5 confirming sectors), 846 ± 66 ppm (mean of 20 single transits), 1,045 ppm (trapezoid fit) |
| Radius | ≈ 2.4–2.6 R⊕ (SPOC's own fit: 2.96 R⊕ at impact parameter 0.86) |
| Detection | stitched S/N 17.0; 20 transits in 11 sectors, 2019–2024 |

Per sector (`candidates/tic459928783_transits.csv`, made with `tools/transit_depth_check.py`):

| Sector | Transits | Depth (ppm) | | Sector | Transits | Depth (ppm) |
|---|---|---|---|---|---|---|
| S14 | 2 | 502 ± 361 | | S59 | 2 | 759 ± 208 |
| S20 | 2 | 1,365 ± 665 | | S60 | 1 | 803 ± 224 |
| S26 | 2 | 1,118 ± 243 | | S73 | 2 | 831 ± 195 |
| S40 | 2 | 892 ± 159 | | S74 | 1 | 715 ± 213 |
| S47 | 2 | 894 ± 173 | | S79 | 2 | 877 ± 255 |
| S53 | 2 | 805 ± 205 | | | | |

All 20 transits: 846 ± 66 ppm (12.8σ), χ² = 17.0 for 19 degrees of freedom against a constant
depth, 16 seen at more than 2σ on their own, none more than 3σ shallower than the mean.

## Checks passed

| Check | Result |
|---|---|
| In every sector, not only the ones that found it | yes (table above). The hunter's two-sector rule counted five sectors; the others hold the same depth below its 4σ bar |
| Odd vs even transits | 872 ± 86 ppm (11) vs 808 ± 103 ppm (9): 0.5σ. Odd transits 13 min late against even ones: 1.0σ |
| Secondary eclipse at phase 0.5 | −6 ppm |
| Duration vs host density | 0.70 of a central transit |
| Raw (SAP) flux, 8 transits in the 2-min sectors | 913 ± 70 ppm |
| Background flux | scattered light changes the background during the transits of S14 and S26; the four transits with a quiet background (755, 761, 1,190, 773 ppm) are as deep as the other four (1,228, 565, 1,145, 777 ppm) |
| Flux-weighted centroid in transit | no shift against a local baseline (the hunter's median-based statistic reads 4.0σ, under its 4.5σ warning level) |
| Pixel-level difference image (8 transits, 4 sectors) | ON-TARGET: 0.31 px (6.4″) from the star, 0.4σ, error 0.39 px, peak 4.7σ |
| Gaia DR3 neighbours within 42″ | four. Only one is bright enough to matter: G = 17.7 at 39.9″ (1.9 px), which would need eclipses of at least 17% and is where the pixel test does not put the source |
| Gaia DR3 astrometry and radial velocities | RUWE 1.12, non_single_star = 0; 25 RV visits, amplitude 4.8 km/s, variability p-value 0.78: no sign of a stellar companion |
| Colour–magnitude position | on the main sequence (−0.06 mag) |
| Catalogues | not a TOI or CTOI (ExoFOP, 2026-12-13); not in the NASA Exoplanet Archive; SIMBAD type "star" |

## Second opinions

| Source | What it says |
|---|---|
| SPOC multi-sector search S14–S50 | TCE at 11.067 d, 1,189 ppm, S/N 9.4, 2.96 R⊕, impact parameter 0.86 |
| ExoMiner++ 2.0 (Zenodo 17707413) | 0.86: planet candidate |

## Caveats (why this is only a candidate)

1. **No ground-based observation yet.** Everything above is TESS data.
2. **Transit times scatter more than their errors.** A straight-line ephemeris leaves an rms
   of 21 minutes (χ² = 67 for 13 degrees of freedom). Single transits are detected at only 4–5σ
   each, so their mid-times are poorly measured, and one of them sits next to an artefact (next
   point). I do not read this as transit-timing variations. It does mean the predicted times
   below are less certain than their formal ± 15 min: allow ± 45 min.
3. **An artefact near one transit.** In S20 the PDCSAP flux drops by 3,478 ppm at BTJD 1847.86,
   0.58 d after a transit. The raw SAP flux shows nothing there, and the cadences are flagged
   for a momentum dump: it is a correction artefact, not an event on the star. The hunter's
   "lone event" scan sees it (S/N 6.9, in 2 of 10 orbits, not recurring) and passes it.
4. **High impact parameter.** SPOC's fit gives 0.86. A grazing geometry makes the radius
   uncertain (2.4 to 3.0 R⊕).
5. **A companion within about 1″ is not excluded** by any of this. Gaia sees 50 stars bright
   enough to matter within 5′, so 0.002 are expected by chance within 2″.

## What would settle it

* **A ground-based transit.** 1 mmag over three hours on an 11.4 mag star is hard but within
  reach of a well-guided telescope of 0.4 m or more, and at Dec +85° the star is observable
  all night from northern sites. Seeing the dip on the target, on time, would rule out the
  39.9″ neighbour and tighten the ephemeris.
* **High-resolution imaging** for a close companion, and **radial velocities** (a 7 M⊕ planet
  gives a semi-amplitude of about 2.3 m/s; an eclipsing companion would give kilometres per second).

Predicted mid-transit times (UTC at Earth; allow ± 45 min): 2026-12-18 03:00, 12-29 04:36,
2027-01-09 06:13, 01-20 07:49, 01-31 09:25, 02-11 11:02, 02-22 12:38, 03-05 14:15.

## Reproduce

    python tools/transit_depth_check.py 459928783 11.066765 1692.33807 2.64 --csv out.csv
    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --all-tables \
        --max-candidates 4000 --only-tics <file with the TIC number>

The hunter's row for this star is in `final_stage/vetted_multisector_tce_planets.csv`; its plots
are `candidates/tic_459928783_ms_ctoi_4panel.png` and `candidates/tic_459928783_s20_tpf.png`.
