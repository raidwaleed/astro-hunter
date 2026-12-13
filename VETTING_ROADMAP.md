# Exoplanet Vetting: What Went Wrong and How to Improve

*Written 2026-12-08 after the Wave 3 re-check. Evidence and retractions: [`swarm_verified/RETRACTIONS.md`](swarm_verified/RETRACTIONS.md).*

## 1. Root causes of the false positives

| # | Failure | Example | Status |
|---|---|---|---|
| 1 | Per-TCE cuts ran **before** grouping TCEs by star, so the deep primary eclipse was thrown away and its shallow secondary kept | TIC 365356389, TIC 198366673, TIC 146435300 | **Fixed** (sibling check) |
| 2 | Secondary-eclipse test only at phase 0.5; eccentric binaries put it elsewhere | TIC 365356389 (phase 0.40) | **Fixed** (whole-orbit scan, 4 hunters) |
| 3 | SPOC DV products already flagged the binary (`wst_depth`, `wst_robstat` = 68) but were not read | TIC 365356389 | **Fixed** |
| 4 | DV centroid cut by size only, and `-1` "no measurement" errors passed as 0" offsets | — | **Fixed** (significance + missing-value handling) |
| 5 | TPF centroid: fixed 0.5 px threshold, no noise estimate, no check of which Gaia star fits best | TIC 140889464 | **Fixed** (bootstrap sigma + Gaia neighbour test) |
| 6 | External checks **fail open**: a timed-out ExoFOP/NEA/Prša/VSX query was treated as "clean" | RNAAS draft says "absent from Prša EB catalog" — the query had timed out | **Fixed** in both TCE rescues; the TOI/cTOI lists fail closed everywhere; other checks still open (see 3.1) |
| 7 | Status language over-claims ("VERIFIED", "SUBMISSION_READY", "Zero False Positives", "105.7σ") for automated output nobody independently checked | All of the above | Open (see 3.2) |

## 2. Measured effect of the fixes

`tools/benchmark_tce_vetting.py` applies the catalog-stage cuts to SPOC TCEs whose host is an
ExoFOP TOI with a TFOPWG disposition (CP/KP = planet, FP = false positive):

| Cuts | Known planets kept | Known FPs kept | FP share of survivors |
|---|---|---|---|
| Old Wave 3 cuts | 534 / 534 | 64 / 64 | 10.7% |
| + DV centroid significance | 527 | 55 | 9.5% |
| + DV weak secondary | 527 | 53 | 9.1% |
| + per-star sibling check | **525** | **37** | **6.6%** |

The new gates remove 42% of the false positives the old cuts let through, for 1.7% of real
planets. Caveat: TOIs are already pre-screened, so the false-positive rate among *unpromoted*
TCEs (what the rescues hunt) is much higher than 6.6%. Treat this as a regression test, not
a purity estimate.

Re-running Wave 3 on the same 23 SPOC releases: shortlist 1,006 → 231 stars (641 removed as
binary siblings/aliases), 106 pass Gaia/SIMBAD, 1 passes two-sector light-curve vetting
(TIC 337333604) and it fails the TPF centroid test. **No submission-ready candidate.**

## 3. Recommended next steps (in priority order)

### 3.1 Make every external check fail closed
Any query that errors, times out or returns HTTP ≠ 200 must yield `UNVERIFIED`, never `clean`.
Fixed in `wave3_multisector_tce` and `wave3_s60_s99_tce`, and (2026-12-13) for the TOI/cTOI
exclusion lists of the ten older hunt scripts (rounds 2–5, wave 2, wave 2b, angles 1–3,
`scan_planets.py`), which now stop instead of continuing without a list. The rest share one
loader, `discovery_pipeline/common/exofop_lists.py` (cache under a week old, else three
downloads, else `RuntimeError`; also for a list with no TIC column or under 1,000 stars):
`tess_exoplanet_hunter.py`, `tess_exoplanet_hunter_v2.py`, the five `swarm_variables`
scans and `wave3_toi_siblings`, which now needs the cTOI list too. Still to do: the
`swarm_verified/*` verifiers and the other bare `except Exception:` handlers under
`swarm_tess_planets/` and `qlp_exoplanet_hunt/`. Cache the Prša et al. (2022) TESS EB
catalog and Gaia DR3 `vari_eclipsing_binary` locally so they never depend on a live TAP call.

### 3.2 Honest status tiers
Replace `VERIFIED` / `SUBMISSION_READY` with:

1. `CANDIDATE` — passed automated cuts.
2. `PASSED_AUTOVET` — passed all light-curve, centroid and catalog gates **with every external check answered**.
3. `HUMAN_REVIEWED` — a person inspected the SPOC DV report (all TCEs on the star), the TPF
   difference image and the per-transit light curves.
4. `FPP_VALIDATED` — statistical false-positive probability (e.g. TRICERATOPS) below threshold.

