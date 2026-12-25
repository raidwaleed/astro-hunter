# L5P: prior claims, TIC 389660193 (= LHS 3671 = 2MASS J21252625-4427355; DR2/DR3/DR4 6576980559641617280)

**1 VERDICT: weakened (novelty only).** The same signal is already public in a GitHub table at exactly twice the period, rejected there as a false positive. I found nobody who presents it as a candidate, or at 0.30015 d. I did not test whether the dip is real.

**2 Numbers (hunter / independent public listing)**
- Period: 0.300147 d / 0.600294799 d, half = 0.3001474 d.
- Epoch: the listed t0 (BTJD 1325.8595) and the hunter's T0 (2459000.2908) are 2247.00 cycles apart, agreeing to about 1-2 min over 674 d. Same signal.
- Depth: 339+-31 ppm / 591+-55 ppm, "secondary" 388+-57 ppm (box fit; vetting table 638 ppm, Rp 1.20 Re). The listing is deeper and its alternate dips differ by about 2.6 sigma, whereas the hunter's agree (309+-43, 371+-44). The D checkers should resolve this: unequal alternate dips would favour an eclipsing binary at 0.6003 d.

**3 Tests**
- Is 0.6003 d a common systematic in that public table? 12 signals lie within 1e-4 of it; 120 neighbouring windows average 10.1 (max 18). No excess.
- Searched by TIC, Gaia id, 2MASS, UCAC4 and position; by "LHS 3671" in web search, arXiv and 16 paper sources.

**4 Prior claims**
- Listed, rejected, not singled out: https://github.com/eumemic/exoplanets, `results_public/vetted_signals_faint_t1.csv.gz` (SNR 10.8; "inconsistent transit SNRs; significant secondary"; `known_status` = "new"), also `all_signals_faint_t1.csv.gz` (two rows at 0.6003 d). Absent from its candidate and follow-up tables. github.com/ahrazzle/exoplanets holds a copy.
- Star searched, nothing reported: Cloutier 2019 (arXiv 1812.08145, J/AJ/158/81) searched its sector 1 two-minute data, but only at P >= 0.5 d.
- Star only as a target or input row: shikharsehgal1/tess-gaia-dr4-candidates, paraschopra/tess-planet-candidates, dawnstrata/technosignature-search, ubunbun18/Astro_Transit_GPU, iangama/cosmos2; flare catalogues J/A+A/669/A15 (flare flag "No") and J/ApJS/281/52 (0 flares).
- Gaia DR4 official lists: only `vari_rotation_modulation`, best period 3.19+-0.15 d, FAP 8e-4, segments disagree (42, 8.5, 3.1, 3.3 d). Not in the DR4 transit, eclipsing-binary, exoplanet or orbit tables.
- No entry in:
  - ExoFOP page, TOI list, CTOI list; VSX within 30".
  - SPOC 2-min TCE tables: sector 1 and the 12 listed multi-sector runs starting at sector 1 (to s0001-s0096).
  - TESS-SPOC S68 data-validation file list (no TCE).
  - ExoMiner++ (Zenodo 15466293) and ExoMiner++ 2.0 two-minute and FFI catalogues (17707413).
  - RAVEN (19661443: vet, val and nsfp09 tables), also no RAVEN source within about 3'.
  - Sources of 16 papers, including 2612.26493 (30 K/M candidates), NEMESIS II 2611.21758, T16 2604.18579, 2610.42009, 2610.28518, 2607.23781, 2603.10247, 2602.23364, COUNTESS 2606.13789, 2612.35736, 2612.21965, 2612.10001. Only tables shipped with the source are covered.
  - TessHunter snapshot (23541981), GitHub code search, and the shared archive of about 190 GitHub/Zenodo downloads.
- Caveat: SPOC, Cloutier and T16 do not search below 0.5 d, so their silence says little about a 0.30 d signal.

**5 Failed or not done**
- T16 full candidate table (Dataverse 403). Its period floor is 0.5 d, so only the 0.6003 d alias could appear.
- Full machine-readable tables of NEMESIS II (not yet released) and 2602.23364 (not fetched).
- QLP TCE list (not looked for). Planodia (Zenodo) has no deposit for sectors 1, 28, 68, 95 or 105.
- SIMBAD (offline), NED, ADS not checked. MAST product list for TESS-SPOC S68 timed out; the bulk script was used instead.
- GitHub code search does not index compressed or large files, so another table like eumemic's could be missed.

**6 Probability**
(a) Real as described: about 0.55, not tested here; two independent searches find the periodicity, but planet versus blend or binary is open.
(b) Unreported as a candidate at 0.30015 d: about 0.85. Signal wholly unlisted: 0 (it is listed).

**7 Errors in the hunter's text**
- "50 light-parsecs" should be 50 parsecs.
- "Alternate depths agree within 1 sigma" is true of the hunter's data, but the public listing shows a 2.6 sigma difference; this should be stated.
- The star's name, LHS 3671, and the DR4 rotation entry are missing.
- "Absent from SPOC TCE" should carry the 0.5 d search limit.
- The eumemic finding itself is correct. Fair wording: "listed at twice the period and rejected; we argue the rejection came from the wrong period".
