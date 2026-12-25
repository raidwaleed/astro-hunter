# deadgiant: three unconfirmed candidates, one spare (finished 07:59 UTC)

## 1. DESI 39628517834491113 = WISEA J152902.35+314129.8 (RA 232.2598, Dec +31.6916), z = 0.597
Massive compact post-starburst with a fast cool outflow.
- FastSpecFit logM* 11.25; strong Balmer absorption; [OII] EW 1.2+-0.5 A, no [OIII]; W2/W1 not AGN-like.
- Mg II rest EW 11.3+-2.2 A, centre -1350 to -1400 km/s, reaching about -1900 to -2200. Fe II 2600 also absorbed (4.7+-1.6 A).
- Second DESI spectrum (bright program), much noisier: Mg II again blueshifted, S/N 4.7, centre -800 (doublet fit) or -1170 (EW-weighted) km/s, [OII] 3.7+-1.0 A. Agrees on the outflow, not on the exact speed.
- Images (Legacy, SDSS, PS1): round, compact, isolated; Legacy r_e 0.38" = 2.5 kpc; small blue residual at the centre.
Null: Mg II fit S/N 6.4; same fit at 35 wrong wavelengths, max 3.7 (bright spectrum: max 3.4).
Boring: a new member of the known class (Tremonti/Diamond-Stanic/Davis). LoTSS source 2.2 mJy at 144 MHz: radio AGN or hidden star formation, so "shut down" is NOT proven.
Listed: DESI; SDSS/BOSS spectrum 4723-56033-0475 (z 0.59699); NED (6 references, not read); LoTSS DR3. Web search for the name: nothing.
Settle: read the 6 references and BOSS spectrum; deeper near-UV spectrum; HST size; CO/far-IR. P(real) 0.85, P(unreported) 0.6.

## 2. DESI 39627688951942606 = WISEA J031800.78-035858.6 (49.5033, -3.9829), z = 0.782
- logM* 10.95; Balmer series H10-Hgamma; [OII] EW 0.8+-0.5 A (SFR below ~2 Msun/yr before dust); no [NeV]/[OIII]; W1-W2 = 0.1 Vega.
- Mg II EW 10.5+-1.0 A, almost black, centre -850, edge about -1200 km/s: centre is below the 1000 km/s asked for.
- Images (Legacy, PS1): point-like, faint one-sided red residual; 0.20" = 1.5 kpc in DR11 only, unresolved in DR9/10.
Null: S/N 14.9; 29 wrong wavelengths, max 6.4.
Boring: hidden low-ionisation BAL AGN, since Fe II 2600 is absent. Listed: DESI rows, NED WISE name without z. P(real) 0.85, P(unreported) 0.8.

## 3. DESI 39633384086964395 = WISEA J123254.62+593937.8 (188.2276, +59.6605), z = 0.195
Relic candidate like NGC 1277.
- sigma 378+-20 km/s (own ppxf), 356+-16 (FastSpecFit); 378-427 over 10 setups. Age ~11.5 Gyr (8.5-15.8 by setup), no emission lines. logM* 10.96.
- r_e 1.90 kpc major axis (0.59"), 1.11 circularised, axis ratio 0.34, same in DR9/10/11.
- Images (Legacy, SDSS, PS1): smooth flattened galaxy, no blend. Nearest massive DESI neighbour 300 kpc.
Boring: disc rotation inflating sigma; size far below the 1.5-2.1" seeing. Not a record: E-INSPIRE has similar objects.
Listed: DESI rows; not in E-INSPIRE, Saulder+2015 or SDSS DR16 spectra. E-INSPIRE III (DESI DR1) is announced and will probably include it. P(compact, high sigma) 0.85, P(true relic) 0.5, P(unreported) 0.75.
Spare: 39628193216335390 (204.2132, +17.0453, z 0.166): sigma 383+-27, r_e 1.61/1.00 kpc, logM* 10.79; two velocity components fit slightly better (rotation or superposition).

## Searched
- Relics: FastSpecFit v4.0 main-bright, all 12 files: 634,728 galaxies kept (z<0.32, logM>10.5, concentrated), 1,376 sized.
- Outflows: main-dark except hp06 and hp11: 711 compact blue objects, 477 with measurable Mg II. 36 blueshifted (< -700 km/s) vs 2 redshifted; nearly all 36 are BAL quasars typed GALAXY.
Controls: 21 known relic-list objects recovered blind; two brightest high-sigma finds were Saulder+2015. Sigma vs E-INSPIRE, 42 matches: medians 249 vs 234. No HizEA control was run.
Null for sigma: 0/30 normal galaxies exceed 300; 47/50 candidates do. Legacy/E-INSPIRE size ratio scatters 0.5-2.4 (8 matches, mine circularised, theirs probably not).
Rejected: 107.880+64.235 (second nucleus in a cluster galaxy); 39627769604214682 (sigma 362 in VAC, 176 mine).
Failed: Data Lab TAP mostly, SDSS files, SIMBAD, MAST for #2 #3 (not tried for #1), HSC/DES images.
