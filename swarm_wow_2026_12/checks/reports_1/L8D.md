# L8D: three late M dwarfs with dark 0.10-0.12 Msun companions (data check)

**1 VERDICT: survives, with narrower wording (unconfirmed candidates).** The orbits and the "too massive for one dark object" argument hold for all three. "Pair of brown dwarfs" does not follow for 2179436456644102912, where two ~0.08 Msun stars fit too. Official DR4 tables already list these masses.

**2 Numbers (own fit to transit-averaged epoch astrometry; M1 from 2MASS K, Mann+2019, 5% scatter)**

| | 4906032943405291776 | 6805951244786192768 | 2179436456644102912 |
|---|---|---|---|
| P (d), mine / DR4 | 593.1±1.8 / 593.2 | 1330±15 / 1331.8 | 762.8±2.0 / 763.4 |
| a_phot (mas), mine / DR4 | 6.55±0.14 / 6.55 | 14.23±0.26 / 14.20 | 7.80±0.08 / 7.81 |
| parallax (mas), mine | 14.42±0.14 | 20.86±0.15 | 16.89±0.04 |
| a³/P² (Msun) | 0.0355±0.0024 | 0.0240±0.0011 | 0.0226±0.0006 |
| M_G, M_K | 14.49, 9.27 | 14.11, 9.33 | 13.15, 8.52 |
| M1 (Msun) | 0.106±0.006 | 0.105±0.005 | 0.142±0.007 |
| dark M2, mine | 0.123±0.006 | **0.099±0.003** | 0.114±0.003 |
| dark M2, hunter | 0.125 | 0.108 | 0.122 |
| DR4 nss_masses M2 | 0.118 | 0.097-0.117 | 0.119 |

**3 Tests**
- Blind period scan recovers each DR4 period. Orbit beats no-orbit by dBIC 304 / 313 / 426. Null: 40 time-shuffles of the residuals per star gave at most 9 / 22 / 21 in log-likelihood units (2 ln L), against 336 / 342 / 457 for the data. (Shuffles used circular orbits on a coarser grid: a slightly weaker search.)
- Halves. Odd/even transits agree for all. First/second half agree for 4906 (a³/P² 0.030/0.036) and 2179 (0.022/0.023). For 6805 the first half covers only 0.4 orbit and cannot constrain it (fit runs away); the second half agrees (0.0246). 6805 has only 59 transits and ~1.4 orbits.
- Single luminous companion, with photocentre and total G and K light fitted together: chi2 = 223 / 301 / 460 for 3 data. Rejected. For 4906 and 6805 one star of the dark mass would rival or outshine the primary.
- Unseen pair as companion: chi2 about 0-1. Allowed (dchi2<4) total / heavier member: 4906 0.114-0.147 / 0.057-0.075; 6805 0.096-0.117 / 0.048-0.075; 2179 0.108-0.165 / 0.054-0.087. Two stars (both ≥0.078): chi2 40, 19, **3.4**. So 2179 can be two ordinary very-low-mass stars. (Uses an approximate M_K-M_G relation set by hand.)
- Primary as an equal pair: dark mass rises to 0.157 / 0.128 / 0.141; no escape.
- Wrong host mass: a single dark 0.075 companion needs M1 = 0.034 / 0.059 / 0.062, against ~0.10-0.14. Youth could lower M1, but a coeval heavier single companion would then be brighter.
- Parallax zero point (-0.04 to -0.05 mas) changes a³/P² by 1% or less.
- Blends: `multipeak` and `blended` are false for every transit. No Gaia neighbour within 6". 2179's field is crowded (b=5 deg), but its 2MASS K is AAA, unflagged.
- Infrared: CatWISE W1-W2 = 0.25 / 0.25 / 0.20, no obvious excess. No full spectral energy distribution fit.
- Population: 914 M-dwarf orbits (M_G 12-15.8, plx>8, significance>20, P<1800 d); 351 have M_G>13. Six of those 351 exceed the single-companion limit by 1.8x or more, including all three leads. Simulated noise (0.2 in ln of the limit, plus orbit errors) gives 0.4 at that level among all 914. 6805 is the weakest at 1.80x; 4906 is 2.46x and 2179 2.29x.
- White dwarf: not modelled; a normal-mass one needs about half the G light, at odds with BP-RP = 3.8-4.6.

**4 Prior claims (data side only)**
- `gaiadr4.nss_masses`: rows for all three, flux ratio 0 for 4906 and 2179. Listed, not singled out.
- `gaiadr4.nss_orbital_alternative_validation_criteria_k1_a0`: `m2_dark` 125 / 104 / 125 MJup, all in the "strict" sample. Listed, not singled out.
- Hunter notes GAMS gives 2179 p_tr=1 (I read this as "triple"); not rechecked. No literature search (P checker's job).

**5 Failed or not done**
- Gaia query for a single-star colour-magnitude comparison failed repeatedly. Against other orbit hosts of equal G-RP, none of the three is overluminous.
- No XP spectra, radial velocities, light curves or image inspection. No injected-orbit test.

**6 Probability**
(a) Companion is an unresolved pair: 4906 0.90, 2179 0.88, 6805 0.80. Both members substellar: 4906 0.8, 6805 0.7, 2179 0.55.
(b) Unreported as singled-out objects: about 0.6, from the data side only.

**7 Hunter's text**
- 6805's mass is 0.099-0.104, not 0.108; the lead's "0.11 to 0.125" should read "0.10 to 0.125".
- "Must be a close pair of brown dwarfs" is too strong for 2179. "Each ~0.05-0.085" is fair only as a range that includes stars.
- Say that the official tables already contain the dark masses.
