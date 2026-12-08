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
| 6 | External checks **fail open**: a timed-out ExoFOP/NEA/Prša/VSX query was treated as "clean" | RNAAS draft says "absent from Prša EB catalog" — the query had timed out | **Fixed** in both TCE rescues; other scripts still open (see 3.1) |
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
Fixed in `wave3_multisector_tce` and `wave3_s60_s99_tce`; still to do in the round 2–5 scanners,
`swarm_verified/*` verifiers and `wave3_toi_siblings` (39 bare `except Exception:` handlers remain
under `swarm_tess_planets/` and `qlp_exoplanet_hunt/`). Cache the Prša et al. (2022) TESS EB
catalog and Gaia DR3 `vari_eclipsing_binary` locally so they never depend on a live TAP call.

### 3.2 Honest status tiers
Replace `VERIFIED` / `SUBMISSION_READY` with:

1. `CANDIDATE` — passed automated cuts.
2. `PASSED_AUTOVET` — passed all light-curve, centroid and catalog gates **with every external check answered**.
3. `HUMAN_REVIEWED` — a person inspected the SPOC DV report (all TCEs on the star), the TPF
   difference image and the per-transit light curves.
4. `FPP_VALIDATED` — statistical false-positive probability (e.g. TRICERATOPS) below threshold.

Only tier 4 goes to ExoFOP; nothing goes to RNAAS/Zenodo without an independent second check.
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
