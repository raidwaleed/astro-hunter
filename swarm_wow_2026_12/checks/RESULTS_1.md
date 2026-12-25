# Results of check list 1 (FULL, except the lead 3 data check)

Everything here is an **unconfirmed candidate**. Every lead was given two checkers working apart: D (new analysis of the raw data)
and P (search for earlier reports). Full reports are in `reports_1/`; my own second look is in `reports_1/coordinator/`.
23 of the 24 checks finished. Not done: lead 3 (D).

## Short version

| Lead | Result |
|---|---|
| 2, 6, 9, 11, 12b | Survive both checkers, no one found naming them |
| 1, 4, 5, 7, 8 | Signal real, but partly or already listed in public |
| 10, 12a | Weakened: an ordinary explanation fits as well or better |
| 3 | No earlier report found; data check not done |

## Survived both checkers

**Lead 2, TIC 401319657: a Jupiter-sized object seen once by TESS and probably once by Gaia.** It dimmed an orange dwarf by about 1.9% for about 7 hours
in April 2023. The dip is on the star and no instrument fault was found. Gaia saw the same drop in July 2017, while 58 nearby stars in
the same scans stayed steady. The period is unknown: 14 values from 65 to 712 days fit, and so does 2,135 days. The star also varies slowly, and a hidden faint
eclipsing pair is not ruled out. No earlier report found, but the Planet Hunters forum could not be read. Real: about 0.90. Unreported: about 0.85.

**Lead 9, white dwarfs J1700+4224 and J1608+0745 (J1142+2201 is weaker): probable heavy pairs.** Their spectra say "heavy and small", but they are about twice as bright as
one such star should be. Two stars together explain that, with a total of about 1.8 solar masses (1.6 to 1.7 for J1142). DESI spectra
support the first two; J1142 has none. The conflicting numbers have been in public tables since 2019, but no one was found who names these stars as pairs.
No orbit has been seen, so nothing can be said about a future merger. Real: 0.6 to 0.88 (the checkers differ). Unreported: about 0.75 to 0.9.

**Lead 12b, J2205+6156: a good candidate for a helium-transfer binary.** This faint star brightened for months in 2014-15 (Gaia, and now also the NEOWISE
infrared survey) and again in 2025 (ZTF, at least 198 days). Its rough Gaia spectrum and an earlier colour survey show no sign of hydrogen, like the known helium
systems and unlike ordinary ones. It gets redder when bright, so "blue outbursts" was wrong. No short period was found. It is already listed as an
erupting binary, but no one was found calling it a helium system. Outbursts real: 0.99. Helium system: 0.5 to 0.75. That idea unreported: 0.7 to 0.88.
One ordinary spectrum would settle it.

**Lead 11, Luhman 16 A: a close pass in front of a faint star in June 2036.** Both checkers get the same date. The distance is less certain than the hunter
said: about 70 mas, with 20 to 130 mas possible depending on which published orbit is right. The expected shift of the star is 1 to 4 mas, and the glare
of Luhman 16 will make it hard to measure. No earlier prediction found. The A and B names are swapped in one DR4 table and paper but correct
in two other DR4 tables. A pass within 150 mas: 0.95. Unreported: about 0.92.

**Lead 6, TIC 311388751: a Sun-like star that faded several times in 2019 and early 2020, more in blue than in red.** Gaia and ZTF both see it, and 41
neighbours do not show it. Fine dust is likely, not proven. It is one unnamed row in a public list of 5,229 stars with Gaia dips. The hunter's 2018 dip was
not confirmed, and two later low points were caused by cloud. Real: 0.96, dust as the cause 0.85. Unreported as a dipper: about 0.85.

## Real, but partly known already