Nothing goes to Zenodo or a journal without an independent second check. **ExoFOP no longer
takes unpublished candidates** (checked 2026-12-13,
<https://exofop.ipac.caltech.edu/tess/candidate_help.php>): community candidates can be uploaded
only once they are "accepted and published in the refereed literature", and RNAAS no longer
accepts notes that present transit signals found in open data with standard tools. A candidate
from this repository therefore needs a refereed paper, or a collaborator with follow-up
resources, before it can become a cTOI.
Drop significance claims like "105.7σ" from summaries — detection significance says nothing
about whether the source is a planet.

### 3.3 Read the SPOC DV report for every survivor
Each SPOC TCE has a DV summary PDF listing every TCE on the star, the difference-image
centroids per sector, and the weak-secondary test. Download and attach it to every dossier;
reviewing it would have caught all four retractions in minutes.

### 3.4 Use established vetters alongside the home-grown gates
`exovetter` / LEO-Vetter (DV-like metrics) and TRICERATOPS (false-positive probability with Gaia
neighbours) are standard. Run them on every `PASSED_AUTOVET` candidate and require agreement.

### 3.5 Keep the benchmark in the loop
Run `tools/benchmark_tce_vetting.py` whenever a cut changes, and add known eclipsing binaries
(Prša 2022) and the retracted stars above as permanent regression cases (several are already in
`tests/test_eb_guards.py`).

### 3.6 Reproducibility hygiene
* 35 scripts still hardcode `/Users/a2251/...` output paths; the two TCE rescues now default to
  their own directory (override with `W3_MSTCE_OUT_DIR` / `W3_S60_OUT_DIR`).
* `tests/test_isolation.py` compares file modification times, which change on every `git clone`,
  so it fails on any fresh checkout; it should compare content hashes only, and the manifest
  needs regenerating.
* `qlp_exoplanet_hunt/.cache/mpl/fontlist-v3.11.0.json` is tracked in git and rewritten by every
  test run; it should be removed from the repository and ignored.
* Cached shortlists are now version-stamped (`shortlist_version`) so a logic change forces a rebuild
  instead of silently reusing old output.

## 4. Update 2026-12-13: every stage measured against known answers

Section 2 measured the catalog cuts on 534 planets from the 23 multi-sector tables. The label
set is now every SPOC table (109 single-sector, 25 multi-sector) matched to ExoFOP dispositions:
**1,213 stars with a confirmed planet and 911 with a TFOPWG false positive** that have a TCE at
the catalogued period. Three benchmarks, one per stage, all runnable:

    python tools/benchmark_catalog_cuts.py --cache <dir with the TCE tables>      # catalog cuts, cut by cut
    python tools/benchmark_lightcurve_stage.py --cache <same dir> --per-class 150  # Gaia + light-curve stage
    python tools/benchmark_pixel_centroid.py <same dir>/lightcurve_stage_benchmark.csv  # pixel centroid (4.4)
    python tools/benchmark_pixel_centroid.py <same file> --ffi    # the same with full-frame cutouts (lesson 14)
    python tools/pixel_injection_test.py TIC PERIOD T0 DURATION_HR DEPTH_PPM --ffi  # one star: what its pixel verdict is worth (lesson 16)

### 4.1 What the measurements showed

**The hunt was throwing away most real planets.** The cuts in use until 2026-12-08 kept 53% of
the confirmed planets at the catalog stage (48% after the sibling check as it then was), and the
light-curve stage then passed 35% of those: about **one real planet in six** survived to the
pixel test.

| Stage | Before | Now |
|---|---|---|
| Catalog cuts: confirmed planets kept | 53.1% | 89.2% |
| Catalog cuts: false positives kept | 9.2% | 19.1% |
| + sibling check: planets / false positives kept | 47.9% / — | 87.6% / 14.2% |
| Gaia + light-curve stage: planets kept (150 sampled) | 35.3% | 76.7% |
| Gaia + light-curve stage: false positives kept (128 sampled) | 18.8% | 31.2% |
| Both stages together: planets / false positives kept | ≈ 17% / ≈ 1.7% | ≈ 67% / ≈ 4.4% |

(The last row multiplies the rows above it; the "before" light-curve rates were measured on
stars that pass the new catalog cuts, so it is approximate.) More false positives get through
than before; they are what the pixel test, the catalogue checks and the manual review are for. The alternative was a search that could not have found
most planets however many stars it scanned.

**Catalog stage** (`discovery_pipeline/common/tce_cuts.py`; every cut is one named column, so the
hunter applies exactly what the benchmark measures). The largest losses of real planets were the
host-radius limit of 1.5 R☉, the planet-radius limit of 14 R⊕ (most inflated hot Jupiters are
larger) and a centroid cut that used the out-of-transit centroid, which neighbours drag around.
New: cuts on quantities SPOC measures per sector (centroid, impact parameter, weak secondary,
duration) are decided by majority vote over all TCEs of the same signal, and the transit
duration must lie within 0.30–1.50 of a central transit of the host (0.6% of planets fall
below, against 7.8% of false positives; none above, against 11.7%).

**Gaia stage.** New test on Gaia DR3 epoch radial velocities (`eb_guards.gaia_rv_binary_flag`): a
star that Gaia finds RV-variable (Katz et al. 2023 criteria) with a robust amplitude of at
least 20 km/s has a stellar companion. On TOI hosts with at least 10 Gaia RV visits it flags 9
of 761 confirmed-planet hosts (4 of them brown-dwarf or circumbinary systems) and 170 of 744
false-positive hosts; 65 of those 170 pass the RUWE and non_single_star gates. It is what
exposes TIC 189349514 (123 km/s), the one survivor of the S1–S59 sweep.

**Light-curve stage.** `vet_multisector_candidate` now evaluates every test and records all
verdicts, so each test could be measured on its own. On the 117 planets and 46 false positives
that reach the tests, four of them do not tell the two apart:

| Test (old gate) | Planets flagged | False positives flagged |
|---|---|---|
| Flux-weighted centroid moves by ≥ 4.5σ | 26% | 22% |
| Background in transit differs by ≥ 3σ | 21% | 11% |
| Odd/even depths on the stitched curve differ by ≥ 5σ and 25% | 1% | 4% |
| Deepest sector more than 2.5× the shallowest | 2% | 2% |

As gates they would remove 44 of the 115 planets that pass everything else and 15 of the 40
false positives: no information. (The last two rows read 10% and 7% for the planets until the
detrending was fixed; see 4.4, lesson 6.)
They are now reported as `warnings` and no longer reject (`WARN_ONLY_TESTS`). Causes found in
the planets: transit-timing variations and second planets in multi-planet systems (TOI-1136
fails the depth test for that reason), red noise in the centroid and background series, and
plain high SNR. None of the published pipelines uses these four as pass/fail tests either
(Kepler Robovetter, SPOC DV, LEO-Vetter: centroid tests are on difference images and pair a
significance with an angular offset; SPOC DV considered a depth-consistency test and never
implemented it).

What does separate them, in order of weight:

| Gate | Planets removed | False positives removed |
|---|---|---|
| Gaia RUWE ≥ 2.5, non_single_star, RV binary | 4% | 36% |
| Crowded aperture (CROWDSAP ≤ 0.80) | 11% | 27% |
| Recurring secondary dip (≥ 10% of the primary, or deeper than a planet can show) | 0% | 4% (11% of those reaching the test) |

The secondary test changed: the dip must now recur from orbit to orbit (a leave-one-out and an
odd/even-orbit test, so one transit of another planet, or a planet in a 2:1 resonance, is not
mistaken for a secondary eclipse), and a recurring dip counts when it is deeper, by 3σ, than the
largest occultation the planet could produce (`eb_guards.max_occultation_ppm`: albedo 1 plus a
dayside that keeps all its heat). That last rule is what removes the two eclipsing binaries
the earlier version passed in a 60-star trial (TIC 462785373: 1,270 ppm where a planet could
show 22; TIC 220479919: 800 ppm against 84). At phase 0.5, where a circular binary puts its
secondary, the dip needs 4σ instead of 5σ (4.4, lesson 10).

Also changed: sectors away from the ones the TCE was fitted to are re-centred on the transit
before measuring (ephemeris drift made transits look shallower there); a sector whose searched
epoch does not fit one period with the others is dropped instead of condemning the star; and
light-curve, Gaia, SIMBAD and MAST failures are logged as service errors, never as verdicts.

### 4.2 What the survivors look like

Among benchmark stars that pass every gate, size is the strongest remaining signal:

| Radius from the stitched depth | Confirmed planets | False positives |
|---|---|---|
| < 4 R⊕ | 50 | 5 |
| 4–8 R⊕ | 8 | 6 |
| 8–16 R⊕ | 50 | 25 |
| > 16 R⊕ | 7 | 4 |

A Jupiter-sized dip that passes everything is still a low-mass star or brown dwarf about one
time in three (photometry cannot tell them apart; radial velocities can). Gaia helps there:
of the survivors with usable Gaia RVs that show no variability, 93 are planets and 15 false
positives; without usable Gaia RVs it is 22 against 22. Treat a small signal on a star with
quiet Gaia RVs as the best case, and a giant-sized one on a star too faint for Gaia RVs as a
coin toss.

**These rates are for TOIs**, which a team has already selected. The stars the hunters search
are TCEs that team did *not* promote, so the share of real planets among their survivors is
far lower than in these tables.

### 4.3 Still open

* The SIMBAD gate and the 0.80 crowding threshold have not been benchmarked cut by cut.
* The hunters vet one signal per star, and they drop every star that already has a TOI. Most
  planet-like TCEs that are not TOIs sit on TOI stars at other periods (ExoMiner++, Valizadegan
  et al. 2025: 6,322 of 7,330 planet-scored TCEs matched a TOI); `wave3_toi_siblings` covers
  that case but has not had this benchmark treatment.
* A proper flux-weighted centroid test needs the centroid series detrended and a per-transit
  error estimate, as the odd/even test already has. The pixel test covers the same ground for
  the survivors.
* Two eclipsing-binary catalogues (Prša et al. 2022; Kostov et al. 2025) are looked up for the
  survivors by `tools/crossmatch_candidates.py`; Gaia DR3 `vari_eclipsing_binary` is not, and
  nothing is cross-matched in bulk before the light-curve stage.
* The crowding gate (CROWDSAP ≤ 0.80) costs 11% of the benchmark planets and is the fate of 14
  of the 31 signals of the second hunt that ExoMiner++ scores ≥ 0.5. A per-star treatment
  (depth corrected for dilution, then the pixel test) could keep them.
* A ≥ 4σ detection in two separate sectors cannot find a planet that only shows when all
  sectors are stacked (4.4, lesson 5: three of seven published candidates fail for that).
* The pixel test's peak significance should be summed over the PSF, not read from one pixel
  (4.4, lesson 8), and "on target" needs imaging at ≤ 2″ before it means "on this star".
* A Gaia "RV error too large for the magnitude" test for stars without Gaia's own variability
  flags (4.4, lesson 2).
* The `SEC_DEPTH_EXTREME` threshold (4.0) sits just above the largest value two confirmed
  planets reach (3.95; TOI-1136 with its transit-timing variations is one). It was set on
  this benchmark and has not been checked on a second sample.
* The T16 catalogue (Roth et al. 2026, ApJS 284, 19: 11,554 candidates from Cycle 1 full-frame
  images) is on neither ExoFOP nor VizieR as of 2026-12-13, so southern survivors cannot be
  checked against it.
* The other hunters (`angle3_tce_rescue/tce_rescue.py`, `wave3_s60_s99_tce/tce_rescue_s60_s99.py`
  and the older rounds) still carry their own copy of the two-point bridge of lesson 6 and a
  single-sector centroid. Only `tce_rescue_s60_s99.py` calls `eb_guards.tpf_verdict` and so
  inherits its stricter rules.
* The persistence gate (`NOT_PERSISTENT`; 4.4, lesson 9) rests on three benchmark planets, the
  only ones with a non-confirming sector near enough to judge. "No planet lost" is therefore
  weak evidence. Injecting transits into real non-confirming sectors would measure the loss
  directly.
* The same gate uses white-noise errors, which are 2-3 times too small, and so needs a
  threshold of 8. With the null-epoch errors of `lc_detrend.null_depths` the threshold could
  come down to about 3, and the borderline cases (TIC 104309232 at 8.2) would be decided.
* It judges only sectors within `OTHER_SECTOR_REACH` of the confirming ones. A star whose
  other sectors are all further away is not judged (TIC 349195106 and 143541371 passed that
  way and fail `tools/transit_depth_check.py --scan-period` by hand). Running the period scan
  inside the final stage for every survivor would close that gap; it costs one download of
  every sector of the star.
* The hunter looks at up to four 2-minute and four full-frame sectors per star. A star with
  more than that is judged on a subset, and the rest is only seen by the per-transit tool.
* Full-frame cutouts enter the pixel stack with the same weight as 2-minute transits although
  they are noisier (4.4, lesson 14). Weighting each transit by its noise would let them join
  every stack; until then they join only stacks without a verdict. The mode has been
  benchmarked on 8 stars.
* The centroid error is made from 200 resamples in the order the sectors arrive (4.4,
  lesson 17). Sorting the sectors and using more resamples would make a verdict near a
  threshold repeatable.
* `tools/pixel_injection_test.py` has been run on one star. Every ON-TARGET survivor should
  get one (5 to 20 minutes each), and the warning threshold `NEIGHBOUR_EXCLUDED_SIGMA` (3)
  was chosen with that one star's first 54 trials in view; it held on 134 further trial
  times of the same star (4.4, lesson 16), which is not the same as holding on another star.
* TRICERATOPS (Giacalone et al. 2021) would put a number on the false-positive probability
  of each lead. It needs the TRILEGAL web service, which did not answer on 2026-12-13.
* `lc_detrend.box_depth` now skips transits at the edge of a gap (4.4, lesson 15). The rule
  was written after one star's outlier and has not been checked on the benchmark.

### 4.4 What the hunts with these gates taught (2026-12-13)

The gates of 4.1 were tuned on TOIs and then run on every SPOC TCE table, twice
(`swarm_tess_planets/wave5_hunt_2026_12/HUNT_RESULTS.md`). Seventeen things came out of it. The
numbers in 4.1 and 4.2 are from the code as it stands after the first twelve; lessons 13–17
change the final (pixel) stage only and carry their own measurements.

**1. An uncatalogued TCE is mostly something the benchmark does not contain.** Every TOI is a
real astrophysical signal that a person has looked at. A TCE nobody promoted is usually
instrumental: a momentum dump, scattered light, or one glitch that a period search strings
into a series. Of the 219 signals that passed every light-curve test in the first run,
independent classifiers (`tools/crossmatch_candidates.py`, lesson 4) rejected 155 and accepted
11. Four guards now reject at values confirmed planets do not reach (`EXTREME_GUARDS_NOTE` in
the hunter):

| Guard | Rejects when |
|---|---|
| `ODD_EVEN_ALIAS` | the stitched odd and even depths differ by ≥ 60% at ≥ 5σ: the dip is in every other transit |
| `SEC_DEPTH_EXTREME` | the deepest confirming sector is ≥ 4× the shallowest, at ≥ 5σ |
| `BKG_EXTREME` | the background in transit differs from out of transit by ≥ 20σ |
| `NOT_UNIQUE` | one isolated event elsewhere in the light curve is ≥ 5σ and at least half as deep as the transit |

On the benchmark the planets' largest values are an odd/even difference of 48% (25% among
those that differ by ≥ 5σ), a depth ratio of 3.95 and a background of 16.8σ. The guards cost
1 of the 150 planets (`NOT_UNIQUE`) and remove 1 of the 128 false positives. In the second
run they are the only reason for 52 rejections; the classifiers reject 42 of those and do not
cover the other 10.

