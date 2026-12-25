# diffuse notes
- 07:24 start. SMUDGes V (J/ApJS/267/27, 7070) downloaded. Method: Legacy DR9 tractor PSF sources, GC colours, <1.5 & <3Re vs annulus; sample.csv 1349 (Re>10 or Re>8 & cz<4000) incl 7 controls.
- DESI DR1 extragalactic-dwarfs VAC x SMUDGes: 44 matches (smudge_desi.parquet), 32 with no earlier cz.
- Known work: 2608.24991 KCWI 44 SMUDGes (Disco Ball SMDG0038365-064207 is GC rich), MATLAS HST 2408.03311.
- Tractor catalogues FAIL on controls (GCs on UDGs become extended shreds; DF2 4 vs 3.4). Switched to own detection on Legacy DR9 g,r,z cutouts (img.py, ana2.py): DF2 13 vs 1.46 bg inside 1.5Re, NGC5846-UDG1 11 vs 2.3 recovered; DF4 4 vs 1.5 weak; Coma (DF44,DFX1,DF17) too far; VCC1287 7 vs 5.9 not.
- 07:33 first 644: real 10 at p<1e-3 (1.55%) vs null 0.05%. Leads so far mostly Virgo/Fornax; field: 1112158+164515, 0132342-065851. KiDS paper 2611.27441 lists 24 GC-rich UDGs (exclude/controls)
- 07:37 Images seen: FCC 224 (0339328-314732) recovered blindly = control. Good looking field ones: 0338435-231802, 1110550+185852 (3-5 GCs), 1221577+281437 (6), 0224034-212353 (3). Second fetch: Re 7.6-10 (1213 more).
- 07:46 Best: SMDG1221577+281437 (6 vs 0.98 in 1.5Re; 8-10 compact by eye, seen in LS+PS1), SMDG1110550+185852 (4 vs .54), 2154099-500027 (4 vs .18, g20.2, DES too). 1232162+142010 Virgo (7 vs 1.6, may be bg clump). Now NED/VizieR/lit checks. 2347 of ~2560 done; null 7851 trials p<1e-3 1 vs real 14.
