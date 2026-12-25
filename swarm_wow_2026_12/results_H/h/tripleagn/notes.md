# tripleagn notes (started 07:24 UTC)
Data: DESI DR1 agnqso VAC v1.0 streamed (18.0M rows -> 5.06M flagged AGN/QSO rows, 15.8M galaxies/QSOs), SDSS DR8 galSpec, Milliquas v8 (1.02M), Liu+2011 J/ApJ/737/101 pairs.
Prior art: Painter/Dadiani/Palmese CMU poster 2026: 25 'pure AGN triplets' in DESI DR1 (<=50 kpc, 600 km/s; members not published). Dadiani+ 2607.27390 pairs. Deng+ 2601.04627 4 triplets+1 quad from Milliquas. Liu+2011: 39 triples, 2 quads, 1 quint.
07:36: FoF with strong classes (Seyfert BPT S/N>3 / broad / QSO): 27 groups>=3 at link 100 kpc,1500 km/s; null (z scrambled) 0,0,0. 200 kpc: 65 vs 4,4,0. Controls: J0849+1114 yes, Deng+26 5/5 yes.
Leads to view: 193.9484-3.6518 z.169; 199.829+1.5226 z.111; 274.047+42.659 z.0415; 139.501+4.4185 z.1565; 327.2023-8.7469 z.135; 240.489+49.038 z.246; 140.897-0.6255 z.239
07:39 images seen: rejects 274.047+42.659 (UGC 11185 = known dual+Voorwerp), 193.948-3.652 (Seyfert ratios in tidal tail = lit gas), 193.549+27.627 (blue knots), 199.829+1.52 (2 fibres on companion), 327.202-8.747 (one galaxy).
Keep: 139.5010+4.4185 (3 nuclei in line, 23 kpc), 240.4892+49.0377, 215.5005+32.2893, 262.7009+17.1672, 140.8968-0.6255, 342.1698+21.6362, 203.1358+3.4984
07:42 det.txt line fluxes. Best: E140 (140.8968-0.6255, three separate Seyfert-2 galaxies z=.2389/.2392/.2395, 78/92/121 kpc, dv 133 km/s). B240 (SDSS QSO pair member + companion 3.1"=12kpc with different ratios + radio elliptical at 104 kpc). F342 weaker. A139: companions lit/leak (line flux 36-64x below host). H206 = IRAS 13443+0802 known.
07:43 own line fits (fit.py, fits.png). LEAD B240: B1 = broad-line QSO SDSS J160157.53+490207.8 z.2465; B2 3.1" east z.2473 narrow only, no broad Ha => not leakage, log N2/Ha -.07 O3/Hb .84; B3 J160156.81+490232.2 z .2438, N2/Ha .31 O3/Hb 1.0, LoTSS radio. All SY by own fit.
LEAD E140: A(-.23,.58) B(-.35,1.06) C(.43,~.35-.76 Hb weak). eFEDS field -> check X-ray. F342 third member Hb 1 sigma: weak.
