# merger notes
- OGLE bulge ECL catalogue was replaced Nov-Dec 2026 (Soszynski 2026): 698,939 ECL + 34,120 ELL, OGLE-IV photometry now 2010-2024. Streaming phot tar through s.c -> per-season phase of harmonic 2 (o3.bin, o4.bin; struct i4 id,i2 seg,i2 n,5f4 t,m,a2,ph,e) for C+ELL.
- O3 quadratic preselect -> 663 individual O4 files (sub4.bin); fin.py/sel2.py: 508 clean, |Pdot|>2e-6: 21 neg vs 8 pos. Next: O3 slope-vs-catalogue-P preselect (catches acceleration), then full stream o4.bin.