**2. Two near-identical stars found at half their period pass the depth and secondary tests.**
TIC 350021134 looked like the best find of the first run: 2.3% dips every 3.25 d on an M
dwarf, equal odd and even depths, nothing at phase 0.5, quiet RUWE, on target, ExoMiner++
score 0.57. Its odd transits arrive 9.5 minutes late against the even ones: it is an eccentric
binary of two similar stars with a true period of 6.50 d. `eb_guards.odd_even_timing_test`
measures that offset (each transit timed against the folded shape; Welch t-test between the
parities) and `ODD_EVEN_TIMING` rejects at ≥ 4σ and ≥ 2% of the duration. On the benchmark,
among the 98 planets and 45 false positives with at least three timed transits of either
parity, the largest value is 2.1σ and 1.6σ: the gate costs nothing there. In the second run it
rejects 2 of the 256 stars it could time (the other one, TIC 400166377, also shows a 114σ
secondary); the largest value among the 70 timed survivors is 2.4σ.

A *circular* twin binary has no timing offset and stays invisible to every light-curve test.
Two things can still expose it, and both are now written to the results:

* **Position in the colour–magnitude diagram.** `eb_guards.cmd_excess` compares a K or M
  dwarf's absolute G magnitude with an empirical main sequence (Gaia DR3 stars within 50 pc,
  BP−RP 0.95–3.45); two equal stars are 0.75 mag too bright. The hunter writes
  `CMD_TOO_BRIGHT` when the excess is ≥ 0.6 mag and ≥ 2× the main sequence's own spread,
  within 300 pc. **It is a flag, not a gate:** on the benchmark it marks 5 of 37
  false-positive hosts in range but also 5 of 66 confirmed-planet hosts (metal-rich and
  slightly evolved stars sit there too). Among stars that pass every gate it is 2 of 10
  against 3 of 51.
