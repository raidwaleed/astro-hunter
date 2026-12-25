Idea: Gaia DR4 orbits of late M/L primaries (M_G>10.8, plx>4) with photocentre orbit too big for a dark brown dwarf (<0.075) companion.
AMRF A=(a/plx)^3/P^2/M1 ^1/3. Standouts first pass: 4906032943405291776 (M7, dark 0.125), 1754992189121825664, 6805951244786192768, 4930283707442911872, 6079352901264334208 (M6 + dark 1.08, P127d e0.3)
Shortlist: 2179436456644102912 (M_G13.15, dark .122, 45 sig above BD limit), 6805951244786192768, 4906032943405291776, 1754992189121825664, 4930283707442911872, 6079352901264334208 (dark ~1.08, P127 e.3)
05:40 GAMS triage TAP (tap.gams-triage.org, gams_dr4.catalog_best) lists all orbits; the M_G>13.5 ones have status no_m1 = never classified. 2179436456644102912: AMRF .465(FLAME M1 .22), p_ms 0, p_tr 1.
Best "binary BD" set: 4906032943405291776, 6805951244786192768, 1754992189121825664, 2179436456644102912. M dwarf + >1 Msun dark: 1416559074116556032 5476577876477650944 45715567475322496 4864723329476755968 (in GAMS, p_ms=p_tr=0).
05:55 own fits to epoch astrometry reproduce all ten orbits (fit.py). M2dark: 2179..912 .122(.120-.123); 6805..768 .108; 4906..776 .125(.121-.129); 1754..664 .142(.136-.153); 6079..208 1.08(.93-1.15); 1416..032 1.83(1.72-2.33); 5476..944 2.4(1.8-4); 4571..496 1.36(1.19-1.62); 4864..968 1.18(1.15-1.59); 5449..464 1.339(1.317-1.353), P~3600-3700 e.67
None of the ten IDs in text of 2612.06171, 2612.15890, 2612.30798.
06:10 lum.py: single companion of any mass gives A<=.46, observed .52-.69 => needs pair, each ~.05-.08 Msun
FINAL: leads 4906032943405291776, 6805951244786192768, 2179436456644102912 (dark ~0.11-0.125 Msun companion: must be close pair, each ~.05-.085). 410 late-M good orbits, 7 >5 sigma above single-companion limit.
Dropped: 5449026524561550464 (already on Zenodo 25361232 + skydex), 1754992189121825664 (2MASS blended), 6079352901264334208 (halves disagree .97/1.58), M dwarf + >1 Msun ones low S/N and in GAMS.
