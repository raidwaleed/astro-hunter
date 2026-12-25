# widepair notes
- PLAN: DR4 ultracool dwarfs (M_G>15ish) x DR4 WDs / planet hosts / BH+NS systems: common PM+parallax+projected sep; keep those with no usable DR3 astrometry; null = shifted positions.
- ESA async results are silently capped at 50000 rows (got exactly 50000 twice): split queries. GAVO has gaia.dr4lite (slow).
- pair.py/run2.py: WDxUCD first pass (partial sky, capped pulls): 20 pairs <50kAU, shift null 0 within 20 kAU. Need M_G>17 (true BD).
- run3.py planet hosts x UCD (null 0/6 shifts each): HIP 54597 (planet host) + DR4 5452634194009210112, M_G 17.24 (BD, ~L4-5), 51", 2026 AU  <- top so far. Also ASOI-00544 + M_G16.2; TOI-1203 + M_G15.8; G196-3B recovered (known).
- ESA jobs ABORT at ~60 s now: use narrow parallax bands, halve on abort (bands.py)