* **Gaia's radial-velocity error.** TIC 350021134 has 12.0 km/s from 10 visits, where a
  single star of that brightness has about 2. The RV gate of 4.1 needs Gaia's own variability
  flags, which faint stars do not get; a calibrated "error too large for the magnitude" test
  is still to do (4.3).

**3. SPOC falls back to the Sun when the TIC has no stellar parameters.** A star listed with
exactly T_eff 5780 K and R 1.0 R☉ has not been measured; its planet radius and duration test
mean nothing. The hunter now writes `STAR_PARAMS_ASSUMED(solar)`. Four of the 95 survivors of
the second run carry it. One of them, TIC 30733969, passes everything else: Gaia puts the star
at 1.7 kpc, so it is much larger than the Sun and its 2% dip needs a star-sized companion.

**4. Second opinions are cheap and should be read before anything is believed.**
`tools/crossmatch_candidates.py` looks each signal up in ExoMiner++ 2.0 scores, the ExoMiner++
training labels, TESS-ExoClass tiers and two eclipsing-binary catalogues, and reduces them to
one `second_opinion` word (against / agrees / mixed / none; benchmark numbers in the tool's
docstring). They cover 2-minute TCEs of sectors 1–88 only: "none" means not covered, not
clean. They are not a verdict either: TIC 350021134 scored 0.57.

**5. Other people publish candidates outside ExoFOP.** Three of the signals that reached the
final stage were already in a Zenodo dataset and one in a 2026 paper's appendix; ExoFOP listed
none of them. `discovery_pipeline/common/published_candidates.csv` records such lists and the
final stage reports `ALREADY_PUBLISHED`. The registry holds only what somebody found by
searching, so every survivor still needs a literature and web search by TIC number and by
every star name before it is called new.

That registry doubles as a blind recall test, because nobody tuned the gates on it. All seven
published signals are on the shortlist and pass the star gates; three pass the light-curve
stage. Of the four that fail, three have no single sector above 4σ (`NOT_2SEC_CONFIRMED`;
their best sectors reach 3.0–4.0σ) and one has a stitched S/N of 7.9 where 8 is required. The
requirement of a ≥ 4σ detection in two separate sectors cannot find a planet that only shows
when all sectors are stacked.

