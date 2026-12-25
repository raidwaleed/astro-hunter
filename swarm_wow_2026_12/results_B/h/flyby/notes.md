# flyby notes
- Topic already covered on DR4: Taylor 2026 RNAAS 10,376 (27 vetted <1pc, 440 unvetted faint, Zenodo 24853229 / 24995120), GitHub guillochon/gaia-dr4-ideas (100/300/600 pc + SIMBAD lit RVs), Zenodo 24885341, 24850995, 24773408.
- Plan: (1) redo DR4 RV search, compare with their lists; (2) vet the 440 with epoch RVs; (3) no-DR4-RV stars with tiny vt x other survey RVs.
- Taylor searched all 84M DR4 RV stars; I reuse that table rather than repeat. My new search: no-DR4-RV stars (flyby_c2.py).
- Vetting Taylor's faint (F) tier with |RV|<300, RUWE<1.4, d95<1.5 (16 stars): 4385937696925019264 (cat RV +223) has LAMOST z=-1.7e-5 => -5 km/s, a WD: DR4 RV false. 205635204411687168 (+198) sits 2.8" from a G=11.8 star with RV ~-4: contamination. High-|RV| faint flybys look spurious.
