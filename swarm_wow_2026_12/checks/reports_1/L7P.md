# L7P: prior claims for HD 222029 (Gaia DR4 1992958288135288192)

**1 VERDICT: weakened.** The orbits, a 1.44 solar-mass companion with zero light, and even a "dark partner" label are already public in tables. I found nobody who singled the star out or described it as a dark outer body in a triple.

**2 Numbers** (published values, plus my algebra)
- Outer orbit: P 856.5 +- 3.7 d (velocities; hunter 858 +- 4) and 860.2 +- 0.9 d (astrometry); K2 12.70 +- 0.21 km/s (hunter 12.80 +- 0.25); inclination 97.06 +- 0.27 deg.
- Inner orbit: P 2.31071 d, K1 27.63 +- 0.19 km/s.
- Outer mass from the published mass function 0.1795 and that inclination: 1.26, 1.36 or 1.44 solar masses for an inner-pair total of 2.05, 2.35 or 2.58. This agrees with the hunter's 1.34-1.51 only if the inner total is about 2.3 or more.

**3 Tests.** Literature check only: no null test, and I did not test darkness. A close pair of faint stars remains the main boring explanation (the hunter excludes an equal K-dwarf pair at only 1.5-2.7 sigma).

**4 Prior claims**
- **Public GitHub project derek/transit-trials, search TTS-0153** (README: Gaia files read 2 Dec 2026): *listed as dark, not singled out*. HD 222029 is in `data/sample.csv`, 250 bright stars out of 679 "with a dark partner", with M2dark 1.26 solar masses. That is an approximate light-versus-wobble test treating it as a two-body system; no triple is noted for this star. The README warns that some "dark" partners are probably close pairs. https://github.com/derek/transit-trials/tree/82065dddd2d56d52135520f177e784a9e4204a9b/searches/TTS-0153
- **Official gaiadr4.nss_masses**, ORBITAL_SB1_M1 row: *listed*. m1 2.58, m2 1.437 [1.399, 1.473], flux ratio -0.008 [-0.014, -0.002]. Of 815 rows of this method with m1_ref "Multiple", it is the only one with m2_lower > 1.35 and fluxratio_upper < 0.02, so easy to find.
- **Official DR4 orbit tables**: *listed* in nss_multiple_orbits (SB1SB1), nss_two_body_orbit and rvs_two_body_orbit. Not in the three k1/k2 validation tables or the mass, orbit and multiple-orbit _supp tables. Not in bh_two_body_orbit.
- **arXiv 2612.07386, Fig. D.5**: *shown as one of eight example triples*, with both periods and amplitudes; no comment on the companion. https://arxiv.org/abs/2612.07386
- **GAMS (arXiv 2612.15890) TAP**: *listed, not triaged*. Status m1_outside_limits; still gives AMRF 0.443, minimum mass ratio 0.609, fraction_outside 1.0.
- **Older tables**: *binary flagged, nature not given*. Kervella 2019 and 2022 (proper-motion anomaly S/N 20 in Gaia DR2, 12 in EDR3) and the Brandt 2021 acceleration catalogue (chi2 174).
- **Variability**: Green 2023 table 2 (all targets), P 2.310914 d; absent from table 3 (selected candidates). VSX: ACV/roAm/roAp/SXARI. DR4 classifier: chemically peculiar, 0.976, and used in training.
- **None**: Zenodo 25467586 (492 triples) and its v9 record 25597546; Zenodo search on the DR4 id and HD name; arXiv search on the HD name; WDS, SB9, Skiff types. No match in the text of about 30 papers, including 2612.06171, 2612.04279, 2612.04293, 2612.22381, 2612.21716 and 2612.30798 (figure labels not covered).
- **GitHub code search on the DR4 id**: four files, three from TTS-0153. The fourth is raidwaleed/astro-hunter, `swarm_wow_2026_12/results_B/h/multiorb/notes.md`: the hunter's own notes, so this lead is already public there.

**5 Failed or not done**
- skydex pull requests (#2901, #2492, #2654, #5): API refused. The shared clone holds only part of the repository; no match there.
- NED query (bad column in the tool), SIMBAD (offline), arXiv search on the HIP number (no usable answer), ADS, ExoFOP, slopdealer: not checked.
- OpenOrbit's 4-million-orbit table (2612.30798) not obtained; HD 222029 may be in it.
- Two shared archives skipped and one unreadable; images and PDFs inside archives not searched.

**6 Probability**
(a) Real as described: about 0.55. The orbits are secure; "one dark body" is not, and I did not test it.
(b) Unreported: about 0.85 that nobody has discussed it as a dark outer companion in a triple; about 0 that it is unlisted, since a dark partner of 1.26 solar masses is already tabulated.

**7 Errors in the hunter's text**
- The figure is D.5, not 31.
- GAMS status is m1_outside_limits (its mass_nss table says no_accepted_row), not "no_m1".
- "Green+2023 ELL list" overstates it: all-targets table only.
- "Nature not noted" holds for 2612.07386 but not overall: TTS-0153 was missed.
