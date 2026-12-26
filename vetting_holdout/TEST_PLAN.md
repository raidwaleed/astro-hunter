# Held-out test of the vetting gates: frozen plan

**Status.** This version is frozen from the publication date of the archive (Zenodo) that contains it. Without that archive
it is a draft: being in the repository freezes nothing. When it was written (2026-12-25, amended 2026-12-26), no held-out
star had been scored with these frozen gates. An earlier hunt had judged 801 of them with earlier rules (section 3).
The scripts for diagnostics D2 and D3 were not yet written; neither can change the verdict on H1-H4.

**Question.** Do gates tuned after four withdrawn candidates work on stars that played no part in the tuning, and
what does passing them mean?

## 1. What is frozen

- **Code:** commit `164637ddd9802f5240aa293b85675c4ecfa34e61`. `lock.json` holds the SHA-256 of 15 code files: 13 with
  thresholds, search or benchmark logic, as in that commit, and the runner and analysis script in this archive. It also
  holds those of 137 public input files.
- **Settings:** `DEFAULT_CUTS`, the sibling check, and every constant as in that commit. Environment overrides unset.
- **Stars:** `holdout_manifest.csv`, SHA-256 `b2d3963600385126a5928708e534fca5750591f60a88f9b18b835f9d2e969be9`, drawn by
  `build_holdout.py` with seed 20261225. Two independent builds gave the same file. The planet and
  false-positive labels are in `toi_labels.csv`, because the public list changes daily.

A bug found after the freeze may be fixed only if it is described in a deviations log and results are given **before and
after** the fix. No threshold changes.

## 2. What has already been seen

| Data | Used for tuning? | Role here |
|---|---|---|
| 1,213 planet and 911 false-positive TOI stars, catalog cuts | Yes, all | None left to hold out. Report as in-sample |
| 150 planets and 128 false positives, light-curve stage | Yes. The 128 are **every** false positive that got that far | Excluded |
| 811 planets that pass the catalog cuts and that no plausible draw sampled for the light-curve stage | No (light curves) | **Held out, H1** |
| Eclipsing binaries and noise signals in the manifest | Not as labels; some were met in Wave 5 (section 3) | **Held out, H2, H3** |
| Undecided TOIs (PC) | No | **Prospective set, section 6** |
| Upside-down test, 3,000 stars | Gates were fixed beforehand | Enlarged, D1 |
| Neighbour injection, TIC 394278368 | Yes, set the 3σ warning | Excluded from H4 |

While preparing this plan on 2026-12-25 the existing benchmarks were rerun on the already-used TOI labels, and held-out
stars were counted. No gate was evaluated on them.

## 3. Held-out sets

| Class | Stars | Source | Notes |
|---|---|---|---|
| EB | 3,058 | Prša et al. 2022 (2,939), Kostov et al. 2025 (119) | 721 are listed by SPOC at **half** the true period, the error behind two of the withdrawals |
| NTP (noise, "non-transiting") | 11,195 | ExoMiner++ 1 labels | The population the TOI benchmark lacks |
| PC | 3,389 | ExoFOP | Not scored against a label now |

Known flaws, to be stated in the paper:

- **Wave 5 met some of these stars.** The manifest flags 25 EB and 776 NTP stars whose light curves it judged; 3 and 89
  survived its first pass, and four guards were set after reading those survivors. They stay in, because removing
  survivors would remove the hardest cases. H2 and H3 are also reported with every flagged first-pass survivor **counted
  as passing**, even if a later rule rejects them, which is the worst case. H2 must hold there too. H3 cannot: 89 of 11,195
  already puts the upper limit at 1.005%, and at most 88 passes are allowed. So for H3 the worst case is reported beside
  the result and does not decide it, and a pass on H3 may not be called independent of Wave 5.
- **NTP labels are not truth.** 1,017 binaries were left out because ExoMiner++ calls the same signal NTP. H2 is repeated
  with them included, as a description only; `build_holdout.py` identifies them, and that script is not yet written. The labels also rest partly on SPOC measurements that our gates use, which favours us.
- **Planets are easy to recognise.** They are TOIs, bright and well studied. Recall on them is an upper limit for new signals.

## 4. Confirmatory tests

Four claims, each with a two-sided 97.5% Clopper-Pearson interval (Bonferroni over four one-sided tests at 5%).
Unit: one star, one signal.

| | Measured | Previous (in-sample) | Claim holds if |
|---|---|---|---|
| **H1** Planets kept by the Gaia + light-curve stage | All 811 unsampled planets | 115/150 = 76.7% | lower limit ≥ 70% |
| **H2** Eclipsing binaries that pass catalog, sibling, Gaia and light-curve stages | All 3,058 through the catalog stage, then the first 400 survivors in `run_order` | about 4.4% (TOI false positives) | upper limit ≤ 8% |
| **H3** Noise signals that pass the same stages | All 11,195, then every catalog survivor | never measured | upper limit ≤ 1% |
| **H4** Dips on a neighbour called ON-TARGET **without** the `NEIGHBOUR_NOT_EXCLUDED` warning | 40 stars (below) | 1/180 per neighbour, one star | upper limit ≤ 5% |

