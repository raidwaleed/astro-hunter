# L1P: prior claims, TIC 253137685 (Gaia DR4 6061439039372024320)

**1 VERDICT: weakened.** The low-mass companion is already a numbered official Gaia candidate, and the first TESS dip is already in a public automated table; I found nobody who linked the two, gave the 41.918 d transit period, or singled the star out.

**2 Numbers (hunter's value beside)**
Read from the DR4 archive, not refitted:
- Orbit: P 41.949+-0.024 d, i 87.7+-4.6 deg, e 0.155+-0.100, a_phot 0.2403+-0.0118 mas, significance 20.3. Same as hunter.
- Companion mass if dark: 89.8 MJ = 0.0857 Msun (hunter 0.089 Msun, ~93 MJ).
- Host mass: 0.465 (0.376-0.472) Msun (hunter 0.49).
My arithmetic: 89.8 MJ and 0.465 Msun at 41.918 d give a 0.240 mas wobble, matching a_phot, and K of about 7.8 km/s (edge-on, circular).

**3 Tests and boring explanations**
- This was a literature check: I did not re-examine the light curves, and there is no null test.
- Scan control: the same id/position search found the star in one real table (below), so it can find hits. Parquet files were not searched.
- "Not dark, but a fainter ordinary star": the official mass table allows M2 0.080-0.360 Msun with flux ratio 0-0.51, and gives only 0.017 for its low-mass-candidate probability. The DR4 paper's own classifier favours dark (p_dark 0.989, contamination 0.020). The claimed 1.1 RJ radius also favours dark; not verified here.

**4 Prior claims**
- **Low-mass companion: listed, not singled out.** Official table `gaiadr4.nss_orbital_alternative_validation_criteria_k1_a0`: **Gaia-BDASOI-01629**, m2_dark 89.8 MJ, strict sample yes, gold sample no. It belongs to the list "Gaia brown dwarf astrometric objects of interest" (30-100 MJ; abstract says 2,092 objects, my archive join returned 2,064) of https://arxiv.org/abs/2612.06171. The star is not named in the paper. Among the 2,064, 183 have inclination within 5 deg of 90, 32 of them with P < 100 d: an obvious short target list for other teams.
- **Edge-on orbit: listed, not singled out.** `nss_two_body_orbit`; masses in `nss_masses`.
- **First TESS transit: listed, not singled out.** github.com/eumemic/exoplanets, `results_public/all_signals_faint_t2.csv.gz` (139,231 signals, 84,863 stars; archive dated 3 Nov 2026): t0 1607.9466, depth 3.6%, 3.3 h, SNR 13.5, but P = 29.680 d. The hunter's event is at 1607.948. Nearly all the signal comes from one event (max_ses_frac 0.997); that period misses the S100 event by 9.7 d. It is absent from that project's vetted faint tables.
- **No hit** for the ids in: ExoFOP (no TOI/CTOI); DR4 exoplanet, planetary-transit, eclipsing-binary and RVS-orbit tables; VSX (60 arcsec) and ASAS-SN g-band variables via VizieR; Zenodo record search; 13 arXiv HTML texts and 13 PDFs (overlapping), including 2612.03385, 2612.15775, 2612.30798, 2612.37751, 2612.39110; web search.
- **No hit** inside the most similar public lists: 413 DR4 binaries eclipsing in TESS (zenodo 24923266), 176 long-period binaries (25305276), 23 eclipsing binaries (25226268), edge-on DR4 orbit "waves" (25316328, 25317066, 25317516), brown-dwarf/VLM transits (25304384), DR4 dip catalogue (25581101 main tables), gaia-orbit-transits v0.148 (25579765).
- The class is not new: e.g. TIC 5353180 b (zenodo 25254110).

**5 Failed or not done**
- Zenodo 25320278 and 24578562 (Gaia masses of TOIs): metadata would not load.
- 24436260 (TESS single-transit periods, 583 MB) and GaiaTessSLB (708 MB): over the size limit; for the first I scanned nothing.
- OpenOrbit (2612.30798): text only, not its data table.
- GitHub web pages refused access. My first probe also fetched codeload/raw copies of three repositories; I discarded them. I relied on Zenodo and on archives already in the shared folder, including the eumemic zip and skydex files; some of those zips are broken, so GitHub coverage is partial.
- `vari_summary` timed out. SIMBAD offline. TNS, NED and Planet Hunters Talk not checked.

**6 Probability**
(a) Real as described: 0.93, resting on the hunter's photometry, which I did not test.
(b) Unreported: transiting nature with the 41.918 d period, 0.85; low-mass companion, 0 (already listed).

**7 Wrong in the hunter's text**
- "125 light-years": 126 pc is about 410 light-years.
- "Already listed" misses Gaia-BDASOI-01629 with its published 90 MJ, and the public TESS signal row. "I found no mention of the transits" is therefore no longer true.
- Any write-up should say "the transit of Gaia-BDASOI-01629", not present the companion as new.
