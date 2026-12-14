# TIC 176218374 (HD 224762) — a small-planet candidate around a bright G dwarf

> **Update 2026-12-13 (online check):** **Already claimed elsewhere.** A Zenodo report posted 2026-12-11 (10.5281/zenodo.25085579, A. Rus) describes this same 6.64 d candidate with the same period fix, and ExoMiner++ (arXiv 2502.09790) lists it in Table 16 at 13.28 d. This is not a first detection. The "no paper or catalogue" statement below predates this check; see the "Online check" section of [HUNT_RESULTS.md](HUNT_RESULTS.md).


**Status (2026-12-13): planet *candidate*, the best lead of this hunt. Not a discovery.**
NASA's SPOC pipeline detected the signal itself (it is a Threshold Crossing Event); nobody has
promoted it to a TESS Object of Interest, and I found no paper, catalogue or web page that
mentions a planet or candidate around this star. It passes every check this repository has. It
has not been observed from the ground, and a 0.3 mmag transit cannot be confirmed with a small
telescope. What it needs is listed under "What would settle it".

It cannot be reported to ExoFOP as a community TOI: ExoFOP-TESS accepts community candidates
only from papers accepted in the refereed literature (ExoFOP "Community TESS Objects of
Interest" help page, read 2026-12-13).

## The signal

| | |
|---|---|
| Star | HD 224762 = BD−09 6301 = LTT 9832 = NLTT 58713 = G 273-198 = TYC 5260-502-1 = Gaia DR3 2440981479419088384 |
| Position | RA 0.102211, Dec −9.093467 (J2000); proper motion (+165.7, −77.7) mas/yr |
| Brightness | T = 9.00, G = 9.47 |
| Host | G8 V (SIMBAD); Teff 5,585 K, R* 1.106 R☉ (TIC v8); 92.9 pc |
| Period | 6.639931 ± 0.000028 d |
| Mid-transit | BTJD 3162.47848 ± 0.00207 (BJD − 2,457,000; epoch 161 of T0 = 2093.44951) |
| Duration | 2.6–2.9 h (box in the hunter 2.59 h; trapezoid fit 2.91 h, ingress 32% of it) |
| Depth | 284 ppm (hunter, stitched box), 306 ± 29 ppm (mean of 15 single transits), 361 ppm (trapezoid fit) |
| Radius | ≈ 2.0–2.3 R⊕ |
| Orbit | a/R* ≈ 13; equilibrium temperature ≈ 1,090 K (zero albedo); transit probability ≈ 8% |
| Detection | stitched S/N 16.6; 16 transits in 5 sectors, 2020–2025 (15 of them measured one by one, below) |

TESS observed the star in five sectors. The dip is in all of them:

| Sector | Data | Transits | Depth (ppm), error from the star's own light curve |
|---|---|---|---|
| S29 (2020) | SPOC 2-min | 2 | 207 ± 88 |
| S42 (2021) | SPOC 2-min | 2 | 337 ± 70 |
| S69 (2023) | TESS-SPOC full-frame | 3 of 4 | 289 ± 62 |
| S70 (2023) | TESS-SPOC full-frame | 4 | 335 ± 54 |
| S92 (2025) | SPOC 2-min | 4 | 311 ± 63 |

The 15 transits with data on both sides: 306 ± 29 ppm (10.5σ), χ² = 9.0 for 14 degrees of
freedom against a constant depth, 12 of 15 seen at more than 2σ on their own, none more than
3σ shallower than the mean (`candidates/tic176218374_transits.csv`; made with
`tools/transit_depth_check.py`).

The sixteenth is the first transit of S69. The sector's data begin just before it, so it can
only be compared with the flux that follows; measured that way it read 626 ± 108 ppm, the
deepest of all. Since the afternoon of 2026-12-13 the tool does not measure such a transit
(`VETTING_ROADMAP.md` 4.4, lesson 15). With it the mean was 328 ± 28 ppm and χ² 17.2 for 15.

## Checks passed

| Check | Result |
|---|---|
| In every sector, not only the ones that found it | yes: there is no examined sector without the dip (table above) |
| Odd vs even transits | 252 ± 46 ppm (6) vs 342 ± 37 ppm (9): 1.5σ; 2.1σ if the first transit of S69 is counted (see above). Odd transits arrive 2.7 min early against even ones: 0.6σ |
| Secondary eclipse at phase 0.5 / anywhere in the orbit | −7 ppm / nothing recurring |
| Duration vs host density | 0.65 of a central transit (impact parameter about 0.7) |
| Raw (SAP) flux, 8 transits in the 2-min sectors | 367 ± 26 ppm: the dip is not made by the PDC systematics correction |
| Background flux in transit (same 8 transits) | changes by −3 ± 8 ppm of the star's flux; no correlation with depth (r = 0.00) |
| Flux-weighted centroid in transit | moves by (−0.08 ± 0.10, −0.12 ± 0.11) millipixel: nothing |
| Pixel-level difference image (4 transits stacked) | ON-TARGET: 0.28 px (5.4″) from the star, 0.4σ, error 0.42 px, peak 6.9σ |
| Gaia DR3 neighbours within 42″ | four, all G ≥ 19.6 (more than 10 mag fainter), nearest 18″: none could make a 300 ppm dip even with a total eclipse |
| Gaia DR3 astrometry and radial velocities | RUWE 0.94, non_single_star = 0; 15 RV visits, amplitude 1.6 km/s, variability p-value 0.09: no sign of a stellar companion |
| Catalogues | not a TOI or CTOI (ExoFOP, 2026-12-13); not in the NASA Exoplanet Archive; SIMBAD type "high proper-motion star", no variability class |

The hunter printed two warnings for this star: background flux (−4.0σ) and flux-weighted
centroid (5.1σ). Both compare medians without removing the local trend, and both fire on a
fifth to a quarter of confirmed planets (VETTING_ROADMAP.md, section 4.1). Measured against a
local baseline around each transit they vanish (rows 5 to 7 above).

## Second opinions

| Source | What it says |
|---|---|
| SPOC multi-sector search S1–S92 | TCE at 6.6400 d, 331 ppm, S/N 9.4, impact parameter 0.32 |
| SPOC multi-sector search S1–S46 | TCE at 13.2801 d, twice the period (S29 and S42 alone hold two transits each) |
| ExoMiner++ 2.0 (Zenodo 17707413) | 0.737 for the 13.28 d TCE. The 6.64 d TCE is from a search later than the scores cover (sectors 1–88), so it has none. `tools/crossmatch_candidates.py` reports this as "alias": supporting, not a verdict |
| Literature and web search by every name above | nothing about a planet or a candidate |

## Caveats (why this is only a candidate)

1. **Too shallow to confirm cheaply.** 0.3 mmag is beyond amateur and most small professional
   telescopes. Confirmation needs precise radial velocities or space photometry (CHEOPS).
2. **A companion bound to the star is not excluded.** A fainter star within about 1″, itself
   eclipsed by something, would dilute to the same dip and move across the sky with HD 224762.
   TESS pixels (21″) and Gaia cannot see it. Against it: RUWE 0.94 and quiet Gaia radial
   velocities. For it: the star is about 0.4 mag brighter than a main-sequence star of its
   colour (M_G ≈ 4.6), which fits a slightly evolved star of 1.1 R☉, as the TIC has it, or an
   unresolved companion.
3. **A background eclipsing binary behind the star is unlikely but not excluded.** Gaia lists
   22 stars bright enough to matter (G < 18.3) within 5′, which makes 0.001 expected within
   2″ of the star, before asking that it be an eclipsing binary with this period. Survey plates
   from 1954, when the star stood 12.5″ from where it is now, show no bright source at its
   present position, but that spot lies inside the star's own blackened image on those plates
   and a faint one would not show.
4. **Odd and even transits differ by 1.5σ, or by 2.1σ with the first transit of S69.** That
   transit has no data before it. The rule that leaves it out was written the same day, after
   an outlier of the same kind on another star, and it happens to help this one: read the
   2.1σ as the cautious figure. More transits will tell.
5. **The radius depends on which depth is used** (2.0 to 2.3 R⊕), and on the host radius.

## What would settle it

* **High-resolution imaging** (speckle or adaptive optics) to look for a companion within 1″.
* **Radial velocities at the 1–2 m/s level.** A 5 M⊕ planet gives a semi-amplitude of about
  1.8 m/s; a diluted eclipsing binary would show as a second set of lines or a large drift. The
  star is bright and at Dec −9°, within reach of HARPS, HARPS-N, ESPRESSO and KPF.
* **More TESS sectors**, to firm up the odd/even comparison and the ephemeris.

Predicted mid-transit times (UTC at Earth, ± 8 min): 2026-12-16 08:45, 12-23 00:07, 12-29 15:30,
2027-01-05 06:52, 01-11 22:14, 01-18 13:37, 01-25 04:59, 01-31 20:21.

## Reproduce

    python tools/transit_depth_check.py 176218374 6.639931 2093.44951 2.59 --csv out.csv
    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --all-tables \
        --max-candidates 4000 --only-tics <file with the TIC number>

The hunter's row for this star is in `final_stage/vetted_multisector_tce_planets.csv`; its plots
are `candidates/tic_176218374_ms_ctoi_4panel.png` and `candidates/tic_176218374_s92_tpf.png`.
