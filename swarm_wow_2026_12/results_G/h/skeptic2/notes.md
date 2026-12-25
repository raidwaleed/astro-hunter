# skeptic2 notes
08:00 A: ALREADY A ROW in OpenOrbit v2.4 (arXiv 2612.30798, table opened on caltech.box.com by range requests; control Gaia BH1 found, P 185.44): 120581932685904128 flag ok, P 129.800+-0.084, e .112, i 50.8, a0 .4796+-.0119, plx fitted 1.261, bias-corrected 1.3255, f_m .375 (.436 uncorrected). Not among the 45 BH candidates. E (3379522027909476352): NOT in OpenOrbit (bracket verified).
08:03 A own refit (fitA.py): blind astrometric peak 129.82 (chi2 23 vs next 207), RV-only peak 129.73 (12 usable nights); joint P 129.816+-.059 e .133+-.018 K 24.73 a1 .375+-.012 alpha 1.010+-.058 (0.96 with bias-corrected plx) f(true a1)=.415+-.040, .369+-.038 (photocentre, corrected plx). M2=1.42[1.28,1.56] for M1=1.2.
Not in text/tables of 2602.05421, 2405.09825, 2612.15890. 
C: Geier 2022 (J/A+A/662/A40) lists SDSS spectrum sdB Teff 24825 logg 5.28 RV -170; VSX lists as V1093HER-type (from Gaia DR3 VS), no period.
08:09 lcan.py (own): B P .2700685 T0 2852.17222 prim 20.3+-.6 ppt (box +-4min) sec 7.7+-.7, null phases sd .63 max 1.1; cos2 -.93, sin1 .59+-.13. C P .2608474 T0 2602.81952 prim 9.7+-.6 sec 2.6+-.56 (null sd .46 max .87) cos2 -1.47 sin1 .62. D P .249075 T0 4075.0793 prim 15.3+-.6 sec 5.7+-.6 cos2 -1.48 sin1 .86.
Zenodo 25314674 = D only (TIC 162583323, P .2490915, "possible HW Vir-like"). No Zenodo hits for B or C ids.
SDSS spec 2540-54110-159 of C: Balmer RV -185+-5 in 3 sub-exposures. LAMOST MRS 848316182 of B (2020-11-01).
08:10 C: the Dec 2006 SDSS sub-exposures fall at TESS-ephemeris phase .19-.32 (+-.012), i.e. at predicted maximum approach, and the Balmer RV is -185: independent support for the orbit.
B: difference image (own): target pixel fits best in 4/4 sectors (chi2 116/188/134/181 vs 259/403/182/288 for the 12.7" star); offset 2-7".
08:13 B: LAMOST MRS coadd: broad Halpha absorption (EW ~4-5 A outside a narrow nebular/sky core with [NII],[SII]), no Mgb/Ca/Fe: a genuine hot star.
A: L~23, R~7.5 Rsun, logg 2.8-3.03 -> M1 1.0-2.2 (centre 1.4-1.7). Inner pair 2x0.7 gives 0.9% G light, ratio .98; 2x0.95 6%, ratio .90: NOT excluded by ratio 1.01+-.06 (.96 w/ corrected plx). Single MS 1.3+ gives ratio <=.75: excluded.
08:14 Gaia DR4 epoch G (own, gep.py): B 3 points in eclipse, depth 1.81,1.57,1.72% at P .2700687, shuffle p .0025 (resolved, undiluted, so target). C 5 in eclipse .5-1.3%, p<.0025. D 2 in eclipse, p .10 (P poorly known). B Gaia cos2 +.03+-.28 vs TESS -.93+-.15.
E: hunter id ...352 does not exist in DR4 (float rounding); right id 3379522027909476480. P 53.447 K 34.4 reproduced (24 nights, chi2 15 vs next 892). Not in OpenOrbit either. Gaia teff 6690 vs LAMOST 5280, vsini ~33.
A: LRS 2014 RV -99.45, zero point -5.5 (50 stars same spectrograph, scatter 4.6) -> -93.9 vs orbit -80.5: ~2-2.5 sigma off. TESS 8 QLP sectors: no eclipse/periodic dip (best BLS SNR 10 at 12.98 d vs 7.7 flipped; not significant).
08:17 C ZTF (831 pts g/r/i): 10.5+-2.1 mmag at the TESS-predicted primary phase (4.9 sigma, null phases max 2.2); no secondary (0.7+-2.4). ZTF for B: timed out twice (NOT DONE).
A MC: M2 = 1.41 [1.15,1.68] for M1 1.2+-.2; 1.57 [1.22,1.90] for M1 1.5+-.3 (RV a1). Photocentre with corrected plx: 1.33 / 1.49. A massive WD is allowed.
Worters+2026 (2612.11861) table read in full text (362 TICs): B, C, D absent.
VERDICTS: A already_known as an orbit row (OpenOrbit v2.4), signal reproduced, dark companion likely but inner pair 2x0.7 not excluded. B survives. C survives (best). D weakened: period/eclipse already on Zenodo 25314674, WD reading is new. E weakened: period reproduced, wrong DR4 id, nature unclear.
