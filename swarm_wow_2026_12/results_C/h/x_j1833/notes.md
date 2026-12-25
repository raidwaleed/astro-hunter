# x_j1833 independent check (2026-12-25) started
- SkyMapper DR4 raw images (SIAP, img/, smss.png): 2017-05-25 (MJD 57898.63) ~10 exposures u,v,g,r,i: star absent as bright source; faint source at same position g18.58 r18.30 i18.31 v~19.5; all neighbours normal. 2016-03-26 normal, 2017-07-18 r=12.47 normal (57952.57), after that normal. smss.csv = per-epoch table.
- neowise.csv from S3 parquet (w.py). Gaia queue slow: a.py -> ep.bin, a.log
- NEOWISE (S3): visit MJD 57839.88-57840.86 (2017-03-27/28) W1 12.21->14.71, W2 11.50->13.12 monotonic, position within 0.5"; normal 57473 & 57647; normal again 58007.5. W2 brighter ~0.2 mag from 58204 on (10.9 vs 11.09), check controls.
- DECam NSC DR2: 46 meas 2013-2014 normal (g12.85), none in 2017.
- Gaia DR4 epochs (ep.bin; MJD=t+55197 BJD_TCB): 57675.5 12.461; 57832.868 12.745 (BP+.42); 57833.044 13.008 (BP 13.53 RP 12.32); 57867.10 18.657; 57883.28 18.685; 57883.36 18.674; 58055.8 12.440 normal. Event rows have phot_ccd_proc_flags=128 each CCD (check meaning).
- ASAS-3 asas3.txt 1430 good pts 2001-2009, max gaps 250 d, some single faint pts to check.
- Gaia EPOCH_ASTROMETRY (ea.bin, ea.py): along-scan residual vs star's own orbit during event: 57867.10 +0.4+-1.3 mas (PA145), 57883.28 -1.2+-1.3, 57883.36 +0.1+-2.3 (PA208): faint light is AT the star -> no swap with neighbour.
- ASAS-3: single faint points contradicted by same-night points / belong to 14.1 neighbour ID; no event in 2001-2009. TESS S13,66,93,104 (2019,2023,2025,2026): no deep dip (tess/, t2.py), blended.
- ASAS-SN skypatrol v2 port 9006 refused: FAILED CHECK.
