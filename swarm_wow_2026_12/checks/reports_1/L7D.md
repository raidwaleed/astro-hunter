# L7D: HD 222029 = TIC 26362421 = DR4 1992958288135288192 (data check)

**1 VERDICT: survives.** Both orbits come back from raw data, TESS eclipse timing independently shows the outer orbit, and the outer body gives no detectable light. A compact object is not proven: a K-dwarf pair is disfavoured, not excluded.

**2 Numbers (mine | hunter)**
- Outer, RV only (63 epochs, chi2 73/52 dof): P 859.7+-3.0 d, K 12.78+-0.18 km/s | 858+-4, 12.80+-0.25.
- Inner: P 2.31071 d, K 27.76+-0.17, e 0.11.
- RV plus astrometry (111 transits): P 860.25+-0.64 d, e 0.099, i 97.0+-0.2 deg, parallax 4.344+-0.013 mas.
- Photocentre ratio R 1.026+-0.015 | 1.033+-0.015 (1 = dark outer body).
- Outer mass by A-star mass (fit error 0.025, inner companion included):

| M_A | 1.75 | 1.95 | 2.05 | 2.26 | 2.40 |
|---|---|---|---|---|---|
| m3 | 1.27 | 1.34 | 1.38 | 1.45 | 1.50 |

- DR4's m3 of 1.437 uses M_A 2.26. DR3 FLAME gives 1.84, Kervella 2.05. My estimate from luminosity and eclipse density is about 2.0+-0.2, so **m3 = 1.36+-0.08**.

**3 Tests**
- **New: the inner pair eclipses.** All 5 TESS sectors show flat-bottomed 1.45% dips at 2.31 d, at the RV conjunction, plus a 0.04% secondary. Inner companion: M dwarf, about 0.30 Msun, 0.31 Rsun, i 83 (or 97) deg. A star: about 2.5 Rsun, log g 3.93, mildly evolved. Dips deepen in smaller apertures, so they are not from the G=9.6 star 37.6" away.
- **Independent outer orbit.** Eclipse times shift by the light travel time the Gaia orbit predicts: amplitude ratio 0.93+-0.08. Chi2 is 8 with the effect, 521 without (5 times, 3 parameters).
- **Ellipsoidal signal:** 2.9 ppt, right phase, about the expected size.
- **Astrometry alone:** P 860.4+-0.7 d, i 97.0, e 0.10, matching the RVs.
- **Nulls:** outer RV chi2 168 against 5,667 for the best of 20 scrambles; astrometry 451 against 117,364 for the best of 30. Injected third light of 0, 1 and 2% is recovered.
- **One normal star of m3:** excluded (about 10% of the light, R about 0.7).
- **Two K dwarfs (0.67+0.67, M_A 1.95):** predict R 0.976, 3.4 sigma away, or 2.4 with the hunter's calibration (not rechecked). Calibrated range over masses and splits: 1.9 to 4.5.
- **Infrared:** Ks/W1/W2 excess 0.01 to 0.02 mag against similar field stars (scatter 0.03 to 0.04). A pair adds 0.05 to 0.07. With 0.07 added, 5 to 6% of field stars look this blue. Three or more M dwarfs stay possible but contrived.
- **Hipparcos:** position drift to DR4 is 18.88, -3.08 mas/yr; DR4 system motion is 18.88, -3.01. No sign of a further massive body. Hipparcos's own RA proper motion is 3.5 mas/yr higher (sampling not modelled).
- **Older RVs:** only the DR3 mean, -26.1+-4.7 km/s, within the orbit's range.

**4 Prior claims seen (not a literature search)**
- DR4 nss_two_body_orbit, nss_multiple_orbits, nss_masses: listed, not singled out.
- Green+2023 (VizieR J/MNRAS/522/29), table of all targets, P 2.310914: listed.
- IJspeert+2024 (J/A+A/691/A242), OBAF tables including the partial eclipsing-binary one; the row shows no period: listed.
- VSX: ACV|roAm|roAp|SXARI, no eclipses noted. ExoFOP: no TOI or CTOI.

**5 Not done**
- Hipparcos intermediate data. K-dwarf lines in spectra (XP fetched, not analysed; RVS mean spectrum not obtained).
- Eclipses from a hidden outer pair: systematics swamped the search (flipped control scored higher).
- GALEX: no AIS row, coverage not checked.
- Eclipse-fit third light (8+-5%) rests on a prior.

**6 Probability**
- (a) Outer body of 1.25 to 1.5 Msun that is not a single normal star: 0.97. White dwarf or neutron star rather than a dwarf pair: about 0.85.
- (b) Unreported as a dark-companion system: about 0.75, from these tables only.

**7 Wrong or missing in the hunter's text**
- The TESS eclipses were missed.
- m3 of 1.49 to 1.57 is too high (M_A 2.4); the later 1.35 to 1.4 is right.
- "Green+2023 ELL list": I find it only in the all-targets table, not the selected candidates.
- The "ACV" class may partly be eclipses plus ellipsoidal variation; the peculiar-A label needs a spectrum.

**Would settle it:** near-infrared spectroscopy for K-dwarf lines; UV data for a white dwarf.
