# selflens notes (2026-12-25)
- 15 flipped signals: all look like flares/outliers (one sector dominates, apertures disagree); none has compact-companion amplitude pattern. DR3 RV errors small -> no fast companion. To confirm w/ DR4 scatter.
- Prior art: arXiv 2612.16695 (Kawahara+: 14,344 DR4 binaries G<13; Orbital/AstroSpectroSB1 P 50-1000; SB1 only f(M)>0.15) and 2612.19298 (astrometric edge-on, >=10 conjunction sectors). GAP: SB1 with WD-mass companions f(M)<0.15, P~5-60 d, and G>13.
- Plan S2: DR4 SB1/AstroSpectroSB1 dwarfs -> predicted conjunction -> stack QLP TESS light curves at that phase, look for brightening. Null: same at shifted phases.
- Plan S1: cached K/M dwarfs with DR4 RV scatter -> flipped blind search.
- 06:33 positive control: stack.py recovers both known DR4 self-lensers in QLP sap flux: TIC 382044802 (10 sigma, 197 ppm, phase 21.34 BTJD mod P), TIC 272090787 (11.5 sigma, 706 ppm).
- 06:46 15 flips: DR4 RV scatter 4-22 km/s vs >=55 (NS)/>=37 (WD) needed at their periods -> all rejected; sector depths also inconsistent. (197765176 std 31 km/s at G14.9, epoch RV check running)
- S2 pipeline works: SLB6 = rank 1 (z 14.7, null max 4.1), 49 EBs recovered at predicted time. TIC 274625582 (P40.75, e0, m2 .655, i 89.2+-1, never searched by Kawahara because P<50): NO pulse seen.
- 06:58 BIG PRIOR ART: Zenodo 25619780 (HajimeKawahara/GaiaTessSLB v1.1.0, 25 Dec): 142,547 DR4 sources in Selections 1-6 (SB1 G<13, 13<=G<14, OpenOrbit). TIC 274625582 = their top follow-up priority (Gaia ephemeris only: -53+-64 ppm). Also Zenodo 25403884 (TIC 63082902, 52869343), 24284607 (92198581), 25112935 (KIC 7190639). -> restrict to DR4 orbits outside their lists (kz/).
