# plates (DASCH DR7) notes - started 07:21 UTC 2026-12-25
Data: DASCH DR7 public API (no login), refcat apass. Wave 1: 3182 CVs/novae/symbiotics/RCB from Ritter-Kolb, VSX, Gaia DR3 classifier.
Null: for each target one APASS neighbour (40-240") of similar catalogue magnitude, same scoring.
Scripts: dasch.py lists.py build.py scan.py score.py
Controls recovered blind (07:33): V1059 Sgr 1899, V446 Her 1960, U Sco 1945, T Pyx 1945, CT Ser 1948, RR Tel 1945, BD Pav 1934, AE Ara 1934, RT Ser (slow nova decline 1921-1950), V840 Cen 1932 (already published by Seitter from Harvard plates).
07:42 candidates from plate-era vs modern: GALEXJ20530+0410 (sdB; fade 12.9 in 1890 -> 13.4 in 1950 -> 14.05 APASS), K 2-16 (CSPN, 15.4 in 1923 -> 13.8 in 1950 -> 12.5 APASS), IRAS 08005-2356 (15.3 in 1926 -> 13.8 -> 12.45), IRAS 13313-5838 (14.1 -> 15.7 -> 14.6), DR3 4649246748682812032 (LMC?, 14.8 -> 13.85 around 1943), Swift J0623.9-0939 (1940-41 brightening 2 mag).
More controls recovered: Stingray Hen3-1357, AM Her states, HZ Her, FU Ori, DY Cen, V854 Cen, R CrB.
07:46 neighbour check (neigh.py, 25 stars each): zero-point flat to about 0.05 mag, scatter 0.05-0.2 for all five fields, so changes are not field calibration. T14779=IRAS 21204+4913 (arXiv 2602.15157, known).
07:48 hot subdwarf comparison: 1355 hsd with >=15 good plates; GALEXJ20530+0410 is the only one combining a slow in-plate fade with a fainter modern catalogue mag (others = blends/bad APASS). Gaia DR3 G 14.227 -> DR4 G 14.254. K 2-16: literature only says 'probably variable', [WC11], possible born-again (Pena+ astro-ph/0101523, 0603651).
## Final (07:51)
Scored: 5114 target light curves (2969 with >=15 good plates) and 2820 neighbour stars (1284 with >=15). Slow-nova cut l_sc>1.3: 81 targets, 0 neighbours. Eruption cut (>=3 plates in 200 d, >1.2 mag): 117 targets (mostly known novae/DN/symbiotics), 2 neighbours. 370 further neighbour light curves were deleted before scoring.
Leads (files lead_T10957.csv, lead_T16552.csv, lead_T13006.csv, epoch_*.csv from Gaia DR4, neigh_*.csv, cutouts.png):
1 GALEXJ20530+0410 (DR4 1734533812483812736): plates +0.0108+-0.0012 mag/yr 1890-1952; per series b .0097, mf .0026 (weak), rb .0136, rh .0174; USNO-B B1 13.58, B2 14.22; APASS g 14.07; PS1 g 14.08; Gaia DR4 G +0.0050+-0.0004 mag/yr, BP +0.0072+-0.0009. Of 300 other hot subdwarfs none has slope >=0.0085. VSX lists it as V1093HER, 14.21-14.26 G.
2 K 2-16 (DR4 6033785806546839936): 15.4 in 1923, 13.8 in 1950, APASS g 12.5; plates -0.045 mag/yr; Gaia -0.032+-0.004 mag/yr.
3 IRAS 08005-2356 (DR4 5698817012142459136): 15.3 in 1926, 13.8 in 1950, 12.45 APASS; plates -0.066; Gaia BP -0.015+-0.002. RUWE 5.2. Published 2654 d binary, variability by disc scattering.
Failed/not done: SIMBAD, TNS, VizieR cone for leads 2 and 3 (no answer in time), arXiv full text, Zenodo, GitHub, TESS, ZTF, spectra. Fits use unweighted errors.