**6. The detrending was bending every long transit.** The trend is estimated with the transit
masked and the gap bridged. The bridge was a straight line between the two single samples next
to the gap; each carries the full noise, so every per-transit depth got a random error of
about half the point-to-point scatter (770 ppm where the data allow 170). Folded depths stayed
unbiased, but everything built on single transits or single sectors was far noisier than the
data: odd/even tests, the sector depth ratio, the two-sector confirmation.
`lc_detrend.bridge_masked` fits a local quadratic to the points around the gap instead.
Measured: injected 1,750 ppm transits come back with a scatter of 261 ppm per transit instead
of 768; on 14 confirmed planets the χ² per degree of freedom of the per-transit depths drops
from a median of 8.2 to 2.3. On the benchmark the light-curve stage then passed 115 of the 150
planets, up from 108, with the same 41 of 128 false positives (40 since lesson 10); the stitched odd/even warning
fell from 10% of the planets to 1% and the sector-depth warning from 7% to 2%. One lead of the
hunt had looked like a 1,750 ppm V-shaped dip of varying depth and was nearly dropped for it;
it is a flat-bottomed 900–1,050 ppm transit of constant depth. A measuring tool needs its own
injection test before its output is used as a gate.

**7. A depth needs an error measured on the same star.** Scatter/√N ignores red noise.
`lc_detrend.null_depths` measures the same box depth at epochs without a transit, in the same
sector; the scatter of those is the error. `tools/transit_depth_check.py` prints every transit
with that error, the χ² of a constant depth, how many transits are seen at > 2σ, and the
odd/even difference. It is the first thing to run on a survivor: it answers whether the dip is
there every time, which a folded curve cannot.

**8. The pixel test was wrong in both directions when transits are few.** The benchmark of
section 2 had measured it on stars with many transits. On the 156 benchmark stars that pass
every other gate (115 confirmed planets, 41 false positives) the original code called 13
planets off target and 60 on target. Step by step:

| Version | Planets: on target / inconclusive / off target | False positives |
|---|---|---|
| original, best sector only | 60 / 42 / 13 | 29 / 5 / 7 |
| + all 2-minute sectors stacked on a common sky grid | 65 / 38 / 12 | 31 / 5 / 5 |
| + peak taken from a significance image that distrusts tiny variances and thinly covered pixels | 90 / 16 / 9 | 34 / 5 / 2 |
| + small-sample significance, detected-source rule, folded estimate may not reject | 88 / 26 / 1 | 34 / 6 / 1 |
| + a single-sector stack too weak for a verdict calls in the other sectors | 93 / 21 / 1 | 35 / 5 / 1 |
| + full-frame cutouts for a stack the 2-minute sectors leave open (`--ffi-pixels`, lesson 14) | 96 / 18 / 1 | 34 / 5 / 1 (of 40) |

* **The peak has to be found properly.** On a sky grid of several sectors a corner pixel seen
  by two transits could score a significance in the thousands and capture the centroid
  (TIC 150098860: difference image within 0.05 px of the star, reported 4.6 px away).
  `eb_guards.stack_mean_and_snr` pulls each pixel's variance toward the image-wide level and
  ignores pixels that fewer than 60% of the transits cover.
* **A bootstrap over three or four transits understates its own error.** With the source on
  the target and a peak S/N of 2 per transit, the plain offset/error ratio exceeded 3 in 11%,
  7.5% and 5% of simulated stacks of 3, 4 and 5 transits. `eb_guards.offset_significance`
  (bootstrap scaled by √(n/(n−1)), Student-t per axis, two axes combined) brings that to
  1.5–3%, and the full verdict said "off target" in 0.3%.
* **A peak must be detected before its position means anything.** The brightest of 121
  noise pixels reaches about 3σ (median of 1,200 source-free stacks; one reached 5). Calling
  the source off target now needs a peak of 5σ; calling it on target needs 3.5σ, because the
  peak then sits at the one place where a source was expected (false "on target" for a source
  one pixel away: ≤ 0.3%; with no source at all: 0 of 1,200). Every far-off centroid the
  stack had given for a confirmed planet had a peak below 5. Power is kept where it matters:
  a source one pixel away at S/N 4 per transit is called off target in 65%, 87% and 98% of
  stacks of 3, 4 and 5 transits.
* **The phase-folded fallback** (fewer than three transits) called 6 of 24 confirmed planets
  off target. It may now pass a signal but never reject one.
* **One sector is often not enough.** A stack with a peak below 5σ or an error above half a
  pixel is joined by the star's other 2-minute sectors whenever they hold more transits. Two
  planets whose single-sector centroids sat 4 and 7 px away (peaks of 2.7σ) come out within
  0.2 px.

(One of the 41 false positives, TIC 120585579, on target in every version, is now rejected
before the pixel test by the rule of lesson 10. Without it the last row reads 34 / 5 / 1.)

What is left. The one planet still called off target is TIC 366484980 (0.63 px at 3.2σ from
12 transits in 6 sectors; a 290 ppm planet on a T = 9.2 star). The one false positive called
off target is the documented one (TIC 299780329, "centroid offset near TIC 299780330").
**"On target" means within about half a TESS pixel (10″) and nothing more:** eight of the
false positives that pass every other gate are known blends or background binaries inside
the same pixel (TFOPWG notes), and the test passes six of them and is undecided on two. The
peak significance is taken one pixel at a time from the scatter between transits, so it
understates a real source on bright stars (pointing jitter moves flux between neighbouring
pixels) and in stacks with one transit per sector (the star's image differs from sector to
sector): 9 of the 21 inconclusive planets have a peak below 3.5σ, one of them a 9,600 ppm
transit seen five times in five sectors. A significance summed over the PSF is the next step
(4.3).

**9. Two sectors that show a dip do not make a transit.** The hunter confirms a signal in the
sectors where it reaches 4σ and stitches only those. The sectors it examined that did not
confirm were never held against the signal. Seven short-period survivors of the second run
passed that way and are not there in the rest of their data. `tools/transit_depth_check.py`
measures every sector TESS has, with errors from the star's own light curve, and
`--scan-period` repeats that at every period the confirming sectors cannot tell apart:

