# wobble (asteroid moons), notes
Known: Gaia team arXiv 2612.04628 searched all DR4 (per window <=10 d, P<10 d): 718 objects in gaiadr4.astrometric_satellite_detections. Also Liberato 2024 (DR3), 2026 (FPR, 2605.22702). They say multi-window coherent combination with geometry is beyond scope.
Mine: phase-coherent fit over 5.5 yr: transit-mean al_orbit_residual x distance = u_AL.(A cos + B sin) + phase-photocentre term; P 0.4-120 d. wob.py/fit.c/run.py. Nulls: window time scramble, transit shuffle.
Controls: Arecibo 1.3738 d (known 32.97 h) first peak; Broederstroom 1.9936 (1.993) first; Schlesinger 2.3938 second; Schober 1.7755 (1.7696) alias; Menzel 1.380 (known 2.63/2=1.315) no.
Added window-offset variance to fit (removes within-window correlated noise): Schlesinger 2.3938 now top. Bulk sample cut after first files: number>1000, >=55 transits, median G<18.7 (first ~2700 objects had >=28 transits).
Recovered blind with official period: 16394, 1343, 1264, 1106, 1250, 11911, 1010... 
12308: P 5.0724 d (121.7 h), L24 had 114.07 h as lower bound; NOT in DR4 official list. 11949: 4.455 d, FPR double-trend list only.
Extra test (not used in selection): circular 3-D orbit fits as well as free ellipse for controls + 12308, 11949, 16394.
LEAD 1 (2751) Campbell, D 6.9 km, rot 2.747 h: P=2.1970 d, lp -7.51, 2nd peak -4.83; window scramble 0/60; leave-windows-out CV gain +19,+13,+32 (null 12 scrambles median -39 max -7.6), circular orbit ok (chi2 207 -> 80 free, 85 circular), amp 2.76+-0.34 km. In no list (DR4 718, L24, F343, FPR trend, Johnston). Not even in FPR 60k windows.
(26471) Tracybecker known binary recovered blind 1.6405 (1.637 published).
NEW LEADS (no list at all): 14379 P1.9571 CV gain +30 (null max -2.7), folds same P 1.00, circ chi2 91 = free 91; 6051 P3.0897 CV +50-60 (null max .7), 1.00, 96=96; 14254 P1.6378 CV +35-48 (null max 15.6), 70 vs 76; 2751 CV +13-32.
Failed CV: 6901, 8427, 4182, 5953, 10671, 1804 (period ambiguous; wobble likely real but P not secured).
Population null (2921 unlisted objects, windows time-scrambled): lp<-6.5 & gap>2.5: real 3, null 4 -> lp/gap cut alone does NOT separate. Need CV + circular on null passers (chain.py).
Deep null (window scramble+window sign flips), exponential tail, times 8441 objects searched: 6051 -> 0.04 expected false alarms; 14379 -> 27; 2751 -> 10 (NOT significant globally). 6051 best lead. 16326 P=64.1 d rejected: Gaia 63 d precession. 1735 P=12.6 h = rotation (photocentre).
1741 Giclas: P 5.8114 d, CV gain +75 (null max -21), folds .94, circ 225 vs 214, amp 1.98 km. Pravec+2019 (1901.05492) suspects satellite from dips 2015 x2, 2018 x1, no period. Own null z 6.2; tail expectation 7.8 false in lp alone. 
ZTF: no eclipse dips seen in 6051/14379/2751, very few points at conjunction in season (4 within 6 deg for 6051): not constraining. 
14254: tail 3.2 expected false alarms on lp; gap never matched in 1092.
FINAL ranking: 1) 6051 P 3.0895+-0.0004 d amp 2.1+-0.2 km, sep ~44 km (rho 2), size ratio ~0.27; 0/3563 scrambles as good, tail x 8441 = 0.04-0.24 expected false. orbit pole ecl (266+-15,-2+-12) vs DR4 spin axis (107,17)->antipode (287,-17), 26 deg apart (chance ~10%). ZTF Prot 2.9387 h, TESS Prot 2.9388 h; no eclipse seen, not constraining. 2026-12: Sun in orbit plane now (+-12 deg pole error => season uncertain), elong 78 V~17.3, opp 2027-04-07 V~16.3.
2) 14254 P 1.6378, tail x 8441 = 3.2, CV strong (+43), circ ok; diameter unknown; amp 3.2 km needs large D (>~11 km); ZTF not analysed.
3) 1741 Giclas: wobble; suspected binary in Pravec 2019, dips 1.0 d apart disagree with P 5.81 (events every 2.9 d); P unstable when best windows dropped.
Control pole: Arecibo mine (278,58) vs published (267+-6,63+-3).
Failed/not done: Fink failed twice then answered; Johnston 'other reports' page parsed no numbers in brackets (checked = 0 entries!); LCDB notes, DAMIT, CBET, occultation lists not checked; arXiv API answered only first query.
lead_transits.parquet has transit data of leads; res_*.csv all results; look.py conf.py cv.py rob.py tail.py scripts.
CORRECTION: Johnston "other reports" page had parsed as 0 entries (failed check). Re-read properly (1206 rows): 6051 IS listed as suspected (Manzini & Behrend, 2021 Jul 07, lightcurve shape, no period, no separation). So 6051 = suspected companion, first orbital period/orbit here. 1741 listed as "refuted" (Oey & Groom 2018) though Pravec 2019 still suspects. 14254, 14379, 2751, 5434 not listed there. 12308, 11949 listed (Liberato).
6051: orbit pole puts Sun in orbit plane ~2021-04 (pole error 12-15 deg => season uncertain by ~2-3 months); search-result text gives observation date 2021-04-09. Predicted conjunction 2021-04-09 15:50 UT +-0.15 d, but conjunctions come every 1.54 d so the time match alone means little.
Behrend/Manzini source page NOT read: cdrcdl.org returned an anti-bot wait page; I then tried URL variants, www host served it, copy was overwritten, not refetched. obswww.unige.ch did not answer. Light curve itself unseen.