If H2 needs the cap of 400, its rate is the product of the two stages, and its limits are the products of the two exact
limits at half the error rate each (conservative). Trials on one star are not independent, so the H4 upper limit is the
larger of a bootstrap over stars and an exact limit at the effective number of trials, with a within-star correlation of
at least 0.05. (Changed before the freeze: the first draft used the bootstrap alone, which reports no uncertainty when
nothing fails.) `run_holdout.py` runs the stages, `analyse_holdout.py` applies these rules, `tests/test_holdout.py`
tests both.

**Power.** H1 with 811 planets: 98% if the true rate is still 76.7%, 81% at 75%, 14% at 72%. H3: over 99% at a true rate
of 0.1%, 75% at 0.5% (computed for 3,000 stars, so conservative).

**H4 stars.** From H1 stars that pass every gate, in an order shuffled with seed 20261225: the first 40 with a Gaia
neighbour within 42″ bright enough to cause the dip, at most 14 in each depth band (< 500, 500-2,000, > 2,000 ppm). Run
`pixel_injection_test.py --trials 60 --ffi`, up to two neighbours. Also report how often a dip on the **star itself** is
ON-TARGET without the warning; it was 87/180. A warning that is always on would pass H4 and be useless.

**Rules.** A service failure is `UNKNOWN`, never a pass or a rejection: retry three times on different days, then report
the count, and the result with all of them counted against us. If over 5% stay unknown, the test is not finished.

## 5. Descriptive results (no pass or fail)

- **D1 Upside-down and shifted light curves.** 15,000 Wave 6 stars, seed 20261225, frozen `gates.py`. Report false alarms
  per 1,000 stars against 284/55,539 for the real data, and separately under 10 d (105/55,539). Before: 15 upside-down and
  12 shifted passes in 3,000. This is the paper's main evidence on what "passed every gate" is worth.
- **D2 Cost of each fix.** Leave one gate out at a time; planets lost and EB/NTP removed **only** by that gate. The sibling
  check is shown separately for the 721 half-period binaries.
- **D3 Established tools.** LEO-Vetter and TRICERATOPS on the first 100 planets, EBs and NTPs of the light-curve stage,
  default settings, versions recorded before running. Compare on the same stars. We may well lose; report it either way.

## 6. Prospective test

Run the frozen catalog, Gaia and light-curve stages on all 3,389 undecided TOIs **now**. Publish only the SHA-256 of the
verdict file, and keep the file. Open it on **2027-12-25** and score the stars that TFOPWG has judged since. Nobody can
have tuned on answers that did not exist. It is not needed for the first submission.

## 7. What each outcome means

| Outcome | Paper |
|---|---|
| H1 and H2 hold | Methods paper: measured cost and benefit of the gates |
| H3 fails | Same, but no reliability claim for unpromoted signals, and the abstract says so |
| H4 fails | "On target" is described as "within half a pixel" and nothing more |
| H1 or H2 fails | Case study: gates tuned on familiar stars did not generalise. The failure is the headline |

Every result is published, including failures. No outcome supports "AI causes false positives": there is no
comparison group. The gates may not be called new either; most have precedents (Kepler Robovetter, SPOC DV, LEO-Vetter).

## 8. Before locking

- [x] Which planets were used on 2026-12-13? The list was lost; `recover_used_planets.py` repeats the seeded draw. TOI 6105
      became a confirmed planet only on 2026-12-21. Without it, the draw contains all 8 planets the roadmap names from that
      benchmark. One star may since have lost its label, so H1 leaves out **251** stars: every one that any draw
      consistent with those 8 would contain (`used_planets.csv`, `h1_exclude` in `lock.json`).
- [x] Wave 6 star table for D1, lost with its pickle: rebuilt by `build_wave6_table.py` for 55,538 of the 55,539 searched stars.
      Radii agree with the published planet sizes to 0.35% on all 16,580 stars where that can be checked, and all 15
      published upside-down passes come out again. `d1_stars.csv.gz` is the sample of 15,000.
- [x] Runner and analysis script, tested **on already-used stars only** (`used-FP`, `used-planet`). False positives: 41 of 129
      pass, against 40 of 128 published (the extra star also has a planet label). Recovered 150 planets: 114 pass, against
      115. Neighbour step: 3 stars, 8 trials each; too few to say anything about H4.
- [x] The author reviewed the four limits in section 4 and kept them as written (2026-12-25).
- [x] Changes of 2026-12-26, before any held-out star was run; the author approves them by publishing this archive. No limit
      changed. (1) The H3 worst case is reported, not required: as first written it could not be met whatever the gates did.
      (2) The code now counts every flagged star in the worst case; it had left out those rejected at the catalog stage.
      (3) `toi_labels.csv` replaces a download that would no longer match its hash. It gives the same 251 exclusions and the
      same 811 planets for H1. (4) H4 is refused while a chosen star has no result; it had been skipped in silence.
- [ ] Commit, push, and archive on Zenodo or OSF for an independent timestamp. Record the DOI here and in `lock.json`
      (`"frozen": {"archive_doi": ..., "date": ...}`). Until then `run_holdout.py` refuses every held-out star.
- [ ] Only then run H1-H4, once.

## 9. Deviations

None yet.
