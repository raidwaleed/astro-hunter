# L4P: prior claims for TIC 311141468 = TYC 7719-02260-1 = Gaia DR3/DR4 5414698461574478848

**1 VERDICT: weakened.** The eclipse is already public: a TESS variable-star catalogue has listed this star as a new Algol-type eclipsing binary ("EA+") since 19 Oct 2025. I found nobody who gives its period, depth or companion mass, or links it to the Gaia orbit.

**2 Numbers** (prior-claims check; no light-curve or velocity refit)
- DR4 SB1: P 1.43952 d, K 13.90 km/s, e 0.24, significance 7.6. Same as the hunter.
- Mass from that orbit at i=85 deg, M1 1.335: 95 MJ. Hunter: 97 (83-111).
- **Missed by the hunter:** `gaiadr4.nss_masses` has M1 1.335 (1.249-1.387) Msun and `m2_lower` 0.0777 Msun = **81 MJ** (schema: 16th-percentile lower level).
- Green+2023: a2c = -1469+-51 ppm, P 1.437105 d, score 0.140. Hunter's tidal amplitude: 1320+-34 ppm.

**3 Tests.** Searched by TIC, DR3/DR4 id, TYC and position. Controls: the VizieR call returned the star's TIC-8.2 and Tycho-2 rows; the file scanner found it in two Zenodo records. Boring explanation, "ordinary eclipsing binary with a very small star": strengthened, since a catalogue already calls it an EB.

**4 Prior claims**

Eclipse reported, companion not singled out:
- **Zhou, "AF50w" catalogue**, [Zenodo 25313322](https://zenodo.org/records/25313322) (v7.0, 17 Dec 2026), `NewVar_AF50w_R7.csv`: `TIC 311141468, TYC 7719-2260-1, ... F5 ... 1.39, EA+`. EA = Algol-type eclipses; "+" = possible pulsation or extra variability outside eclipse. No period, depth or mass. First present in [v4.5, 19 Oct 2025](https://zenodo.org/records/17388196); absent from v4.0 (11 Sep 2025). Related notes: RNAAS 9, 23 and 9, 296.

Listed, not singled out:
- Gaia DR4 `nss_two_body_orbit`, `nss_masses`, `vari_rotation_modulation`
- [Green+2023](https://arxiv.org/abs/2211.06194) table 2 (all 8,975,643 input targets; below the 0.6 candidate cut)
- IJspeert+2024 (J/A+A/691/A242), score 0
- [Zenodo 25208722](https://zenodo.org/records/25208722), 367,260 SB1 inclinations: not detected, i 67 (57-103) deg

None:
- ExoFOP (no TOI/CTOI), VSX (Oct 2026), ASAS-SN II/366, KELT false positives, EBLM, Prsa, Kostov tables 2-4, IJspeert J/A+A/685/A62, Montalto 2020, Kunimoto 2022, DTARPS-II, Gaia DR3 SB1
- DR4 eclipsing-binary, transit and exoplanet-candidate tables
- arXiv: 0 id hits; text of 12 papers does not name it, including 2612.07386, 2612.15775, 2612.03385
- About 150 other Zenodo records opened, including 25594562 (123 SB1 with TESS eclipses), 24923266, 25226268, 25581101, 25605659
- GitHub: munimtechnologies/gaia-orbit-transits (whole archive); macrogrants/skydex (first 8,186 files plus 5,429 topical ones)

**5 Failed or not done**
- skydex: archive over 300 MB, about 21,000 less relevant files unread; open pull requests unchecked.
- wintermute422, slopdealer: 403, and I had no repository name. GitHub code search 403.
- Zenodo: most of the 977 records found were not opened (chosen by title), and one title search was capped. The Zhou hit came from a plain-titled record that an id search missed, so others may exist.
- DIAmante (no catalogue header) and DR4 `vari_summary` (timeout) failed.
- Not checked: SIMBAD, NED, ADS full text, TESS TCE lists, WASP candidate lists, arXiv papers' data tables.

**6 Probability**
(a) Real as described: 0.92 (hunter's evidence, Green's tidal signal, Zhou's independent eclipse label; transit not retested).
(b) Eclipse unreported: 0. Companion's ~95 MJ nature unreported: 0.85.

**7 Hunter's text**
- "I found no public listing of the transit" is wrong: see Zhou.
- "...or the companion mass" is too strong: DR4 publishes a lower bound of 81 MJ.
- Add Zenodo 25208722; credit Green+2023 for measuring the tidal signal, not only the period.
- Safe wording: "a catalogued eclipsing binary whose companion, from Gaia DR4 velocities, appears to lie near the hydrogen-burning limit (unconfirmed candidate)".