| TIC | Period (d) | Depth in the confirming sectors (ppm) | Elsewhere |
|---|---|---|---|
| 198241258 | 0.775 | 171 (S79, S86) | 2 ± 3 over all 40 sectors at the best period; 38 sectors each consistent with zero |
| 349195106 | 1.640 | 145 (S10–S13) | 50 ± 4 over all sectors; −24 to −55 ppm in S95–S98 |
| 421335009 | 0.879 | 123 | 42 ± 7 over all sectors |
| 358153982 | 0.670 | 248 | 85 ± 13 over all sectors |
| 26545738 | 0.915 | 332 | 155 ± 21 over all sectors; a brightening of 388 ppm at the predicted times in S54 |
| 143541371 | 0.552 | 362 (S34, S35) | 183 ± 17 over all sectors |
| 143705205 | 1.385 | 353 (S65, S102, S103) | −11 ± 57 ppm in S38 and −117 ± 78 ppm in S11 |

ExoMiner++ rejects all seven (scores below 0.002 for five; the other two carry the label
"non-transiting phenomenon" in its training set). Several are pulsating stars whose minima keep step with a
period for a sector or two. Two things about measuring this:

* **An average over all sectors can hide it.** TIC 143705205 averages 314 ± 18 ppm over its
  77 transits, close to the 353 ppm of the confirming sectors, because the three sectors with
  the dip are the quiet ones and carry the weight. The per-sector table is what to read.
* **The period has to be allowed to move, but only for sectors far away.** A period fitted
  to two adjacent sectors predicts transits hours wrong a few years on.

The hunter now measures every examined sector that did not confirm, at the final ephemeris,
and writes `other_sectors`, `other_depth_ppm` and `other_missing_sig` (how many of their own
errors those sectors together fall short of half the confirmed depth). `NOT_PERSISTENT`
rejects at 8 (`eb_guards.persistence_verdict`). The errors are white-noise errors, which are
two to three times too small on real light curves (TIC 143705205: 15.9 with those, 4.9 with
errors from null epochs), hence the high threshold. Two rules came from getting it wrong first:

* Sectors further from the confirming ones than 1.5 times the span those cover are not judged
  (`OTHER_SECTOR_REACH`); they are listed in `far_sectors`. Without that rule the confirmed
  planet NGTS-14 A b (TOI-6821) was "missing" at 9σ: its three confirming sectors lie within
  300 days, and in sectors two to seven years earlier the transit sits 1.6 to 5.7 hours from
  the prediction.
* No search around the predicted time. A first version credited each sector with its deepest
  value within one transit duration, and passed the pulsators it was written for: a variable
  star offers a dip near any time (TIC 26545738: −388 ppm at the predicted time in S54, +419
  ppm at 20σ nearby).

On the benchmark, 5 of the 117 planets that reach the tests have an examined sector that did
not confirm, 3 of them within reach: the largest shortfall is 0.1σ. One of the 46 false
positives is rejected (TIC 357457104, 29σ; the secondary test rejects it too). That is thin
evidence that the gate is safe, and the reason it is set where only a signal that is plainly
absent trips it. On the 95 light-curve survivors of the second run it rejects 25, and a
26th that the phase-0.5 rule of lesson 10 rejects first. The other classifiers back it: of the
25, ExoMiner++ and TESS-ExoClass are against 21, have no opinion on 3 and are mixed on 1 (TIC
343177324, 21.5 d, score 0.31), and none of the 11 survivors they agree with is among them.
Of the 67 that pass, 33 had a sector to judge, 9 had only far ones and 25 had every examined
sector confirming. For the 9, and before any survivor is believed, run the tool by hand.

That 25 of 95 survivors fail where 0 of 3 benchmark planets do is the point of the test: a
planet confirms in nearly every sector looked at (112 of 117 benchmark planets have no
non-confirming sector at all), and what is left after the other gates mostly does not.

**10. A dip at phase 0.5 needs less evidence than a dip anywhere.** The whole-orbit secondary
scan asked for 5σ wherever it looked. TIC 220479919, an eclipsing binary with a 773 ppm
secondary where a planet could show 86, passed on the second run because the detrending fix
moved its secondary from 5.1σ to 4.8σ. A circular binary puts its secondary at phase 0.5
exactly, so a dip within ±0.02 of it is one trial and not hundreds:
`eb_guards.secondary_verdict` now takes 4σ there (`HALF_PHASE_MIN_SNR`), with the same
recurrence and depth rules as before. Measured before it was adopted: among the 117 planets
of the benchmark the strongest recurring dip in that window is 3.3σ, so it rejects none; it
rejects one more false positive (TIC 120585579: 406 ppm at 4.8σ where a planet could show
130); thresholds of 4.0 and 4.5 and windows of ±0.01 to ±0.03 give the same result. A version
that measured the depth at phase 0.5 without the recurrence test would have rejected the
confirmed planet TIC 55652896 on a single event. On the 95 survivors it removes three, all
rejected by ExoMiner++: TIC 220479919 (also listed as a false positive by Lastovka et al.
2026, arXiv:2610.28518), TIC 98802123 and TIC 198241258.

**11. A warning is a reason to look, with a local baseline.** The background and
flux-weighted-centroid warnings compare medians in and out of transit over a whole sector.
For the leads of the second run they were followed up transit by transit, each against a
straight line through the hours around it (raw SAP flux, background, centroid):

* HD 224762 (TIC 176218374) carried both warnings (−4.0σ and 5.1σ). Per transit, the
  background changes by −3 ± 8 ppm of the star's flux and the centroid by 0.1 ± 0.1
  millipixel: nothing.
