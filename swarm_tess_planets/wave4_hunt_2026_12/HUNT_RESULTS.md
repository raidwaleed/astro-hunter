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

---

# Update: full-frame-image confirmation and deeper vetting — 2026-12-08 (later)

The hunter now accepts full-frame-image sectors (TESS-SPOC and QLP) as independent
confirmation, with an epoch search and ephemeris refit for drift. Checking its output against
the 61 confirmed planets it re-detected exposed several pipeline faults, now fixed:

* **The TOI exclusion list had silently failed to download**, so known TOIs filled the
  shortlists (the earlier "231 stars" here were mostly TOIs). Both hunters now stop instead.
* **The TPF centroid test called 38 of 61 confirmed planets off target.** Causes: a bright
  variable neighbour capturing the difference-image peak, 3x3 centre-of-mass bias, uncorrected
  proper motion, and treating any > 0.5 px offset as significant. After the fixes: 48 ON-TARGET,
  10 INCONCLUSIVE, 3 NEB (`ffi_sweep/tpf_centroid_benchmark.csv`).
* **The odd/even test let a 26σ eclipsing binary through** (TIC 232637327) while giving hot
  Jupiters 9–13σ. It now uses per-transit depths.
* **No transit-duration check:** a 4-hour "transit" on a 0.28 R☉ M dwarf (TIC 32068898) passed.
  Durations more than 2x the longest possible for the host are now rejected (confirmed planets:
  at most 1.18x).
* QLP light curves carry no crowding value; a SPOC crowding failure for the same star now
  applies to them (TIC 388349729). The Exoplanet Archive novelty check was returning 403/400 and
  failing closed for every star; fixed.

Final sweeps (`ffi_sweep/`):

| Sweep | Shortlist | Passed light curves | Final |
|---|---|---|---|
| Multi-sector rescue (S1–S96), TOIs excluded | 243 → 151 after Gaia/SIMBAD | 3 | **1: TIC 139694163** |
| S60–S99 single-sector | 79 → 41 | 2 | **1: TIC 139694163** (found independently) |
| S100–S109 | 20 → 10 | 0 | 0 |

**One candidate: TIC 139694163**, P = 0.6919 d, ≈ 2.9 R⊕, 334 ppm on a T = 10.3 F star, seen in
13 light curves from 2019 to 2025. It is a candidate, not a planet: see
`ffi_sweep/CANDIDATE_TIC139694163.md` for the caveats (two faint Gaia neighbours within 5.4″
cannot be excluded, and a 3200 K sub-Neptune would be unusual).

Uncatalogued signals left for follow-up, not candidates:

| TIC | Signal | Why not vetted |
|---|---|---|
| 337333604 (HD 52037) | 0.924 d, 266 ppm | Hot B-type host; a G = 14.0 star 6.9″ away could make the signal with a ~20% eclipse. Centroid INCONCLUSIVE / NEB depending on sector |
| 61710094 (LP 931-48) | 1.839 d, 750 ppm, ~1 R⊕ on an M dwarf | Centroid too imprecise (only 3 sectors, SNR 11) |
