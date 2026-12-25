# Check list 1: stars, planets and dark companions

Every line is an **unconfirmed candidate** from hunts A, B or C. Two checkers per line, working apart:
**D** (data) and **P** (prior claims). Hunter notes are leads to test, not facts. Where to read them:

- A: `swarm_wow_2026_12/results_A/hunters_interim.json` (full lead text) and `results_A/h/<topic>/notes.md`
- B: `git show origin/claude/wow-hunt-b:swarm_wow_2026_12/results_B/h/<topic>/notes.md`
- C: `git show origin/claude/wow-hunt-c:swarm_wow_2026_12/results_C/h/<topic>/notes.md`

| # | Lead | Hunt / topic | What must be tested |
|---|---|---|---|
| 1 | TIC 253137685, DR4 6061439039372024320: companion of about 90 Jupiter masses crossing an M dwarf every 41.9 d | A mono | Transit depth and time in TESS S11 and in Gaia epoch photometry; does the DR4 orbit predict the transit time; mass and radius with honest errors; the G 19.2 neighbour |
| 2 | TIC 401319657: Jupiter-sized single 7 h transit in 2023, and two low Gaia passes in 2017 | A mono | Is the TESS dip on the star and free of scattered light; are the Gaia points real; which periods survive; any other TESS sector |
| 3 | TIC 324851034: 11 h single transit in April 2026, possible cold Jupiter | A mono | Re-extract from pixels with two apertures and a difference image; centroid; blend limits; sector-edge and momentum-dump times |
| 4 | TIC 311141468, DR4 5414698461574478848: about 95 Jupiter masses crossing an F star every 1.44 d | A bdtransit | Epoch velocities refit; transit depth by sector, odd against even; dilution; ellipsoidal mass; stellar radius |
| 5 | TIC 389660193, DR4 6576980559641617280: 0.03% dip every 7.2 h, slightly smaller than Earth if real | A ultrashort | Independent light curve (SPOC, TESScut, not QLP); true period 0.300 or 0.600 d; difference image; flipped and shifted null |
| 6 | TIC 311388751, DR4 264095786684872448: quiet Sun-like star with colour-dependent dips in 2018-2020 | A dipper | Gaia flags and image-quality columns during the dip; ZTF raw images; close pair or scan-angle effect; infrared excess |
| 7 | HD 222029, DR4 1992958288135288192: dark 1.3 to 1.5 solar-mass outer body in an A-star triple | B multiorb | Refit both orbits; can a pair of K dwarfs hide there (infrared excess, spectrum); inner mass used |
| 8 | DR4 4906032943405291776, 6805951244786192768, 2179436456644102912: late M dwarfs with dark companions of 0.11 to 0.125 solar masses, so perhaps two brown dwarfs | B bdmass | Refit epoch astrometry; host mass; would a single star at that mass show up in the light or the infrared; parallax zero point |
| 9 | White dwarfs J1700+4224, J1608+0745, J1142+2201: pairs with a total mass of 1.7 to 1.85 solar masses? | B dwd | Surface gravity from the spectra themselves; parallax; one helium-rich or magnetic star instead of a pair |
| 10 | DR4 5229246244802032512 and 5267765603155457408: giants with dark companions of 1.3 to 2.5 solar masses, P 26 to 33 yr | B accel | Is the period range really constrained; can a pair of normal dwarfs explain it; velocity zero points between surveys |
| 11 | Luhman 16 A passing about 0.09 arcsec from DR4 5353625164808386816 in 2036.44 | C futurelens | Redo the prediction from published orbits and DR4; are the A and B labels swapped in DR4; source really at that position; published predictions for Luhman 16 |
| 12 | ASASSN-20hy, DR4 4300742996226208128 (23.09 min signal), and DR4 2204136882281518080 (J2205+6156, months-long blue outbursts): helium-transfer binaries? | C ultracompact, amcvn | Period and aliases from raw ZTF or ATLAS; second outburst in independent data; hydrogen in any spectrum |
