# L3D: data check of TIC 324851034 (Gaia DR4 5815798864595126912)

**1 VERDICT: survives.** Fresh pixel extraction shows a clean, symmetric 3.3% dip lasting 11 h on this star, with no instrumental cause found. An unresolved companion star hosting the eclipse is not excluded. Unconfirmed candidate; one event only.

**2 Numbers (hunter -> mine)**
| | hunter | mine |
|---|---|---|
| Mid-time BTJD | 4157.2135 | 4157.2125 (small aperture), 4157.211 (large); about +-0.003 |
| Depth | 2.9+-0.2% | 3.34+-0.07% (small), 3.15+-0.09% (large), 3.4+-0.2% (difference image) |
| k | 0.160-0.173 | 0.163-0.186 (b<=0.7) |
| Duration | 10.8-12.3 h | 10.8-12.4 h |
| Ingress / egress | - | 2.4+-0.2 / 2.2+-0.2 h, symmetric |
| Host radius, mass | 0.68, 0.66 | 0.67, 0.64 (2MASS K=11.42, M_K=4.69, Mann relations) |
| Radius | 1.06-1.15 RJ | 1.06-1.21 RJ, undiluted |
| Circular P | 285-790 d | 280-760 d (b<=0.7) |
| Position | 1.3+-0.7" from star | 2.0+-1.2" from star |
| Mass limit | <~10 MJ for P>=285 d | 5-10 MJ for 285-1000 d; 10-15 MJ for 150-250 d |

Depths are corrected for neighbour light with my own PRF model. Real uncertainty is about 0.2%.

**3 Tests**
- **Two apertures (4 and 14 pixels):** depths agree. Surrounding ring and background: nothing. Transit model against no transit: chi2 408 vs 2743 (418 points).
- **Difference image:** one point source at the target, chi2 11.6 for 38 dof. 105 control epochs give 0.06+-0.74 e/s (max 7.4), against 21.7 e/s for the event.
- **Neighbours:** every Gaia DR4 star to G=20.8 within about 75" was tried as the source. The 5.5" star (G=20.5) would need an impossible 840% eclipse. The only serious one, G=16.75 at 13.0", needs a 34% eclipse, but fits worse by delta chi2 140. The rest: worse by 136 or more.
- **Same-time dips:** none of 34 other stars with G<16.2 in the cutout shows one (all below 0.4%).
- **Instrument:** zero quality flags within 0.4 d. Momentum dumps at 4152.03, 4159.11, 4165.44, 4172.11. Scattered light only near orbit ends.
- **Other sectors (12, 39, 66, 93, 100, 101, 102):** no second event. A 2.3% feature in S66 (3111.3) is a scattered-light and pointing residual in the pixels.
- **Period exclusion, TESS plus Gaia photometry:** 100% below 40 d, 98% at 40-60, 99.7% at 60-80, 82% at 80-120, 53% at 285-365, 12-16% above 365 d.
- **Gaia photometry (125 points):** no transit-like point.
- **Gaia astrometry (123 transits):** scatter 0.053 mas, parallax 4.513. Best orbit locked to T0 gives delta chi2 12.9; random T0 gives a median of 12.4, so no signal. An injected 20 MJ at 365 d gives 99.
- **Gaia velocities:** 34 valid epochs scatter by 18 km/s (reduced chi2 4.4), but 4 of 15 similar stars are worse. Not a useful mass limit.

Boring explanations:
- Artefact, known-neighbour blend: rejected.
- Star or typical brown dwarf orbiting the target: rejected for a dark companion on a circular, edge-on orbit.
- **Hidden eclipsing pair: still open.** The shape needs the eclipsed star to give at least about 23% of the light (dilution up to about 4.4x, delta chi2 9), so it must be within about 1.6 mag of the target and unresolved by Gaia. RUWE 0.99, no multi-peak images and a normal brightness for its colour argue against it, not conclusively.

**4 Prior claims:** not my task. In the DR4 result tables it is only in vari_rotation_modulation.

**5 Failed or not done:** IRSA failed (2MASS came from VizieR). No high-resolution imaging or independent photometry. Eccentric orbits not modelled. Neighbour test used an approximate PRF, not the official one.

**6 Probability:** (a) event real and on this star 0.98; Jupiter-sized object as described 0.87. (b) unreported 0.8 (not searched by me).

**7 Hunter's text**
- Depth is slightly low; 3.2-3.4% after neighbour light is removed.
- It names only the faint 5.4" neighbour. The G=16.75 star at 13" is the one that needed excluding (now done).
- The mass limit also assumes a dark companion: two similar stars would show little photocentre motion.
- "Cold Jupiter" rests on the astrometric limit; radius alone also fits a brown dwarf or tiny star.
