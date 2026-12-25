# keplersingle: single dips in Kepler Kp 15-16.8, Teff<6000, non-KOI. script hunt.py -> ev.csv, done.csv
leads so far: KIC 7381977 BKJD 1496.045 0.21% 14h clean single, no KOI; KIC 10058021 BKJD 601.1 1.5% V (known list?)
Kepler part: 13633 of 46784 stars done (resumable hunt.py ev.csv 46784), nothing unlisted survived; both best (7381977, 10058021) are in Kawahara & Masuda 2019. Now K2 C15-C18 (k2.py): LaCourse & Jacobs single-transit list covers C0-14 only.
K2 lead: EPIC 204968719 C15 BKJD 3221.5 11% 17h single clean V/U
204968719: Gaia DR3 plx 0.68, G14.4 Teff~5000 logg 3.7 subgiant -> EB with ~1 Rsun companion, not remarkable
K2 good singles seen (w2,w3 png): 212694013 C17 .55% 1.5d; 250035266 C15 .65% 2.4d; 211892898 C16 .65% 2d; 251406241 C16 .25% 14h Kp10.4; 212652508; 249624646; many EBs
BEST: EPIC 251406241 C16 Kp10.4 BKJD 3273.26 0.25% 14h R*2.25 -> ~1.1RJ
251406241 = TIC 126321892, Gaia DR3 691334398575579264, G10.37 plx 4.24 RV32.5, R~2.25; not in k2pandc, LaCourse(C0-14), Yu C16 text, OjOS, VSG. TESS QLP S21,44,45,46,72 got.
212694013: LaCourse has C6 event 2409.1754 depth .71% 40.7h; C17 event 3382.99 -> dt 973.8 d. 211892898 similarly C5 2356.35 + C16 3298.92 dt 942.6
211892898: C5 2356.35, C16 3298.925, C18 3443.964 -> P=72.505 d (13 and 2 cycles) giant+M dwarf EB. K2-290c, HIP41378, K2-419 recovered blind = validation.
251406241 fit: t0 3273.228 k .0476 b .32 Rp 1.07+-.06RJ Pcirc 49(+21-13) d, coverage P>68.8 d. K2SFF and EVEREST both show .26%. Next: Gaia DR4 RVS epochs
GAIA DR4 RVS 28 epochs over 1886 d: const, chi2 28.3/27, K<~0.35 km/s (2s) => <~10-20 MJ circular phase-locked. RUWE 1.006, [M/H]+.38, Teff 5316 logg 3.86. Nearest nbr 2.5" G19.7 cannot make .26%. In no DR4 list.
null test: 6-12bin dips, mag<16.5, uncrowded: 36 dips vs 0 flipped (sn>12). ExoFOP: no TOI/CTOI/params for 251406241
FINAL: 1 lead 251406241; near misses in message