**Lead 1, TIC 253137685: about 91 Jupiter masses crossing a red dwarf every 41.918 days.** The strongest signal on the list: four TESS transits, two Gaia dips,
and Gaia positions and velocities all fit one orbit. But the companion is already Gaia's numbered candidate Gaia-BDASOI-01629, with a published mass of
90 Jupiter masses, and one dip is in a public automatic list with a wrong period. What seems new is the transits and their period. Its size is 1.07 +-0.045 Jupiter
radii. Real: 0.99. Transits unreported: about 0.85.

**Lead 7, HD 222029: a hidden body of about 1.36 +-0.08 solar masses around an eclipsing A star, every 860 days.** The data check found eclipses of the inner pair
every 2.31 days, and their timing confirms the outer orbit independently. A white dwarf, neutron star or, less likely, two K dwarfs could be the hidden body.
Public tables already give its mass and lack of light, and a GitHub project lists a "dark partner". Nobody was found describing it as a dark body in a triple.

**Lead 5, TIC 389660193: a 7.2 hour dip about the size expected from an Earth-sized body.** Found again in an independent light curve, on the star, with equal alternate dips
and clean null tests. A public list has it at twice the period, rejected as a false positive. A faint bound pair of eclipsing stars is still possible.

**Lead 4, TIC 311141468: about 90 Jupiter masses crossing an F star every 1.44 days.** Real, but a variable-star catalogue has listed the star as eclipsing
since October 2025, and Gaia DR4 gives a lower mass limit of 81 Jupiter masses. More likely a very small star than a brown dwarf.

**Lead 8, three red dwarfs with companions that are too heavy for a brown dwarf yet show no light.** The orbits hold (0.123, 0.099 and 0.114 solar masses). DR4 already lists all
three masses. The star 2179436456644102912 was named for exactly this idea in a public GitHub log on 23 December, and two tiny stars could explain it.
For 4906032943405291776 and 6805951244786192768 a pair of brown dwarfs is a fair but unproven reading; no one was found naming them.

## Weakened or probably something ordinary

**Lead 10, two giants with hidden companions.** Both really have an unseen companion, but an ordinary close pair of dwarf stars explains them as well as
a neutron star does. For 5229246244802032512 (about 1.55 solar masses, 23 to 42 years) TESS shows eclipses every 0.848 days, or possibly 1.696, which strongly favours
the ordinary pair; I confirmed the eclipses in two sectors. For 5267765603155457408 (about 2.0 solar masses) the period could be anything from 25 to over 100 years, and the star has been listed as
a binary since 2019, though not as a dark-companion candidate. Single compact object: about 0.05 for the first, about 0.2 to 0.25 for the second.

**Lead 12a, ASASSN-20hy: real 23.09 minute signal, probably not a helium binary.** The signal is solid (0 of 25 scrambled copies come close), and the
right alias is now clear. But the rough spectrum hints at hydrogen (2.9 sigma) and the outbursts are too short and rare. A spinning magnetic white dwarf in an
ordinary binary fits better (about 0.75, against 0.10 for a helium system). No earlier report of the period was found.

## Data check not done

**Lead 3, TIC 324851034: one 11 hour dip in April 2026.** No earlier report found (about 0.88 unreported), but the Planet Hunters forum and several large lists were
not read. **The data check was not done here**: that checker stopped at an approval prompt at about 07:03 UTC and was left there for the owner. The main hunt session
says its own skeptic passed the dip, but also found that dilution by another star of up to five times fits equally well; I have not seen or checked that work.
The dip time may need a correction of some minutes, because a known fault in the QLP light curves covers this sector.

## Limits of these checks

- "No earlier report found" means not found in what could be opened. SIMBAD was offline; TNS, the Planet Hunters forum, parts of GitHub and some very large
  tables were mostly not readable. Each report lists its own gaps.
- The probabilities are the checkers' judgement, not calculations.
- This repository is public, so these leads and the hunters' notes can already be read by anyone.
- My own second look covers leads 1, 2, 6, 9 and the first star of lead 10. Lead 11 rests on the two checkers' separate calculations, and lead 12b on the data checker.
