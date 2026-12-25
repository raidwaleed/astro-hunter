legacylens notes (start 07:23 UTC)
- Idea: Hsu+2025 already mined DESI-DESI pairs <3". Not mined: SDSS/BOSS foreground x DESI DR1 background (0-5"), via Data Lab q3c join (pairs.py -> dl/).
- known.csv: neuralens sheets (Huang/Storfer/Inchausti/Dawes), lenscat 1.1.3, Hsu, single-fibre VAC, desi-sl VAC, DR2 outlier list, UNIONS GLUE, Euclid Q1.
- 07:41 pull.py done: 3.78M SDSS non-star, 15.68M DESI DR1 non-star secure; 61,315 cross-survey pairs <6" with dz>0.01; 126,685 DESI-DESI pairs <7".
- rank.py cuts (red fg, zs>1.25zl, sep<1.8 tE from L-sigma, dchi2>25): 538 SDSSxDESI (468 with sep<0.6), 44 known lenses recovered blindly; null shift 40/-55/70": 600/503/547. DESI-DESI: sep>3: 6 (2 known); <3: 137 (95 known)
- 07:42 Resolved (sep>0.6) SDSSxDESI: 70 selected, 35 already-known lenses (blind recovery). Coincident (<0.6"): DESI says high z, SDSS says red galaxy at low z: coinc.csv (41) -> promising (bg emission lines dominating DESI redrock z)
- 07:47 Fetched 58 DESI coadd spectra (range reads). Most coincident cases = cosmic rays/CCD artefacts/low-z broad Ha. Real two-redshift systems unlisted in known.csv:
 237.4700-1.1365 (zl .277, zs .790 passive, 2.15"), 148.7019+19.4369 (zl .200, zs .980 Balmer/post-starburst, 1.60"), 7.6792+13.1116 (.226/.938 OII OIII 2.39"),
 11.2473+8.6061 (.163/.445 1.64"), 353.9711+25.4151 (.326/.709 1.2"), 122.5171+41.2728 QSO .679 (1.99"), 333.1666+24.1701 QSO 1.175 (1.54"), 7.8584+.4736 QSO 1.301 (1.51"), 210.3348+5.3333 QSO1.824 coincident with red gal .499, 230.0019+36.8125 (.745/1.382)
