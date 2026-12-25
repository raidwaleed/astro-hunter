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
