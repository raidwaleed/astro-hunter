# flyby notes
- Topic already covered on DR4: Taylor 2026 RNAAS 10,376 (27 vetted <1pc, 440 unvetted faint, Zenodo 24853229 / 24995120), GitHub guillochon/gaia-dr4-ideas (100/300/600 pc + SIMBAD lit RVs), Zenodo 24885341, 24850995, 24773408.
- Plan: (1) redo DR4 RV search, compare with their lists; (2) vet the 440 with epoch RVs; (3) no-DR4-RV stars with tiny vt x other survey RVs.
- Taylor searched all 84M DR4 RV stars; I reuse that table rather than repeat. My new search: no-DR4-RV stars (flyby_c2.py).
- Vetting Taylor's faint (F) tier with |RV|<300, RUWE<1.4, d95<1.5 (16 stars): 4385937696925019264 (cat RV +223) has LAMOST z=-1.7e-5 => -5 km/s, a WD: DR4 RV false. 205635204411687168 (+198) sits 2.8" from a G=11.8 star with RV ~-4: contamination. High-|RV| faint flybys look spurious.
- Taylor F tier: 440 = 330 with |RV|>300 (spurious excess), 51 with 100-300, 59 <100; only 5 with |RV|<100, RUWE<1.4 & pass: 4613877211959795584 (0.37 pc,2.9 Myr ago), 1797625889926056448, 2803483762947226496, 2104272119476244480, 4801261751704385536. All already in his table; no outside RV found in VizieR (LAMOST/SDSS/DESI/RAVE/APOGEE).
- ESA archive aborts my big no-RV scan; NOIRLab, AIP, CDS all down; GAVO gaia.dr4lite async job running (flyby_gavo.py -> gavo_c2.csv).
- GCNS (DR3, 100 pc, VizieR) substitute: 113 stars with d_min*|RV|<40; many w/o RV. LEAD to check: DR3 729885367894193280 (162.3677 +25.6231, G20.4, plx 20.7, ultracool) SDSS RV -90 => ~0.3 pc in ~0.5 Myr. WD 1281410781322153216 (SDSS RV 36, needs grav. redshift).
- 729885367894193280 = SDSS J104928.24+253723.1, L1/L2 dwarf (Schmidt 2010): DR7 RV -90 not supported; DR17 z=+13+-7, Kiman 2019 RV +7.6, my line fits scatter around 0. => ~2-3.5 pc, not a lead.
