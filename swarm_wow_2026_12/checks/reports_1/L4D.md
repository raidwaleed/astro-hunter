# L4D: data check of TIC 311141468 (DR4 5414698461574478848)

**1 VERDICT: survives** (mass wording weakened). A Jupiter-sized companion of about 90 MJ does transit this F star every 1.43956 d, but the data do not say whether it is a tiny star or a brown dwarf, and the tidal signal gives a lower mass than the hunter states.

**2 Numbers (hunter's in brackets)**
- 54 Gaia epoch velocities at the TESS ephemeris: K = 13.05 ± 1.7 km/s [13.1 ± 1.7], bootstrap 11.2–15.0; quadrature term 2.9 ± 2.0; chi2 gain 61. Extra scatter 7.4 km/s. First and second halves agree (12.3 ± 2.9, 13.6 ± 2.1). Circular orbit is fine (e = 0.16 gains 3.7 for 2 parameters).
- P = 1.4395616 ± 0.0000009 d; T0 = BTJD 3746.832 [3746.828].
- Depth from TESScut pixels, 8 sectors (9, 36, 63, 89, 90, 99, 110, 111), after removing 26–31% neighbour light: k² = 3470 ± 90 ppm, about 3750 ppm at mid-transit [2982 detrended; 4155 ± 340 difference image]. Sector values 3120–3835, chi2/dof 0.6. The neighbour-light model may be off by about 5%.
- k = 0.0593 (+0.0017/−0.0011); a/R1 = 4.1 (+0.3/−0.7), degenerate with b.
- Odd minus even (half-difference): 1 ± 74 ppm. Depth at phase 0.5: 129 ± 90 ppm [−57 ± 59]; no detection.
- Tidal cos2 semi-amplitude: 1414 ± 30 ppm formal, about ±45 with sector scatter [1320 ± 34]. Gaia G, transits fitted separately: 1744 ± 179 ppm.
- Star: Gaia lists R1 1.76–1.80 and M1 1.25–1.38 [about 1.8, 1.45]. I used 1.79 ± 0.08 and 1.35 ± 0.08.
- Companion radius: 1.03 ± 0.06 RJ [0.97–1.2].
- Mass (68%): velocities 95 (81–109) MJ [97]; tides alone 70 (52–95) MJ [99]; both 85–88 (73–102) MJ. Chance below 80 MJ: 15% from velocities, 26–35% with tides [10%].

**3 Tests**
- Velocity null: 0 of 5000 scrambles reach the chi2 gain. A blind period search of the velocities alone peaks at 1.43951 d (gain 62; next peak 37). This removes the hunter's "partly by construction" caveat.
- Transit null: the same fit at 12 wrong phases gives −96 to +160 ppm, each ± 90.
- New support: Gaia's own photometry shows the transit, 2690 ± 470 ppm in G, and all 9 points within phase 0.035 are low. Gaia resolves the 13.5" and 18.9" neighbours, so they are not the source.
- Position: the dip lies 0.00 ± 0.02, 0.07 ± 0.02 px from the star (1.6"); the tidal signal is on it too.
- Heavier companion, no third light: above 150 MJ has probability below 0.001.
- Third light: velocities and tides alone would allow 105–170 MJ (up to about 340 MJ if line blending is strong). But the inferred radius stays near 1.03 RJ whatever the third light, because k rises as R1 falls. That is too small for such stars; adding an approximate mass-radius relation returns 92–94 MJ (95%: 70–124). A blended ordinary M dwarf therefore fits poorly.
- Unexplained: the 7.4 km/s extra scatter. Four control stars of similar brightness, temperature and line width have 0–3.2 km/s (15 controls fetched; none gains more than 8.4 in chi2 at this ephemeris). No second period in the residuals. Line width is 49 ± 4 km/s (Gaia marks it not valid), against 63 km/s if spin were locked to the orbit. A faint third star remains possible.

**4 Prior claims:** not my task. Seen in passing: the DR4 SB1 orbit and rotation-modulation rows (listed, not singled out).

**5 Not done:** S62 (star falls off the chip); a larger velocity control sample (archive busy, HTTP 503); no spectra or high-resolution imaging; no full light-curve model with F-star tidal physics (I allowed 10–20% theory error).

**6 Probability:** (a) real transiting companion of roughly 70–110 MJ: 0.93; that it is a star rather than a brown dwarf: about 0.7. (b) Unreported: not checked by me; no independent estimate.

**7 Wrong or overstated in the hunter's text**
- "Tidal signal gives the same mass (99 MJ)": with Gaia's R1 and M1 it gives about 70 MJ. It agrees only within wide errors.
- M1 = 1.45 is above Gaia's values.
- "6 sectors": 8 are usable; S110 and S111 were missed.
- The 2982 ppm depth is diluted; about 3500 is right.
- "About 10% below 80 MJ" should be 15–35%.
