# diffuse: final report (07:24-07:56 UTC)
**Outcome: no extreme object survived. Three modest, unconfirmed candidates for cluster-rich diffuse dwarfs.** All three are already catalogued as galaxies; I found no published cluster count.

Method: own point-source detection on Legacy DR9 g,r,z cutouts (smooth galaxy light removed), counting compact, globular-cluster-coloured sources (20.8<g<24.4) within 1.5 Re against the local background. "Offset" = same count in random apertures in fields 4-6' away. S_N = clusters per unit luminosity, corrected for faint clusters with an assumed standard luminosity function; Poisson errors only.

## Leads
1. **SMDG1221577+281437** (185.4905, +28.2435) = [KK98] 121927.0+283109, NED z=0.0015, listed as an early-type dwarf by Paudel+2023 (J/ApJS/265/57), whose magnitudes imply ~15.7 Mpc (NGC 4251 / Coma I).
 - Re 16.8", g 18.06, 1.3 kpc (just under the 1.5 kpc UDG limit).
 - 6 sources vs 0.98 expected, Poisson p=0.004; offsets reach >=6 in 0.17% of 2400 apertures (max 6). N~7+-3, S_N~30+-16: high, but normal for cluster-rich dwarfs.
 - Images: smooth elliptical body with ~8 compact dots, no nucleus, in LS DR9/DR10; the brightest also in Pan-STARRS. Against: two sources are bluer than typical clusters, and the dots sit partly along one side.
 - Boring: foreground stars/background galaxies, or young clumps. P(real cluster excess) 0.75; P(unreported) 0.6.
2. **SMDG1110550+185852** (167.7291, +18.9811), Re 15.0", g 18.14. Paudel+2023 associates it with NGC 3607 (~21-22 Mpc): ~1.6 kpc, a UDG if so. No redshift.
 - 4 vs 0.52, p=0.002; offsets 0.6%. N~8+-4, S_N~20+-12.
 - Images: 3 clean point sources near the centre plus a fuzzier one, in LS and Pan-STARRS. Against: part of the LS field is noisy. P(real) 0.65; P(unreported) 0.65.
3. **SMDG2154099-500027** (328.5411, -50.0074), Re 8.2", g 20.20, mu0(g) 25.8. No distance.
 - 4 vs 0.20, p=5e-5; offsets 0 of 2400 (max 3). If at ~24 Mpc (pure assumption) N~10, S_N~150.
 - Images: very faint glow with several dots in LS DR9/DR10 and DES. Against: one of the four counted sources is 10.6" out, DR10 swaps one of the four for a slightly extended one, and redder objects lie beside them, so a background group is quite possible. P(real) 0.35; P(unreported) 0.7.

What would settle them: HST or Euclid imaging (are the sources round and barely resolved, or galaxies?), and a velocity for the galaxy and its two or three brightest dots.

## Refuted or not pursued
- SMDG1419418+030439 (4 vs 0.14, p=1e-5, five dots in a line): HSC and KiDS show elongated background galaxies.
- SMDG1232162+142010 (Virgo, 7 vs 1.6): fuzzy clump, probably background.
- SMDG2321394-125945: blue tadpole dwarf with a resolved g=20.7 knot at its tip; a known class.
- Among the strongest signals are Virgo/Fornax dwarfs: 1214114+155753 (10 vs 1.0), 1224477+085929 (9 vs 0.8), 0338209-362444 = FCC 212 (8 vs 1.3). Cluster surveys cover them; I did not check their published counts.

## Searched
- 2,555 SMUDGes galaxies: all visually accepted ones with Re>7.6". Smaller ones not searched.
- Controls, 7 set in advance: 2 of 7 recovered (DF2 13 vs 1.5; NGC5846-UDG1 11 vs 2.3). DF4 was weak (4 vs 1.5, p=0.07), VCC 1287 missed (7 vs 5.9), and DF44, DFX1, DF17 (Coma) missed because their clusters are too faint here. Unplanned: FCC 224 was recovered blind (8 vs 1.2). Of 7 other galaxies from the KiDS cluster-rich list (arXiv 2611.27441) that I had measured, 2 pass p<0.01. A non-detection here means little.
- Null: random offset apertures, 9,527 trials: p<0.01 in 0.20% (real 2.5%, 64 objects including the 2 controls); p<0.001 in 0.01% (real 0.66%, 17). So the excess population is real, but with 2,555 galaxies about 5 of the 64 are chance, and leads 1 and 2 are not individually secure.
- DESI DR1 dwarf VAC: 44 SMUDGes matches, 35 without a redshift in SMUDGes V. I looked for no nuclei in it.
- "No dark matter" (published velocities) was not searched. Bright nuclei: only noted in passing; SMUDGes VI covers them (and lists no nucleus for the three leads).

## Failed checks
Data Lab DESI tables (pool exhausted); Euclid DR1 at IRSA (time-outs, so coverage unknown); MAST for leads 1 and 3 (time-out; lead 2 answered, no HST/JWST); NED for lead 3; a readable VizieR all-catalogue search; no HSC at the leads. Literature search was by web and arXiv abstracts only, not full text.

Images: img/z1.jpg (leads, enlarged, several surveys), img/lead*.jpg (marked), img/z2.jpg (refuted chain).
