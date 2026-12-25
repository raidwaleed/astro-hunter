ultracompact: Burdge&Householder 2612.20959 did LS on 1.64e9 DR4 sources (insensitive to narrow eclipses; equal-minima WDs not eyeballed).
Plan: BLS+LS on DR4 epoch phot of WDs in vari_eclipsing_binary(f>12)/short_timescale; confirm ZTF via SNAD API (IRSA LC API resets).
- DR4 vari_eclipsing_binary max frequency is 5/d: no EBs under 4.8 h in table at all. short_timescale freq max ~70/d.
- GF21 WDs (VizieR) with ExFluxErr>3, BP-RP<0.7, RUWE<1.6 dec>-28 (3993) -> ZTF (SNAD) LS running: zs.py -> zs.csv; look.py prints.
- ZTF recovers J0926+3624 (28.31), J1611+6308 (49.7), J0407-0007(35.4) blind. J0353+4315 (26.48m) & J0353+0956 (29.13/58.27) real but in 2608.19493 table.
- Open: Gaia 1650240032714843008 252.9652 +70.8867 P=29.231m, G17.95 M_G 10.07 amp 2.5% g=r. not in 2608.19493/2302.02802/2612.20959.
- TRAP: the "~29 min" signals (f=48+x) are aliases of day-long periods (VSX MGAB-V1231 0.792 d etc). Must compare LS power 0.05-22/d with high f. 4073369076865715456 (6.053m) = probably HG-BLAP-2 (Kupfer 2019, 363.16 s) known pulsator.
- 3239709705572840832 (74.281,+5.223) P=16.250m S=193 M_G 11.27: investigating
- LEADS: ASASSN-20hy (Gaia 4300742996226208128, 300.0995 +10.9135) coherent 61.3714/d => 23.464 or 46.927 min, dwarf nova => AM CVn or IP. Gaia 4565606963576569088 (251.566 +21.393) 47.663/d => 30.21/60.42 min CV. Near miss SDSS J1527+5437 36.50/72.99 min.
- 4565606963576569088: polar-like high/low states; 47.663/d is best fit as 3rd harmonic of 90.64 min => ordinary CV. dropped.
- ASASSN-20hy: ZTF dense nights MJD 58341-2 independently show ~60.3/d (23.9+-0.6 min) => real; alias 61.3715 vs 62.3742 open. Boring: intermediate polar spin.
- ASASSN-20hy: Gaia DR4 epoch phot (50 transits) picks alias 62.3742/d (S 10, 0.17% of random windows) => P=23.0865 min (or 46.173)
