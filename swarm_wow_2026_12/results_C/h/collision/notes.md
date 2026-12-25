# collision notes
- IRSA TAP down (tunnel). Works: NOIRLab Data Lab query service (dl.py, documented anonymous access) for Gaia DR3 x AllWISE x CatWISE2020; NEOWISE single exposures via public S3 parquet nasa-irsa-wise (healpix_k5, years 1-11).
- Plan A: FGK dwarfs plx>2, G<15: CatWISE (2010-2018) W2 brighter than AllWISE (2010), redder W1-W2. Null: same cut with sign flipped (faders).
- Plan B: Gaia DR4 optical dimmers among FGK dwarfs -> NEOWISE check for later (2019-24) events.
- Branch C: Gaia Alerts dimmers on main sequence (17) -> NEOWISE. STANDOUT: Gaia20cmg = DR3 5332042022123062144 (134.45399 -43.21455, b=1.6, Vela), G 15.5->18.6, W2 10.1 (2016-18) -> 13.7 (2021-24): 3.6 mag IR glow vanished. Check YSO/outburst.
- NEOWISE S3 reader validated on ASASSN-21qj (recovers 2018 brightening).
- Gaia20cmg: Gaia alerts LC: 15.2-16.6 erratic 2014-2020, 18.8 flat since 2021; 2MASS J15.3 K14.4, AllWISE W1 14.07 (2010) => 2014-2020 OUTBURST of low-mass young star, not collision. Near miss / off-topic lead.
- Gaia20cmg is in KYSO, Pismis 5 cluster member lists, VMR Halpha star list (1994): known young star. A-branch at 1/3 sky: 22 picks, NEOWISE flat for all.
- Branch B: longeclipse/q1.csv (DR4 vari_summary dimmers) cut to FGK MS -> dimr.csv, NEOWISE via run5.py, table: v/bin/python tb.py dimr.csv 40
