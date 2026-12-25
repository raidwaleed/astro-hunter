# clquasar notes
- vari_agn half_range_g>0.6: 11761 sources. SPARCL + NOIRLab TAP down; DESI DR2 not public (401, left alone). SDSS SkyServer + DESI DR1 files work.
- Prior art: slopdealer AS-029 (all vari_agn, 85+12 list in sd/), Dennefeld 2601.14932 (Gaia alerts CLQ), Guo DESI papers, CLAS+ 2609.03232, Changing-state 2610.16982.
- 1930 sources (half_range>0.72, eta_e<0.015): pos.csv; DESI QSO cat match desi.csv (476); agnqso VAC stream s6; SDSS s4; Gaia epochs via bulk.py -> ep/
- cmp.py: SDSS vs DESI broad line comparison for 187 sources -> cmp.csv. Top: 1021790316200448256 (z .62 turn-on), 3897897024025174528 (z .06), 2497103640980999552, 2817129904839185920, 3878724874130417152, turn-offs 3900635976208951680, 4004948701625301120, 2444169543447699328
- STRONG: 1021790316200448256 = J094746.6+544955 z=.619: SDSS 2012 passive galaxy, DESI 2022 luminous broad-line quasar, Gaia +1.7 mag monotonic rise 2016-2020. [OIII] nearly absent in 2022
- J0947+5449 KNOWN (Wang+2024 ApJ ad94ed 'fresh quasar'). dropped; good recovery test
- Leads to vet: 3663023851224876288 (z .299 galaxy 2000 -> G=17.45 flare 2015 -> galaxy again DESI 2022: ANT/TDE-like?), 1781052916800650880 (z .185 post-starburst host, sudden 1.1 mag drop 2018), 1429644323344688256 (z .193 2.3 mag fade), 1202249002140094336 (z .42 rise), 2444169543447699328
