# ulx notes
- 06:50 data: HEASARC xmmssc = 5XMM-DR15 (818,656 sources to Oct 2024, brand new), xmmstack has forced flux per observation. HECATE 204,733 galaxies.
  Match inside D25, outside nucleus (5" or 3 sigma), sum_flag<=1, point-like, ML>15: 3281 sources (null, galaxies shifted 3 R25: 984). L>1e40: 384 vs 210; L>1e41: 81 vs 39.
- known lists downloaded: Walton22, Tranin24, Bernadich22, Kovlakas20. New papers: 2507.14875 (Amato HLX), 2608.25620 (eROSITA ULX)
- 07:00 XMM per-obs variability (18,963 fluxes, 2327 sources): 31 vary >10x (2 sigma lower limit) at Lmax>1e39; null (4 shifted galaxy sets) 0. All known: AT2018cow (J161600.2+221603), ESO243-49 HLX-1, SN2023ixf, NGC55, NGC4631 X-4, NGC 5907...
- L>3e40 not in 4 lists: 40 (null predicts background ~100/208 for all). Soft odd ones to check: J232352.1+163842 (PGC071323), J023034.7-043724 (PGC009552)
- 07:08 Swift LSXPS (356,716) and CSC2.2 (432,713) matched to HECATE; cross-mission peak ratios in sx_real.pkl. Swift list is dominated by artefacts round bright AGN/clusters.
- CSC off-nuclear Llo>1e41: 43 (null 11.5), 9 not in lists. To look: J115326.2+105347 (PGC213897), J090137.1-641627 (ESO090-014).
- 07:15 XMM vs CSC >8x: 32 XMM-bright (4 unlisted), 47 Chandra-bright (10 unlisted); null 17/4, 6/4. To check: NGC7112 J214223.6+122949 (78x), NGC201 J003937.4+005109 (HCG7), PGC044990 J130219.8-154602, PGC006966 2CXO J015248.6-032658, IC342 2CXO J034654.3+675901 (1230x, supersoft, sig 5.6 only), ESO364-029, NGC1792 2CXO J050512.5-375820
- known: NGC7112 J214223 = SN 2001em; PGC213897 = SN 2020ywx; ESO364-29 ULX-1 (known, XMM 2025 campaign). LEAD to test: NGC 201 (HCG 7c) 5XMM J003937.4+005109: 6e40 in Dec 2004, absent in 2 Chandra obs Sep 2007.
- 07:20 NGC201 source REJECTED: Chandra 2007 sees it (9.3e-14; it fell just outside D25 in my match) = steady background galaxy/AGN 3" away. IC342 CSC flux = CSC artefact (photon flux 5e-6 inconsistent). PGC006966 = blue point source 1.5" away, likely quasar, next to bright Sy2.
  Lesson: check non-detections against the FULL catalogue, not only in-galaxy sources.
- 07:27 slew/eRASS1: nothing usable (slew = nuclei with 8" errors; 69 unlisted vs 5 null, all bright AGN/clusters). Ultrasoft cut: 8 real vs 5.75 null >1e40, hot gas in ellipticals. 
- Now vetting unlisted L>5e40: J165014 (PGC059087), J140532 (ESO510-061), J091432 (UGC4869), J065525, J232352, J023034, J114400
