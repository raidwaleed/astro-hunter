# Planet hunt with the eclipsing-binary guards — 2026-12-08

Three sweeps, all with the fixed pipeline (`discovery_pipeline/common/eb_guards.py`):

| Sweep | Input | Shortlist after cuts + EB sibling check | Passed light curves | Final |
|---|---|---|---|---|
| Multi-sector rescue | 23 SPOC multi-sector TCE releases (S1–S96) | 231 stars | 1 (TIC 337333604) | 0 — TPF centroid off target |
| S60–S99 rescue | 40 single-sector SPOC TCE tables | 470 stars (160 removed as EB siblings) | 5 | 0 — see below |
| Newest sectors | S100–S109 single-sector tables (multi-sector releases as sibling context) | 20 stars (29 removed as EB siblings) | 0 | 0 |

S60–S99 light-curve survivors and why they failed:

| TIC | P (d) | Rp (Re) | Outcome |
|---|---|---|---|
| 318707987 | 0.95972 | 1.6 | Known planet HD 3167 b (recovered blind — pipeline sanity check) |
| 94262354 | 3.99247 | 3.5 | Gaia RUWE 8.6 (unresolved binary) |
| 92995573 | 16.5632 | 3.5 | TPF difference image 4.8 px off target |
| 206244337 | 1.13130 | 6.1 | Gaia RUWE 5.3, non_single_star = 1 |
| 425935610 | 7.71830 | 4.7 | Gaia RUWE 2.8 |

**No new planet candidate passes.** The biggest losses before the final gates are the Gaia RUWE gate
and the requirement of two independent 2-minute SPOC sectors (`FEW_CLEAN_SECTORS`,
`NOT_2SEC_CONFIRMED`); most unpromoted TCE stars only have full-frame-image data in a second sector.

Reproduce:

    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --max-candidates 231
    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --single-sector-range 100-109 --max-candidates 300
    python swarm_tess_planets/wave3_s60_s99_tce/tce_rescue_s60_s99.py --max-lc 470 --max-sectors 40
