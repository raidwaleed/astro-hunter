# Retractions and Corrections — 2026-12-08

Several exoplanet candidates produced by the Wave 2/3 sweeps are false positives that NASA's
own SPOC products (or this repository's own variable-star sweep) had already flagged. **None of
the candidates below may be submitted to ExoFOP-TESS, RNAAS or any other venue as planets.**

All numbers below come straight from the public MAST SPOC multi-sector `*_dvr-tcestats.csv`
releases the Wave 3 rescue loaded (`swarm_tess_planets/wave3_multisector_tce/multisector_tce_summary.json`).

## Retracted

### TIC 365356389 — eclipsing binary (was: "4-sector-confirmed Warm Jupiter", RNAAS draft, Zenodo DOI)

SPOC release `s0001-s0046` lists two TCEs on this star at the same period:

| TCE | Period (d) | Epoch (BTJD) | Depth (ppm) | Rp (Re) | SNR | DV weak secondary |
|---|---|---|---|---|---|---|
| 1 | 7.87416 | 2148.70 | **137,779 (13.8%)** | 33.7 | 423.8 | 19,210 ppm, robstat 68.2 |
| 2 (the one we kept) | 7.87413 | 2145.58 | 21,519 (2.2%) | 13.8 | 78.7 | — |

TCE 2 sits 3.12 d (phase 0.40) from TCE 1: it is the **secondary eclipse of an eccentric eclipsing
binary** whose primary eclipse is 13.8% deep. Our rescue cut TCE 1 for being "too deep" before it
grouped TCEs by star, and the light-curve secondary test only looked at phase 0.5, so it reported
"no secondary eclipse". SPOC's own weak-secondary test on TCE 1 had already found the 19,210 ppm dip.

* `papers/rnaas_tic365356389.tex` is **withdrawn** and must not be submitted.
* The Zenodo record (DOI 10.5281/zenodo.24984305) and `CITATION.cff` describe this star as a Warm
  Jupiter candidate. **A new Zenodo version with a correction note is required** (owner action;
  cannot be done from the repository).

### TIC 198366673 — eclipsing binary (half-period alias)

SPOC `s0014-s0055`: TCE 1 has P = 1.75993 d, depth 94,927 ppm (9.5%), SNR 1,135. The kept TCE 2
(P = 0.879969 d, 8,385 ppm) is exactly half that period, i.e. both eclipses of the binary folded
together.

### TIC 146435300 — eclipsing binary (half-period alias; listed in `swarm_tess_planets/angle3_tce_rescue/vetted_tce_planets.csv`)

SPOC sector 106: TCE 1 has P = 3.18418 d, depth 8,405 ppm, Rp 14.9 Re (cut by the Rp < 14 gate);
the kept TCE 2 has P = 1.59212 d (exactly half), 4,401 ppm, at the same epoch (BTJD 4234.60 vs 4234.63).
Folding at half the period averages the primary and secondary eclipses of a binary.
Found by re-running the new sibling check over every `vetted`/`lc_passed` table in the repo;
the remaining 25 rows in `angle3_tce_rescue/lc_passed_tces.csv`, `wave3_s60_s99_tce/lc_passed_s60_s99.csv`
and `wave3_toi_siblings/vetted_toi_siblings.csv` pass this particular check (which is necessary, not sufficient).

### TIC 140889464 (HD 313350) — eclipse on a neighbouring star (was: "CTOI-ready warm Neptune")

The TPF Out-minus-In difference image puts the 1.956 d eclipses ~24" from HD 313350, on
Gaia DR3 4093079235917853184 (29" away). `swarm_variables/round3/gaia_4093079235917853184_vsx_summary.json`
independently fits that neighbour as an eclipsing binary with P = 1.95547 d and the same epoch
(BTJD 3804.739). The signal is not a planet of HD 313350. `verified_discoveries.csv` now marks it
`REJECTED_NEB_OFF_TARGET`; `VERIFIED_REPORT.md` carries a correction banner.

## Not confirmed either way (do not submit without new evidence)

* **TIC 82522655** — besides the 0.74 d / ~210 ppm signal, SPOC finds a deeper (~1,500 ppm)
  long-period signal (42.66 d in `s0001-s0046`, 127.97 d = 3 x 42.66 d in `s0014-s0050`). Suggestive of
  a blended or eclipsing system, not proof.
* **TIC 293888310** (P = 16.14 d, 1,719 ppm) — single SPOC TCE in the multi-sector tables; DV
  centroid offsets are unmeasured (error = -1). Needs a per-sector check before any claim.

## What changed in the code

See `discovery_pipeline/common/eb_guards.py` (tests: `tests/test_eb_guards.py`):

1. Per-star sibling check against **all** TCEs of every loaded span, *before* any depth/radius cut:
   same-period dips at another phase, or deeper signals at P x 1/3, 1/2, 2, 3, reject the star.
2. SPOC DV weak-secondary (`wst_depth`, `wst_robstat`) and centroid significance
   (`tce_dicco_msky / tce_dicco_msky_err`) gates; `-1` errors are treated as unmeasured.
3. Whole-orbit secondary-eclipse search in every light-curve vetter (multi-sector rescue, S60–S99
   rescue, TOI siblings, QLP package), not only phase 0.5.
4. TPF difference-image centroid with a bootstrap error, an offset significance, and a test of
   whether a Gaia neighbour bright enough to cause the dip fits the centroid better than the target.

Re-running the Wave 3 multi-sector catalog stage on the same 23 SPOC releases with these guards
shrinks the shortlist from 1,006 to 231 stars (641 stars removed as eclipsing-binary siblings/aliases),
and the full light-curve + TPF vetting of those stars yields no submission-ready candidate.
External novelty checks (ExoFOP, NASA Exoplanet Archive) in the two TCE rescues now fail closed:
an unreachable service marks a candidate UNVERIFIED instead of "clean".
See [`../VETTING_ROADMAP.md`](../VETTING_ROADMAP.md) for the benchmark and next steps.
