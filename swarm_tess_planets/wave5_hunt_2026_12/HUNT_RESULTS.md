# Planet hunt on every SPOC TCE table — 2026-12-13

**No confirmed planet.** 21 signals pass every automated gate. Read one by one and set
against independent vetters, six of them are leads worth a telescope's time. Each is a
*candidate*: none is on the TOI or CTOI list, but four were already published as candidates
(see "Online check" below), none can be called
a planet from TESS data alone, and none can be sent to ExoFOP as a community TOI (ExoFOP-TESS
takes those only from refereed papers; help page read 2026-12-13).

| Lead | Period (d) | Radius (R⊕) | Host | In its favour | Open |
|---|---|---|---|---|---|
| [TIC 176218374](CANDIDATE_TIC176218374.md), HD 224762 | 6.6399 | 2.0–2.3 | G8 V, T = 9.0 | 15 transits in 5 sectors (2020–2025), one depth; SPOC found it at twice the period, and ExoMiner++ scores that detection 0.74 | 0.3 mmag deep: needs imaging and radial velocities |
| [TIC 394278368](CANDIDATE_TIC394278368.md), TYC 9405-29-1 | 0.7177 | 1.5–1.6 | K0 V, T = 10.7 | 281 transits in all 9 sectors (2019–2025); ExoMiner++ 0.64; pixel test on target once full-frame images are added, and in an injection test a dip on either neighbour got a verdict that clean in 1 of 180 tries, a dip on the star in about half | faint stars 12″ and 15″ away are disfavoured (3.2σ and more), not excluded; the pixel verdict comes from a mode written that day |
| [TIC 459928783](CANDIDATE_TIC459928783.md), TYC 4636-449-1 | 11.0668 | 2.4–2.6 | K dwarf, T = 10.8, Dec +85° | 20 transits in 11 sectors; ExoMiner++ 0.86; 1 mmag deep, so within reach from the ground | no ground-based transit yet |
| [TIC 322705950](CANDIDATE_TIC322705950.md), PM J18367+2523 | 10.8665 | 2.1–2.2 | M0 V, T = 10.8 | 8 transits in 4 sectors; ExoMiner++ 0.75; TESS-ExoClass tier 1 | neighbours 6″ and 10″ away that TESS cannot separate (the hunter's own warning: 1.1σ) |
| [TIC 18018496](CANDIDATE_TIC18018496.md), TYC 3013-2379-1 | 6.2506 | 1.9–2.1 | K0 V, T = 10.3 | ExoMiner++ 0.97 | 7 transits in 2 sectors; S/N 8.4 against a threshold of 8 |
| TIC 292547242 | 7.1393 | ≈ 7, grazing | K5 V, T = 13.2 | 25 transits, 6,800 ppm; ExoMiner++ 0.87 | grazing, so the radius is a lower limit: a small star is as likely as a planet until radial velocities say. Depths scatter more than their errors (χ² = 43 for 24), mostly one 30-minute-cadence transit of 2019 |

Predicted transit times and what would settle each are in the candidate notes (TIC 292547242
has none: P = 7.139281 d, mid-transit BTJD 2363.2038, duration 1.4 h).

The order is by how much stands behind each, and it is a judgement. None of the six has been
looked at with anything but TESS.

## Online check (2026-12-13): most of these are not new

Checked after the hunt: ExoFOP (target pages, full TOI list, CTOI list of 2026-10-21), NASA
Exoplanet Archive, SIMBAD, VizieR (VSX, WDS, ASAS-SN, Prša 2022 and Kostov 2025 eclipsing
binaries, DIAmante, Olmschenk, Kunimoto, Triple-9, SOAR speckle), Gaia DR3, ESO archive,
APOGEE DR17, the T16 candidate table (Harvard Dataverse doi:10.7910/DVN/CWEUGW), RAVEN,
Zenodo and arXiv full text. ADS and exoplanet.eu could not be reached.

| Star | Already public | Other findings |
|---|---|---|
| TIC 176218374 (HD 224762) | **Zenodo 10.5281/zenodo.25085579 (2026-12-11)**: the same 6.64 d sub-Neptune candidate, same period fix; also ExoMiner++ (arXiv 2502.09790) Table 16 at 13.28 d | none: no binary or variability flag, no spectra at ESO or in APOGEE |
| TIC 292547242 | ExoMiner++ Table 16 (7.14 d, 7.1 R⊕, score 0.98) | dwarf nova ASASSN-26bz 13.5″ away (VSX; g 16.5–23.2, too faint in quiescence to make the dip); Gaia DR4 radial-velocity scatter (p ≈ 3e-7) hints at a spectroscopic binary* |
| TIC 459928783 | ExoMiner++ Table 16 (11.07 d, score 0.94) | rotating spotted star (VSX ROT; Gaia DR3 SOLAR_LIKE) |
| TIC 18018496 | ExoMiner++ Table 16 (6.25 d, score 0.91) | none |
| TIC 322705950 | ExoMiner++ catalogue only (scores 0.13–0.26 on 2-min data; 0.57 PC on FFI in ExoMiner++ 2.0) | none |
| TIC 394278368 | ExoMiner++ catalogue only (score 0.62), no paper | Gaia DR4 variability class SOLARLIKE* |
| TIC 139694163 (separate FFI lead) | ExoMiner++ and ExoMiner++ 2.0 call it a false positive (scores ≤ 0.09) | Gaia DR4 astrometric acceleration solution (significance 11), i.e. likely a companion* |

\* Gaia DR4 values come from the literature-search pass; the Gaia archive was overloaded when
re-checked and they are not independently confirmed here.

Verified directly: the Zenodo record (title, date) and the four ExoMiner++ Table 16 rows.
The Table 16 stars were listed as "new CTOIs" in that paper but never reached ExoFOP.

What is left as ours: no star here is a first detection. TIC 394278368 and TIC 322705950 have
no published claim beyond a catalogue score. TIC 139694163 now leans false positive.

## How the list was made

| Step | Left |
|---|---|
| 134 SPOC TCE tables (109 single-sector, 25 multi-sector) | 343,215 TCEs |
| not on a star with a TOI or CTOI (7,841 and 4,936 stars; the run stops if either list fails to load) | 291,367 |
| planet-like by SPOC's own fit (`discovery_pipeline/common/tce_cuts.py`) | 61,668 |
| clean data-validation diagnostics | 10,293 |
| no eclipsing-binary TCE on the same star (4,583 TCEs on 1,471 stars removed) | 3,245 stars |
| Gaia, SIMBAD and sector look-ups (RUWE 674, SIMBAD type 370, Gaia radial-velocity binary 310, non-single-star 110, too few sectors 35) | 1,746 |
| light-curve stage | 95 |
| + persistence and phase-0.5 rules, added after reading those 95 (25 dips absent from other sectors, 3 secondary eclipses) | 67 |
| pixel test and catalogue checks, 2-minute pixels only (`final_stage/`) | 18 |
| the same with full-frame-image cutouts for stars the 2-minute pixels leave open (`final_stage_ffi/`) | **21** |

The light-curve stage rejects 1,651 of 1,746. Largest reasons: no second sector that confirms
the dip at ≥ 4σ (413), crowded aperture (390), flare next to a transit (210), too few clean
sectors (193), deepest sector more than four times the shallowest (109), secondary eclipse
(79 at phase 0.5, 54 elsewhere).

The hunt ran twice. The first pass (`first_pass/`, the rules of that morning) left 219
light-curve survivors; reading them by hand produced lessons 1–12 of `VETTING_ROADMAP.md`
section 4.4 and the gates of the second pass (`all_tables/`). An earlier sweep of sectors
1–59 with the old cuts (`s1_s59/`: 83,498 TCEs → 97 stars → 1 survivor) ended with
TIC 189349514, which the new Gaia radial-velocity test shows to be a binary (123 km/s).

## The 21 that pass every automated gate

Passing the gates is where reading starts. Eight of the 21 are scored as false positives by
ExoMiner++, ten carry the warning that a neighbouring star is within three errors of where
the dip was found, and two are too large to be planets. The last column is my reading.

| TIC | P (d) | Depth (ppm) | Rp (R⊕) | T mag | Pixel test: offset, peak, transits | Nearest star that could make the dip | ExoMiner++ etc. | Read by hand |
|---|---|---|---|---|---|---|---|---|
| 14157808 | 108.8050 | 6,394 | 5.3 | 13.0 | 0.13 px, no peak significance, 1 transit | G 17.4 at 21″, no usable error | against (0.00) | One transit in the pixels; vetter against. Weak |
| 18018496 | 6.2505 | 464 | 1.9 | 10.3 | 0.20 px, 4.0σ, 7 transits, 2 sectors | none bright enough within 42″ | agrees (0.97) | **Lead**, the weakest of the six (7 transits, S/N 8.4) |
| 30733969 | 5.2366 | 19,721 | 15.3 | 13.2 | 0.05 px, 20.8σ, 5 transits | G 17.6 at 8″, 2.6σ from the dip | agrees (0.58) | The TIC has no stellar parameters, so the radius assumes a Sun: size unknown. Star 8″ away not excluded |
| 96020719 | 0.9067 | 376 | 4.0 | 9.0 | 0.08 px, 12.5σ, 24 transits | G 15.2 at 5″, 1.5σ from the dip | against (0.00), T2 | Depth differs between sectors by a factor 2.9; star 5″ away not excluded; vetter against |
| 139694163 | 0.6919 | 397 | 3.1 | 10.3 | 0.24 px, 7.7σ, 143 transits, 4 sectors | G 17.5 at 5″, 0.1σ from the dip | against (0.02), T1 | The candidate of the 2026-12-08 sweep. The pixels cannot tell it from the star 5″ away (0.1σ) and ExoMiner++ gives 0.02: weak |
| 143541371 | 0.5520 | 362 | 3.3 | 10.3 | 0.32 px, 5.2σ, 77 transits, 2 sectors | G 18.8 at 21″, 3.5σ from the dip | against (0.00) | Fails the period scan by hand: the dip is missing from sectors the hunter did not reach (roadmap 4.3) |
| 159298997 | 0.6714 | 227 | 3.9 | 9.7 | 0.16 px, 5.1σ, 33 transits | G 19.0 at 33″, 8.3σ from the dip | against (0.00) | Vetter against; not examined further |
| 176218374 | 6.6399 | 284 | 2.0 | 9.0 | 0.28 px, 6.9σ, 4 transits | none bright enough within 42″ | alias (0.74 at 2x) | **Lead** (HD 224762) |
| 229675950 | 1.5567 | 178 | 2.8 | 9.7 | 0.36 px, 3.8σ, 191 transits, 13 sectors (8 as cutouts) | none bright enough within 42″ | against (0.00) | On target only since the cutouts. Depth differs between sectors by a factor 2.6; vetter against |
| 274954711 | 32.3091 | 457 | 2.8 | 9.8 | 0.44 px, 3.7σ, 4 transits, 4 sectors | G 16.6 at 16″, 2.6σ from the dip | mixed (0.20) | 4 transits; star 16″ away not excluded, and cutouts moved the centre towards it in the first run |
| 292547242 | 7.1393 | 7,027 | 6.9 | 13.2 | 0.08 px, 6.2σ, 4 transits | G 17.2 at 28″, 8.0σ from the dip | agrees (0.87) | **Lead**, grazing: planet or small star |
| 302609939 | 49.6212 | 1,374 | 2.1 | 11.2 | 0.15 px, 4.0σ, 3 transits, 3 sectors | G 16.6 at 5″, 1.4σ from the dip | mixed (0.13) | 3 transits in 3 sectors; star 5″ away not excluded |
| 322705950 | 10.8665 | 1,063 | 2.2 | 10.8 | 0.06 px, 3.6σ, 8 transits, 4 sectors | G 18.0 at 6″, 1.1σ from the dip | agrees (0.75), T1 | **Lead**; star 6″ away not excluded |
| 337333604 | 0.9242 | 277 | 1.8 | 7.0 | 0.24 px, 3.7σ, 45 transits, 2 sectors | G 14.0 at 7″, 0.6σ from the dip | against (0.00) | G = 14.0 star 7″ away not excluded; vetter against |
| 352032996 | 1.8764 | 5,121 | 7.8 | 14.2 | 0.26 px, 5.5σ, 34 transits, 3 sectors | G 18.8 at 12″, 1.7σ from the dip | agrees (0.52), T2 | Radius assumes a Sun (no TIC parameters); star 12″ away not excluded |
| 363459149 | 18.2425 | 8,097 | 17.7 | 8.4 | 0.12 px, 37.4σ, 3 transits, 2 sectors | none bright enough within 42″ | mixed (0.29) | 17.7 R⊕ at 18 days is larger than a planet should be: a small star is the likelier reading. 3 transits |
| 394278368 | 0.7177 | 297 | 1.6 | 10.7 | 0.03 px, 5.0σ, 297 transits, 9 sectors (6 as cutouts) | G 18.5 at 12″, 3.2σ from the dip | agrees (0.64) | **Lead**. On target only since the cutouts |
| 402313695 | 14.8557 | 3,714 | 2.0 | 12.6 | 0.43 px, 4.1σ, 6 transits, 3 sectors | G 19.4 at 11″, 0.8σ from the dip | agrees (0.57) | Depth differs between sectors by a factor 2.8; star 11″ away not excluded |
| 421335009 | 0.8794 | 123 | 1.9 | 10.1 | 0.17 px, 5.5σ, 375 transits, 14 sectors (8 as cutouts) | G 20.0 at 27″, 4.9σ from the dip | against (0.00) | On target only since the cutouts. Background changes in transit (7σ); vetter against |
| 445051391 | 10.1014 | 9,650 | 20.0 | 13.4 | 0.03 px, 28.0σ, 6 transits, 3 sectors (2 as cutouts) | G 18.8 at 22″, 6.6σ from the dip | mixed (0.18) | 20 R⊕: too large for a planet. On target only since the cutouts |
| 459928783 | 11.0667 | 1,036 | 2.6 | 10.8 | 0.31 px, 4.7σ, 8 transits, 4 sectors | G 17.7 at 40″, 6.8σ from the dip | agrees (0.86) | **Lead** |

Columns: depth and radius are the hunter's (stitched box fit, SPOC or TIC stellar radius).
"Nearest star that could make the dip": the Gaia star, bright enough to produce the dip by
eclipsing, that the pixel test rules out least, and how many errors it lies from the measured
centre (`tpf_neighbour_sigma`; under 3 the hunter adds `NEIGHBOUR_NOT_EXCLUDED`). ExoMiner++
2.0 scores run from 0 to 1 (0.5 and up: planet candidate); "alias" means it scored the signal
at another period; T1/T2 are TESS-ExoClass tiers. Both read the same TESS light curves, so
they are a second reading, not an independent measurement.

## Signals that belong to someone else

Five survivors turned out to be known. Finding them blind is the only check of the whole
chain against answers it was not tuned on.

| TIC | Signal | Whose |
|---|---|---|
| 61710094 | 1.8390 d, 1.0 R⊕ | LP 931-48 b, planet candidate in the Zenodo deposit doi:10.5281/zenodo.23858324 (not on ExoFOP) |
| 423454257 | 12.602 d, 1.2 R⊕ | HIP 54922 b, same deposit |
| 437259912 | 11.538 d, 1.2 R⊕ | LP 792-16 b, same deposit |
| 220323515 | 6.718 d, 6.8 R⊕ | CoRoT-32 b, a confirmed planet that is on no TOI list; caught by the NASA Exoplanet Archive check |
| 48528261 | 1.379 d | KOI-256.01, a Kepler false positive (a white dwarf eclipsed by an M dwarf); caught by the same check |

The first three are why `discovery_pipeline/common/published_candidates.csv` exists: a
candidate announced in a data deposit or a preprint is on no list that the hunters exclude.

## Not vetted

Of the 67, 46 did not pass.

**31 are undecided** (`NEEDS_CENTROID_FOLLOWUP`): the pixels cannot say where the dip comes
from, with or without cutouts. Undecided is not rejected, but the second opinions are against
21 of them (one of those scored at twice the period), mixed on 2, silent on 7 and in favour of
one: TIC 370977908 (HD 133325; 17.09 d, 2.9 R⊕, ExoMiner++ 0.57), which would be the next to
look at.

| TIC | P (d) | Depth (ppm) | Rp (R⊕) | T mag | Pixel test | ExoMiner++ etc. |
|---|---|---|---|---|---|---|
| 21986681 | 0.5765 | 149 | 2.0 | 8.2 | 0.43 px, peak 2.3σ (multi:197tr:5sec) | none |
| 38573584 | 11.0595 | 196 | 2.6 | 8.4 | 0.90 px, peak 3.6σ (multi:31tr:14sec:8ffi) | none |
| 56459273 | 12.8637 | 1,704 | 2.4 | 11.9 | 1.60 px, peak 3.0σ (multi:8tr:4sec:2ffi) | against (0.00) |
| 60186038 | 20.9381 | 9,594 | 4.9 | 13.6 | 4.07 px, peak 3.3σ (multi:5tr:4sec:2ffi) | against (0.00) |
| 75315883 | 1.0118 | 308 | 3.0 | 9.3 | 0.91 px, peak 2.2σ (multi:186tr:8sec:4ffi) | against (0.00) |
| 77529154 | 1.4053 | 194 | 2.9 | 7.5 | 1.18 px, peak 3.5σ (multi:61tr:3sec:1ffi) | against (0.03) |
| 120155231 | 1.5237 | 789 | 6.1 | 9.7 | 0.64 px, peak 3.4σ (stack:17tr) | none, T2 |
| 120397217 | 0.5875 | 126 | 2.9 | 8.1 | 0.66 px, peak 2.4σ (multi:239tr:6sec:4ffi) | none |
| 141030825 | 1.0810 | 150 | 2.2 | 9.7 | 0.37 px, peak 2.9σ (multi:313tr:14sec:8ffi) | against (0.00) |
| 159939281 | 0.8637 | 124 | 2.3 | 8.6 | 0.56 px, peak 3.0σ (multi:157tr:7sec:2ffi) | against (0.00) |
| 177113187 | 1.3156 | 123 | 2.5 | 9.6 | 5.01 px, peak 2.8σ (multi:268tr:14sec:8ffi) | against (0.00) |
| 219393398 | 0.7824 | 166 | 2.8 | 8.2 | 0.71 px, peak 3.7σ (multi:213tr:6sec) | against (0.00) |
| 219419486 | 10.9450 | 2,781 | 11.2 | 9.6 | 3.28 px, peak 3.0σ (multi:37tr:14sec:8ffi) | against |
| 220558700 | 14.5097 | 5,512 | 3.2 | 13.3 | 0.52 px, peak 2.8σ (multi:8tr:4sec) | against (0.01) |
| 231910539 | 8.9051 | 3,137 | 2.5 | 12.1 | 0.13 px, peak 2.7σ (multi:12tr:6sec) | none |
| 252255018 | 0.7339 | 469 | 2.4 | 10.6 | 0.57 px, peak 3.9σ (multi:78tr:3sec) | mixed (0.27), T1 |
| 256454656 | 0.6356 | 108 | 2.3 | 8.9 | 0.60 px, peak 4.6σ (multi:460tr:13sec:8ffi) | against (0.00) |
| 257918609 | 36.8320 | 403 | 2.1 | 8.2 | 0.23 px, peak 3.5σ (multi:3tr:3sec:1ffi) | mixed (0.34) |
| 279318204 | 18.1967 | 7,430 | 4.6 | 13.2 | 0.43 px, peak 1.7σ (multi:19tr:13sec:7ffi) | none |
| 284624777 | 0.8100 | 118 | 1.8 | 8.7 | 0.19 px, peak 2.2σ (multi:112tr:3sec) | against (0.00) |
| 293254531 | 24.6326 | 8,498 | 5.0 | 13.1 | 4.58 px, peak 1.6σ (multi:3tr:3sec:1ffi) | against (0.02) |
| 319219289 | 0.5091 | 188 | 1.5 | 9.0 | 0.77 px, peak 3.8σ (multi:321tr:7sec:1ffi) | none |
| 349195106 | 1.6401 | 145 | 3.2 | 8.9 | 0.90 px, peak 2.6σ (multi:206tr:14sec:8ffi) | against |
| 349413813 | 0.7637 | 333 | 3.6 | 11.6 | 5.20 px, peak 4.8σ (multi:462tr:14sec:8ffi) | against (0.00) |
| 351738911 | 2.2605 | 775 | 5.5 | 9.7 | 4.94 px, peak 2.3σ (multi:49tr:5sec:3ffi) | against (0.00) |
| 364116785 | 27.8768 | 931 | 6.5 | 8.8 | 0.37 px, peak 1.9σ (multi:12tr:12sec:6ffi) | against |
| 370977908 | 17.0917 | 300 | 2.9 | 9.0 | 0.53 px, peak 2.8σ (multi:8tr:5sec:2ffi) | agrees (0.57) |
| 378534800 | 13.0333 | 119 | 2.4 | 6.7 | 1.07 px, peak 2.6σ (multi:11tr:6sec) | against (0.04) |
| 415241207 | 12.5543 | 652 | 3.0 | 9.7 | 1.21 px, peak 2.1σ (multi:12tr:7sec:2ffi) | alias (0.01 at 2x) |
| 427581466 | 13.4593 | 3,167 | 2.4 | 12.9 | 3.72 px, peak 2.8σ (multi:7tr:4sec:1ffi) | against |
| 432614162 | 43.4076 | 4,666 | 3.4 | 13.1 | 4.63 px, peak 2.4σ (multi:4tr:4sec:2ffi) | against (0.00) |

In the pixel column, `multi:31tr:14sec:8ffi` reads: 31 transits from 14 sectors stacked, 8 of
the sectors as full-frame cutouts.

**10 come from another star** (`NEB`; offset of the dip from the target): TIC 5877537 (3.3 px), 142984820 (0.9 px), 154105166 (4.7 px), 177285018 (4.8 px), 229400344 (0.8 px), 260539989 (3.4 px), 295895112 (3.2 px), 308153416 (2.3 px), 357165560 (5.5 px), 385594855 (0.6 px).

**3 belong to other people** and 2 are known objects: next section.

## What the hunt changed in the pipeline

Measured effects are in `VETTING_ROADMAP.md`, section 4; in short:

* **Gates tuned on known answers.** Every stage was measured on 1,213 stars with a confirmed
  planet and 911 with a false-positive disposition. The cuts in use until 2026-12-08 let
  about one real planet in six reach the pixel test; now about two in three do, at the price
  of more false positives for the later stages (4.1).
* **Four light-curve tests no longer reject.** As gates they removed 44 of 115 planets and
  15 of 40 false positives. They are warnings now (4.1).
* **Detrending no longer bends long transits** (lesson 6), and depths come with errors
  measured on the same star, transit by transit (`tools/transit_depth_check.py`, lesson 7).
  A transit at the edge of a data gap is no longer measured at all (lesson 15).
* **Pixel test.** All 2-minute sectors are stacked on one sky grid, the peak is taken from a
  significance image, and a weak stack cannot reject. Confirmed planets called off target:
  13 of 115 before, 1 now; on target: 60 before, 93 now, 96 with full-frame cutouts
  (lessons 8 and 14).
* **A dip has to be there in the other sectors too** (`NOT_PERSISTENT`, lesson 9), and a dip
  at phase 0.5 needs less evidence than one anywhere (lesson 10).
* **Twin binaries at half their period** are caught by comparing odd and even transit times
  (lesson 2); **Gaia epoch radial velocities** flag stellar companions (4.1).
* **Second opinions for every survivor** (`tools/crossmatch_candidates.py`): ExoMiner++ scores
  including period aliases, TESS-ExoClass tiers, two eclipsing-binary catalogues
  (lessons 4 and 12; `second_opinions.csv`).
* **Service failures are never verdicts**, and a MAST search outage no longer stops a run
  (lesson 13).
* **Every ON-TARGET verdict says what it rules out** (`tpf_neighbour_sigma`, warning
  `NEIGHBOUR_NOT_EXCLUDED`), and `tools/pixel_injection_test.py` measures it on a star's own
  pixels (lesson 16).

## Limits

* Everything here is TESS photometry plus catalogues. No candidate has been observed from the
  ground. A stellar companion within about 2″ of any of them would look the same.
* The second opinions are not independent of TESS: ExoMiner++ and TESS-ExoClass read the same
  light curves.
* Full-frame cutouts were benchmarked on 8 stars, and one candidate's verdict depends on
  them. Its injection test is in its note.
* The radius of a planet smaller than about 4 R⊕ around a star with quiet Gaia radial
  velocities is the best case this repository can offer; of benchmark stars like that, 50
  were planets and 5 false positives (4.2). Those stars were TOIs, picked by a team. The
  stars searched here are the ones that team did not pick, so the share of real planets
  among these candidates is lower, by an amount nobody has measured.
* Open items are listed in `VETTING_ROADMAP.md` 4.3: the T16 catalogue of Cycle 1 candidates
  cannot be checked, the crowding gate costs 11% of planets, and TRICERATOPS could not be run
  because the TRILEGAL server it needs did not answer.

## Files

| Path | What |
|---|---|
| `CANDIDATE_TIC*.md` | one note per lead: the signal, checks, caveats, predicted transits |
| `candidates/` | per-transit tables, plots, the injection-test runs |
| `all_tables/` | second pass: shortlist of 3,245 stars, pre-filter and light-curve results. Its summary JSON still shows the final stage of that run (19 vetted, 76 rejected), which the two folders below replace |
| `final_stage/` | the 95 light-curve survivors under the final rules; pixel test with 2-minute pixels only |
| `final_stage_ffi/` | the 67 that remain, pixel test with full-frame cutouts: the final list |
| `second_opinions.csv` | independent vetters on the 95 |
| `first_pass/`, `s1_s59/` | earlier runs, kept for the record |

Plots of every vetted star are written to `*/plots/` by the runs and are not in git.

## Reproduce

    # whole hunt (about an hour; TCE tables are cached in TCE_CSV_CACHE)
    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --all-tables --max-candidates 4000
    # final stage only, with full-frame cutouts, for a list of TIC numbers
    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --all-tables \
        --max-candidates 4000 --ffi-pixels --only-tics final_stage_ffi/lightcurve_passers_67.txt
    # one signal, transit by transit
    python tools/transit_depth_check.py TIC PERIOD_D T0_BTJD DURATION_HR --scan-period
    # what its pixel verdict is worth
    python tools/pixel_injection_test.py TIC PERIOD_D T0_BTJD DURATION_HR DEPTH_PPM --ffi
    # second opinions
    python tools/crossmatch_candidates.py final_stage/lightcurve_results.csv out.csv --download
