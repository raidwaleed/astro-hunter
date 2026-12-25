# ringgal notes
- Plan: ring = surface brightness rising again outward in aperture photometry, core redder than ring. Data: ls_dr10.apflux joined to tractor (Data Lab), Euclid DR1 MER aperture fluxes (IRSA).
- Known lists: JHMW (1735, zenodo 22284666), Zhang+2025 (8052, zenodo 16158149), Abraham+2025, COUGS-DESI (2989 polar), Yang&Li 2026 (30 Hoag). None are complete for r>17.5.
- 05:15 Data Lab and IRSA both very slow.
- 05:30 pipeline: dl.py (Data Lab sync chunks) -> sel.py -> ring.py (FITS sector profiles, scored.csv) -> sheet.py. Null: null.py scrambled sectors.
- first real ring: ls_id 10995330203000033, 7.56544 -22.40642, r_core 19.28, core g-r 1.46, faint ring radius ~7-8", complete. NOT in JHMW/Zhang25.
- 05:45 o1 = 7.56544 -22.40642 (ls_id 10995330203000033): photo-z 0.216+-0.010 (DR10), core g-r 1.45, ring g SB 25.7 at r=7-8", gap 26.7 at 4", ring g-r 0.52, S/N>25 in g,r; faint plume to SE to ~15-18". viz cone 6" empty (suspicious), PS1 cutout failed.
- 05:50 o1 companion: 18.2" NE, r=19.86, photo-z 0.210 (0.175-0.250) vs core 0.216 (0.196-0.233). Gaia DR4 2360609167997211776 G=21.28 (core extended). NED: only WISEA J003015.70-222423.0, no z. Not in COUGS atlas names, JHMW, Zhang25. VizieR all-catalogue cone unreliable = failed.
- 05:56 final: o1 only lead; near misses 158.40656+6.90298 (barred/ringed disc), 219.12146+1.51651, 176.00482+6.70984 (blend). see null.py
