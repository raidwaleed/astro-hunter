# L5D: TIC 389660193 (DR4 6576980559641617280), data check

**1 VERDICT: survives.** My own extraction from raw TESS pixels (5 sectors, 2018-2025) finds the same 7.2 h dip blind, on the star, with equal alternate dips. It remains an unconfirmed candidate; the main open alternative is a faint bound companion pair.

**2 Numbers (hunter's value in brackets)**
- P = 0.3001470 +- 0.0000002 d = 7.20353 h [7.20353 h]
- T0 = BJD 2459000.2918 +- 0.0007 [.2908]
- Box depth 455 +- 34 ppm (white noise); scatter at 100 control phases 49 ppm [339 +- 31, control 49]. Injected 450 ppm dips come back at 445, so my pipeline does not bias depth.
- Best box width 40-45 min [45]; the longest central transit allowed is 43 min (a/R 3.27).
- Limb-darkened fit: (Rp/R)^2 = 433 +- 32 ppm at b=0, 534 +- 43 at b=0.7. Rp = 0.99-1.10 Earth radii, +- about 0.06, for TIC R = 0.436 Rsun [0.88].
- Per sector, ppm: S1 368+-84, S28 498+-88, S68 548+-70, S95 472+-71, S105 373+-73 (mutually consistent).

**3 Tests**
- *Blind box search*, own light curve, P = 0.17-1 d. Top peak is 0.300147 d: z = 12.7 with all sectors, 12.1 without S1. Nulls: flipped data max 5.9 and 5.8; one block-shuffled copy each, max 6.0 and 5.6.
- *Other reductions* (depth; control-phase scatter), ppm: SPOC 2-min S1 PDCSAP 640; 173 (CROWDSAP 0.49 inflates it), SAP 343; 91. TESS-SPOC S68 604; 79. TESS-SPOC S1 SAP 373; 81. TGLC S1 407; 100. eleanor S1 441; 109. TARS, 4 sectors, 188-381; 93-147 (weak). These share the same pixels, so they test the reduction only.
- *0.300 or 0.600 d:* odd 440+-47, even 415+-47 ppm, difference 25+-66. 0.300 d is preferred; an equal-eclipse 0.6 d binary is not excluded by this alone. Phase 0.5: 1+-34 ppm, so 0.150 d is excluded and no secondary is seen.
- *Aliases:* P/2, 2P, 3P, 2P/3 and 3P/2 are all weaker (z 10.1, 8.8, 8.3, 5.3, 6.0).
- *Rotation:* raw light curves vary on 5.7-7.1 d (may be partly instrumental), with negligible power at 0.300 d. The dip is box-like, not sinusoidal.
- *Difference images* (viewed): the lost light sits on the star. Pixel-fit chi2, 5 sectors, about 240 dof: star 315; G20.5 at 11" 422; G19.8 at 20" 469; G20.3 at 23" 465; G19.1 at 24" 460; no signal about 475. Interpolation favours the zero-shift model, so I also measured centroids without it: mean offset E 0.7", N -1.0", +- 1.1" per axis; chi2 15.5 (10 dof) for the star against 87 for the G20.5 star. That star would also need about 70% eclipses.
- *Aperture:* depths agree from radius 1.2 to 3 pixels; no growth outward.
- *Comparison stars:* 5 stars of similar brightness, S28 and S68, same ephemeris: 10 depths from -219 to -4 ppm, no dip.
- *Background star behind the target:* the star has moved about 16-21" since the 1993 red plate. That plate shows nothing at its 2018 or 2025 position, while a G=20.5 neighbour is detected at 5 sigma. A blend source needs T brighter than about 20, so most are excluded; a very red one could escape (the 1989 IR plate is shallower).
- *Still open:* a bound late-M or brown-dwarf eclipsing pair up to about 8.4 mag fainter in T. RUWE 1.15 does not exclude it.

**4 Prior claims:** not searched (P checker's job).

**5 Failed or not done:** no high-resolution imaging, velocities, colour test or statistical false-positive calculation. T16 not analysed. Only one block-shuffle per search.

**6 Probability:** (a) real periodic dip on this star's position 0.97; caused by an Earth-size body transiting this star, about 0.85. (b) unreported: 0.6, not tested by me.

**7 Problems in the hunter's text**
- Depth 339 ppm and 0.88 Earth radii look low; I get about 455 ppm and 1.0-1.1, so "about Earth-size", not "slightly smaller".
- "50 light-parsecs" should be 50 parsecs.
- "Background star hidden in the glare is not excluded" is now mostly excluded by the 1993 plate.
- The small-aperture depth loss does not recur in my apertures of radius 1.2 pixels or more; single-pixel depths are too noisy to judge.
