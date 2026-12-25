# farobject notes
- 8484 objects q>28 from shared SBDB; barycentric elements via bary.py/pop.py/rec.py. 2877 designated 2024+, only 26 with arc>200 d.
- Controls recovered in table: 2012 VP113, Sedna, 2015 TG387 (541132), 2017 OF201, 2023 KQ14, 2015 BP519 (768325).
- 2021 LA58 (5:1, q=56.6) already in LiDO paper 2610.19865 as 5:1: known. 2025 LS2 in 2608.04287: known.
- Own orbit fits (fit.py: barycentric Kepler, MPC ADES astrometry with floor 0.03") to 52 recent Rubin-era objects with 55-140 d arcs. Lead: 2026 DE92 q=52.1 [50.4,53.7] 1/a 0.99-3.07e-3 (95%), i=24.0, r=59; arc 126 d, 10 obs. JPL has no covariance (MPC orbit a=575). NOT named in 2611.38833, 2611.14330, 2612.01499, 2608.04287.
- CFHT MegaPrime gri 40 s x3 2016-04-05 covers 2026 DE92 predicted position 163.2854 +2.0098, 1-sigma 198" long axis (cadc.py). Full machine-readable table of 2611.38833 not obtained (404) = failed check.
- astroarchive.noirlab.edu: connection reset = failed check. Data Lab SIA works.
- Rubin sample precautions: 2608.04287 says 2 of 3 single-season a>100 collapsed.
- 07:37 DECam frames covering 2026 DE92 (Data Lab SIA): HiTS 2014-03-01..05 20x160 s g (field 161.43+1.68, 1-sigma long axis 252"), 2014-02-18 g,i 160 s, 2018-05-06/07/13 g,r,i 100-200 s; CFHT gri 2016-04-05 3x40 s. Table sia2.pkl. Attempting shift search.
- 07:42 stack.py/search.py: HiTS strips differenced against other nights and stacked along clone tracks; nulls = same search with flipped/rotated motion. valid.py/valid2.py: calibration of my short-arc fits on Rubin seasons of well-known objects. libr.py resonance test: 2021 LA58 5:1 93% of 30 clones librate 1 Myr (control ok). Screen stopped at ~24 of 184 objects.
- Calibration of short-arc fits: 4 multi-opposition 2025+ objects + 16 known TNOs using only Rubin seasons 60-135 d: all |z|<2, std(z_q)=0.8-1.0. So DE92 q=52.1+-0.84 is credible.
- HiTS CCD46 stack (20 epochs) clip 12: best 9.48 vs null max 12.64: nothing. Expected object S/N ~5/exposure, ~20+ stacked. Redo with clip 5, CCD45 pending.
- 07:50 CFHT 2016 strip: 1 uncatalogued source (163.33176 +2.01333, 23.57) REJECTED: visible in HSC DR3 image (static, by a galaxy) and its orbit prediction in HiTS 2014 is empty (20 epochs, S/N~0). 
- CFHT per-frame depth r~23.8; expected 23.25: no DE92 counterpart. HiTS CCD46 (61% of clones usable) best 5.98 vs null max 6.87, expected ~21: no detection.
- 07:53 *** HiTS CCD45 stack: S/N 16.0 at along -438.8", cross +2.0", 17/20 epochs >3 sigma on 5 nights; null (10 rotated/flipped motions) max 7.15. Probable real precovery of 2026 DE92 in 2014-03-01..05. In 2016 it falls on a bright-star bleed column (163.19) explaining CFHT miss. Refit in refit.py.
- 07:51 joint fit 2026 (10 obs)+2014 (5 nightly points): chi2 11.9/24, a=766+-6, q=50.84+-0.02, e=.9337, i=24.03. Predicts CFHT 2016-04-05 at 163.20132,2.00575 (+-1.1"); the earlier blind CFHT list already had an uncatalogued source at 163.20119,2.00566 (S/N 7.8, 23.56), 0.6" away. Independent instrument. Next: 2018 and 2014-02-18 DECam cutouts.
- 07:52 CFHT: source present in all 3 frames (S/N 9.6,7.4,7.9) 0.3-0.6" from the 2014+2026 prediction. Fit with it: chi2 16.7/26, a=765.1+-1.5, q=50.844+-0.005.
- 07:53 ALREADY REPORTED: Zenodo 25542628 (2026-12-22) "Linking Rubin 2026 DE92 to Giorgi's FMG1070 (HSC0254) and Extending the Observed Arc to 20.19 Years with CFHT". So 2026 DE92 is known, not new. (Correction: CFHT position is not on the bleed column; it was in the relaxed list.)
- Zenodo 25542628: a=762.64, q=50.853 for DE92 vs mine 765.1/50.844 = independent validation of my chain. 2026 HZ21 also has a Zenodo precovery record. 2026 EW147, 2026 FA47: Zenodo 0 hits, not in 2611.38833 tables.
- 07:57 trying EW147: 12 CFHT gri 40 s frames 2020-03-22, 03-24, 2021-05-04, 2022-06-22 (cadc_2026EW147.csv, ew.py).
- 07:59 EW147 CFHT: weak common peak along=-63.2",cross=-2.1": nightly S/N 3.0,3.4,5.3 (2020-03-22, 03-24, 2021-05-04); 2022 frames failed to download (failed check). Summed score 6.7 inside null range 6.2-9.8; testing min-over-nights statistic with roll nulls (ew2.py).
- 08:00 EW147 candidate: null (600 rolls) 2.0% reach min-stat 2.96; joint fit chi2 32.3/62 (from 26.2/56) a=415+-6 q=42.67+-0.03. Checking against 2022-06-22 frames (independent test).
- DE92 4 Myr, 50 clones (own covariance incl. 2014+2016): q 50.83-50.88, a 746-781, all stay detached.
- 08:01 EW147: predicted 2022-06-22 position is off the CFHT chips (400 NoContent), so no independent test. Peak is also fainter than expected (S/N 3-5 vs ~8 for r 23.85 at depth 23.8/frame). Weak candidate only.
FINAL: no unreported lead survives strongly. DE92 rediscovered blind but published 2026-12-22 (Zenodo 25542628). EW147 precovery weak (null 2%). FA47 (q 48.1 [46.3,49.6], i 49.5) worth follow-up, single 76 d arc.
Failed: astroarchive.noirlab.edu (resets), Data Lab TAP (pool), full resonance screen (24/184), ZTF/Pan-STARRS not searched (too shallow), SSOIS UI not used (CADC TAP instead).
