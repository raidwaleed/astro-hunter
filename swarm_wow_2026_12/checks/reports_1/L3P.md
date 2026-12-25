# L3P: prior claims for TIC 324851034 (unconfirmed candidate)

**1 VERDICT: survives.** No public report of the April 2026 dip was found in any list, paper, or repository I could read; several places it could be reported were not readable.

**2 Numbers.** Not re-derived (prior-claims check only). One caution on the hunter's mid-time, BTJD 4157.2135: the MAST QLP page says barycentric times are wrong from the second half of S99 to the end of S104, and still marks S103 as not redelivered. If the time came from QLP files it needs re-correction (my estimate: up to about 8 min). Depth and shape are unaffected.

**3 Tests**
- Searched for the TIC number, Gaia DR3/DR4 id (the same number), and 2MASS name; most file searches also covered position. The scanner found a known star (TIC 231864125) in a repository that contains it.
- Boring explanation, passing asteroid: a [Dec 2026 study](https://zenodo.org/records/25523172) flags 92 of 185 community single-transit candidates in its development sample, 9 of 152 in its later sample. For this star it is untested here: SkyBoT gave 403 and JPL 502. The hunter's on-target difference image argues against it; the D checker should test it.

**4 Prior claims**

Listed, not singled out:
- Gaia DR4 `vari_rotation_modulation` (the only hit among the DR4 result tables queried).
- [Green+2023](https://doi.org/10.1093/mnras/stad915) ellipsoidal-binary search, table 2 (all input stars): score 0.000, so not a candidate. The hunter did not mention this.

None:
- ExoFOP target page: no TOI, CTOI or planet parameters. Full TOI (8,198) and CTOI (5,139) lists: nearest TOI host 28 arcmin away.
- VSX (18 Oct 2026 version), TEQUILA, TESS OBAF: no row within 10 arcsec.
- Zenodo search on all three identifiers: 0 records.
- [Lone QLP transits, S1-105](https://zenodo.org/records/25266241): closest competing search, but limited to TESS magnitude <12.5; this star is 13.41.
- [Flicker, S103 anomalies](https://zenodo.org/records/23992463): 12,995 light curves; star absent from its files.
- Other Zenodo files read: ASTRA-EXO 6.0 (25424238), 24881625, 24842222, 24547891, 24094643, 24726072, 25304384, 25439756, 25112916, 25225868, 25446210, plus files other agents had shared.
- GitHub: skydex, munimtechnologies, eumemic/ahrazzle exoplanets, and about 190 other TESS/Gaia repositories pushed since May 2026: no hit.
- [AdirBuskila/exoplanet-hunter](https://github.com/AdirBuskila/exoplanet-hunter): single-transit search of S99-108 with one promising star, name withheld. Its cut is Teff <=3900 K; TIC gives this star 4066 K, so it should not be this one.
- arXiv full text, no identifier: 2610.24882 (S27-60), 2604.18579 (T16, Cycle 1), 2502.07542, 2603.22597 (RAVEN), 2608.01101, 2604.09254, 2612.39263, 2612.37751, 2612.39110, 2401.10072. Most predate or exclude S103, so their silence says little. Large tables hosted elsewhere were not all opened.
- Web searches: nothing on this star.

**5 Failed or not done**
- SIMBAD (offline), NED (query rejected), TNS, GitHub code search (403).
- Planet Hunters TESS Talk: one web search only, pages not read. This is the likeliest place for an informal report.
- Private QLP/TOI team vetting lists: not public.
- Not scanned for size: mountainsaxena/planet-hunt, carldr/tess-transiting-planet-search, theosteige/astra-exoplanets, nasa/ExoMiner, franpoz/SHERLOCK, kzhu2099/Exoplanets, mason-cao. One repository returned 404. Images and files over the size limit were not searched.
- helemysm/singletransiters repository (S27-60) not opened.
- Planodia (Zenodo): the 22 sector records the search returned do not include S103; their files were not opened.
- arXiv: one of six listing queries got 429.

**6 Probability**
(a) Real as described: about 0.85, resting on the hunter's evidence, not tested by me. "Planet-sized" is less secure than "real dip" because a blended eclipsing pair is still allowed.
(b) Unreported publicly: about 0.88. Privately known to a TESS team: quite possible, since a 2.5-3% dip is easy to see.

**7 Hunter's text**
- No false prior-claim statement found. "No claim found" holds for what I could check.
- Add Green+2023 and the S103 timing caveat.
- Several papers cited as "not listed" could not have contained an April 2026 event, so they are weak evidence of novelty.