* TIC 18018496 carried the background warning. One of its seven transits falls in a
  scattered-light episode (background up by 1% of the star's flux) and is the weakest of the
  seven; the depth rests on the other six, whose background changes by 0.05% at most.
* TIC 459928783 has a 3,478 ppm drop in PDCSAP next to one transit that the raw SAP flux does
  not show, at cadences flagged for a momentum dump. The correction made it. A dip that is
  in PDCSAP only is not on the star.

Splitting the transits into those with a quiet background and those without, and comparing
the depths, takes minutes and answers what the sector-wide statistic cannot.

**12. A second opinion at twice the period is still a second opinion.** SPOC found HD 224762's
6.64 d signal at 13.28 d in its S1–S46 search, where only two sectors with two transits each
existed, and ExoMiner++ scored that TCE 0.74. The cross-match looked for the candidate's own
period only and reported "none". `tools/crossmatch_candidates.py` now also reports a score at
2×, ½, 3× or ⅓ of the period (`em2_alias`, `em2_alias_score`) and the word `alias`. It is to
be read by hand: of the 28 light-curve rows that get it, 27 have an alias score below 0.1,
which says little either way, and one has 0.74. Published searches of other missions are
worth the same look: the ULTRASAT-field search of TESS data by Lastovka et al. (2026,
arXiv:2610.28518; tables on Zenodo, record 23504163) contains none of this hunt's survivors
among its candidates and one of them among its false positives.

**13. A service that does not answer is not an answer, and need not stop the hunt.** MAST's
search service (CAOM), which lists a star's data products, went from under a second to no
answer in 90 s twice on 2026-12-13, while file downloads, the TIC and TESSCut kept answering.
Three things follow:

* The files sit at fixed paths, so the search can be replaced.
  `discovery_pipeline/common/mast_static.py` finds a star's 2-minute and full-frame light
  curves on the static archive when the search fails; the hunter switches to it for ten
  minutes at a time and counts the stars it served (`static_fallback_stars` in the summary
  JSON; `MAST_STATIC_FALLBACK=0` switches it off). A 404 means "not there"; any other
  failure raises.
* One bulk job at a time. Two runs side by side drew time-outs that an earlier version
  counted as rejections.
* A star that a service failed is listed as not judged (`service_errors`) and the run says
  to re-run it. In the final stage of this hunt the Gaia archive dropped the connection
  for 4 of 67 stars, the best lead among them; all four were judged on the second run.

**14. Full-frame images can settle a pixel test the 2-minute pixels leave open. The sky has
to come out first, and they may not undo a verdict.** Most stars have 2-minute pixels in a
few sectors and full-frame images in all of them. TIC 394278368 has 86 transits in 2-minute
pixels (stack peak 2.9σ, INCONCLUSIVE) and 211 more in full-frame images. With `--ffi-pixels`
the hunter adds 13 × 13 pixel cutouts (TESSCut) of the sectors without 2-minute data.

* **TESSCut cutouts are not background-subtracted.** The first attempt put the source 134″
  from the star with a negative peak: the sky changes from frame to frame (scattered light
  swept sector 93's difference images by 260 e⁻/s) and the change does not cancel in
  out-minus-in. `eb_guards.subtract_frame_sky` fits a plane to the change of the faintest
  30% of the pixels in every frame and removes it, `remove_plane` takes what is left out of
  each transit's difference image, and `quiet_transits` drops transits more than twice as
  noisy as the median one (8 of 219 here). After that each of the six sectors alone puts the
  source within 0.6 px of the star and the stack of 297 transits peaks at 5.0σ, 0.6″ from it.
* **Benchmark** (`tools/benchmark_pixel_centroid.py --ffi`; 115 confirmed planets and 40 false
  positives that pass every other gate): 68 stars have sectors with full-frame images only,
  26 of them a stack that the 2-minute sectors leave too weak, and for 8 the cutouts added
  transits. Three planets went from INCONCLUSIVE to ON-TARGET (TIC 119292328, 53498154,
  40292751), none to NEB, and the median positional error of the 8 fell from 0.56 to
  0.38 px. Planets: 93 / 21 / 1 → 96 / 18 / 1; false positives unchanged at 34 / 5 / 1.
  (Run before the rule of the next point, which leaves alone the two of the 8 that were
  already ON-TARGET and stayed so; the tally cannot change.) Eight stars is a small sample;
  lesson 16 adds an injection test on the candidate itself.
* **Cutouts can be noisier than 2-minute pixels, and every transit counts the same in the
  stack**, so adding them can make a clear result worse (for TIC 394278368 they were no
  noisier; for the two stars below they were). In the hunt's first run with
  cutouts they joined every weak stack, 33 of the 67 survivors. Four INCONCLUSIVE stars
  became ON-TARGET, but two NEB verdicts that the 2-minute pixels had given clearly were
  lost (TIC 177285018: peak 7.5σ → 4.6σ; TIC 308153416: peak 16.7σ → 10.7σ and the
  positional error from 0.5 to 2.0 px), and so were three ON-TARGET ones. Cutouts now join
  only a stack that is weak **and** has no verdict of its own (`decided` in
  `_multi_sector_centroid`). Second run (`final_stage_ffi/`): cutouts in 28 stacks; of 27
  INCONCLUSIVE stars 5 became ON-TARGET and 22 stayed; all ten NEB verdicts stand; one
  ON-TARGET that rested on a single folded transit (TIC 432614162) became INCONCLUSIVE with
  four transits. Weighting every transit by its noise is the proper fix and is still open
  (4.3).

**15. A transit at the edge of the data is not a measurement.** `lc_detrend.box_depth`
compared the flux in transit with the flux on either side of it, and was content when all
of the comparison points lay on one side. The first transit of a sector, on a flux ramp
after the data gap, then measures the ramp: TIC 394278368's first transit of sector 64 came
out at 4,189 ppm (14σ) for a 280 ppm signal, and transits just after gaps accounted for
several more outliers. The depth is now NaN unless both sides have comparison points close
by (`BOX_MIN_SIDE`, half as many as there are points in transit, within `BOX_OUT_FAR`
durations). A list of single-transit outliers is worth reading before it is believed: here
it described the data gaps.

What the rule did to this hunt's leads (`tools/transit_depth_check.py`, before → after):

| Star | Transits | Mean depth (ppm) | χ² / degrees of freedom | Odd vs even |
|---|---|---|---|---|
| TIC 394278368 | 286 → 281 | 280 ± 20 → 261 ± 19 | 512 / 285 → 297 / 280 | 0.3σ after |
| HD 224762 (TIC 176218374) | 16 → 15 | 328 ± 28 → 306 ± 29 | 17.2 / 15 → 9.0 / 14 | 2.1σ → 1.5σ |
| TIC 322705950 | 8 → 6 | 928 ± 99 → 1,027 ± 115 | 9.5 / 7 → 2.8 / 5 | 1.3σ → 0.1σ |
| TIC 292547242 | 26 → 25 | 6,722 ± 268 → 6,756 ± 274 | 44.7 / 25 → 43.0 / 24 | 0.5σ after |
| TIC 18018496, TIC 459928783 | unchanged (7, 20) | 486 ± 70, 846 ± 66 | 5.6 / 6, 17.0 / 19 | 0.1σ, 0.5σ |

The transit it removed from HD 224762 was the deepest of the sixteen (626 ± 108 ppm), and in
two stars the odd/even difference shrank. A rule written after seeing one star's outlier
that then flatters two others deserves suspicion, so the candidate notes quote both figures.
The rule does not explain everything either: two neighbouring transits of TIC 394278368 in
sector 66 read −1,651 and +1,690 ppm (errors 403), with data on both sides.

**16. "On target" does not mean "not the star next to it".** The verdict says the centroid
fits the target. Whether it also rules out a neighbour depends on the depth, the number of
transits and how far away the neighbour sits, and it is different for every star.
`tools/pixel_injection_test.py` measures it on the star's own pixels: a dip of the
candidate's depth is taken out of the data at the star or at a Gaia neighbour, at times
when the light curve is flat, and the hunter's own pixel test is run on the result.

For TIC 394278368 (261 ± 19 ppm; neighbours of G = 18.5 and 17.4 at 12″ and 15″, 0.6 and 0.7
TESS pixels), 180 trial times each, with a dip of 270 ppm (240 ppm in brackets):

| Dip injected | ON-TARGET | INCONCLUSIVE | NEB | ON-TARGET without the warning below |
|---|---|---|---|---|
| nowhere | 1 (1) | 179 (179) | 0 (0) | 1 (1) |
| at the star | 175 (161) | 5 (19) | 0 (0) | 87 (83) |
| at the neighbour 12″ away | 80 (79) | 33 (49) | 67 (52) | 1 (1) |
| at the neighbour 15″ away | 51 (53) | 32 (50) | 97 (77) | 1 (1) |

A real dip of this depth is rarely lost and never called NEB. But a dip on the neighbour 12″
away is called ON-TARGET more than two times in five: the centroid lands part of the way
between the two stars, closer to the target than to the neighbour by the 0.25 px margin of
`localize_host`, and within 2σ of the target by its own (generous) error. What separates
the cases is where the centroid lies, not the verdict: in 129 of the 131 false passes at
270 ppm a neighbour was within three errors of the centroid; with the dip at the star that
was so in 88 of 175.

The two exceptions are one trial time, the same one that gives ON-TARGET with nothing
injected. There the 2-minute pixels alone hold a 3.6σ dip 4.8″ from the star by chance, just
above the 3.5σ an ON-TARGET verdict needs; the stack has a verdict, so no cutouts are called
in, and a dip injected at a neighbour on top of it is pulled back to the star. So the pixel
test does invent a weak source on the star about once in 180 tries (a noise peak in a weak
stack, the subject of lesson 17), and no false-pass rate in the last column can come out
lower than that.

The hunter now writes that number for every candidate (`tpf_neighbour_sigma`, with
`tpf_neighbour_sep_arcsec` and `tpf_neighbour_gmag`: the neighbour bright enough to make the
dip that the centroid rules out least, and its distance from the centroid in errors along
one axis) and adds the warning `NEIGHBOUR_NOT_EXCLUDED` to an ON-TARGET verdict when it is
below 3 (`eb_guards.least_excluded_neighbour`). The verdict is unchanged, so the benchmark
numbers stand. The threshold of 3 was set after a first run of 54 trial times on this star.
On the 134 trial times of the table that the choice had not seen, an ON-TARGET without the
warning came out of 65 dips on the star and 1 on each neighbour (64 and 1 at 240 ppm).

For TIC 394278368 itself the number is 3.2 (3.1 to 3.3 over the seeds of lesson 17): no
warning. In this test a verdict like that is 80 to 90 times more frequent for a dip on the
star than for the same dip on either neighbour; with one event in 180 trials the factor
could be as low as about 18 (95% limit for independent trials, and these share comparison
frames, and the two depths share their trial times). That is evidence, not proof: it is one
star, the margin above the threshold is thin, and the test says nothing about a companion
within 2″. A telescope that resolves the stars settles it in one night.

The trial times matter. They are two durations apart at the candidate's own period and at
sixteen periods up to 19% away, then a second set one duration from the first
(`trial_ephemerides`); a first version let three pairs of trials nearly coincide where a
trial period wraps around, which made 54 trials look like more than they were.

**17. The error bar of a weak stack's centroid does not know about the other 120 pixels.**
The centroid is anchored on the most significant pixel of the difference image, and its error
comes from resampling the same transits. When the real source reaches only 2–3σ in its own
pixel, one of the 121 pixels is often higher by chance; the resamples inherit that pixel,
the error comes out small and the offset "significant". Sector 13 of TIC 394278368 on its
own (34 transits, peak 3.0σ) puts the dip 4.1 px from the star at 3.7σ. The pixel it picked
holds −1.0σ in the other 263 transits, where the star's own pixel holds 4.7σ. Drawing 34 of
the star's 86 two-minute transits at random gives a centroid more than 2 px from the star in
95 of 300 draws, 47 of them with a significance above 3; 34 transits drawn from the star's
cutouts do so in 36 of 300.

This is the measurement behind the rule of lesson 8 that a stack with a peak under
`STACK_MIN_PEAK_SNR` (5) cannot say NEB and one under `STACK_MIN_PEAK_SNR_ON_TARGET` (3.5)
cannot say ON-TARGET, and it is why the sectors of a shallow signal are stacked before
anything is read from them. A per-sector centroid of such a signal should not be read at
all, in a plot or in a table.

The same error has a second, smaller weakness: it is made from 200 resamples, so it carries
about 2% of noise of its own (TIC 394278368's neighbour margin: 3.1 to 3.3 over 40 seeds),
and the resamples depend on the order in which the sectors were read. Two runs of the
injection test of lesson 16 on the same pixels, one from MAST and one from a saved copy that
listed the sectors in another order, gave the same images and a different verdict in 3 of
216 cases (in two of them an offset significance of 1.98 against 2.02, on either side of a
threshold of 2).
