# L1D: data check of TIC 253137685 (Gaia DR4 6061439039372024320)

**1 VERDICT: survives** (still an unconfirmed candidate). TESS pixels, Gaia photometry, astrometry and velocities all fit one 41.918 d orbit, and there are two more transits the hunter missed. It is a very-low-mass star or brown dwarf near the hydrogen-burning limit.

**2 Numbers (hunter -> mine)**

| | Hunter | Mine |
|---|---|---|
| Mid-transit S11 (BTJD) | 1607.948 | 1607.9478 +-0.001 |
| S37 | not seen | **2320.5531 +-0.0018** |
| S100 | 4081.110 +-0.002 | 4081.1137 +-0.0008 |
| S101 | not seen | **4123.0318 +-0.0008** |
| Period (d) | 41.91800 +-0.00005 | 41.91808 +-0.00002 |
| TESS depth (pixel fit) | 5.45 +-0.38% (S100) | 5.5+-0.3, 5.2+-0.5, 5.8+-0.5, 4.8+-0.2% (S11, 37, 100, 101) |
| Gaia G dips | 6.3%, 4.4% | 6.33% at 0.66 h before mid-transit; 4.40% at 1.51 h before; my transit model gives 6.25% and 4.21% |
| Radius ratio k | 0.227-0.24 | 0.230 +-0.005, impact parameter < about 0.25, duration 4.5 h |
| Host (2MASS K 11.268, parallax 7.97 mas) | 0.49 Msun, 0.49 Rsun | 0.474 +-0.018 Msun, 0.477 +-0.017 Rsun |
| Companion radius | 1.08-1.14 RJ | 1.07 +-0.045 RJ (0.109 Rsun) |
| Photocentre orbit (mas) | 0.240 +-0.012 (DR4) | 0.242 +-0.013 (own fit) |
| Companion mass | 93 +-6 MJ | 91 +-6 MJ; 84 to 100 MJ for a host of 0.42 to 0.55 Msun |

About 1% chance of being below 0.075 Msun, given a dark companion and this host mass. Companion light would add only 1-2 MJ.

**3 Tests**
- *Four TESS transits:* the times fit one linear ephemeris within 0.04 h. Chi2 with/without transit: 92/2110, 159/765, 489/2041, 882/2610.
- *Does the DR4 orbit predict the transit?* Yes. The DR4 elements put conjunction 1.5 d from a transit, after allowing for the 180-degree ambiguity of astrometry (DR4 error not propagated). My circular fit to the epoch astrometry peaks within about 0.5 d of the transit time (delta chi2 292 there, about 14-21 a quarter-orbit away). Null: at most 17 in 100 residual shuffles.
- *New: Gaia epoch velocities.* With period and phase fixed by the transits, 31 valid velocities give K = 8.9 +-2.1 km/s with the correct sign; 7.8 is predicted from the mass. Random periods and phases do as well in 0.13% of 3,000 trials. A looser cut (53 points) gives 6.3 +-1.6. Supporting evidence, not a mass measurement.
- *Aliases:* the free astrometric peak is 41.96 d. Other 1089.9/n periods reach at most 42 (21 d: 104). No dip above 0.2% half an orbit after transit in S38, S64 or S101. Not an alias.
- *Stellar density:* the transit shape gives 5.0 (+0.3, -0.45) solar; the masses predict 5.2 (not built into the fit).
- *Blends:* the lost light is centred 1.4, 2.8, 1.4 and 3.0 arcsec from the target (S101: formally 5 sigma, but 0.14 pixel). The target fits far better than any other star tested within 45 arcsec. The G 19.25 neighbour at 1.51 arcsec has 1.1% of the target's light, so it cannot make a 6% dip; its different motion marks it as background.
- *Gaia photometry null:* of 224 G points more than 3 h from transit, none is 3% low with a normal error.
- *Another kind of star:* a white dwarf or neutron star is far too small. No secondary eclipse deeper than about 0.5% in S38.

**4 Prior claims:** not searched (checker P). The orbit is an official DR4 `nss_two_body_orbit` row (OrbitalAlternative, significance 20): listed, not singled out.

**5 Not done:** no eccentric joint fit (circular assumed; DR4 e = 0.15 +-0.10); no spectrum, so host mass rests on a brightness relation; IRSA timed out (2MASS from VizieR).

**6 Probability:** (a) real as described 0.99 (0.9 that the mass is above the hydrogen-burning limit). (b) unreported: not tested here; about 0.75, resting on the hunter's search.

**7 Errors in the hunter's text**
- "Single in 7 sectors" is wrong: transits are also present in S37 (just after the mid-sector gap) and S101.
- "125 light-years" is wrong: 126 pc is about 410 light-years.
- Gaia velocities already exist and were not used.
- His next transit time, BJD 2461416.45 (10 January 2027, 23 UT), agrees with mine (2461416.458).
