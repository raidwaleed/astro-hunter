# Hunt group B: interim result (07:35 UTC, 25 December 2026)

Fifteen of 18 hunters have finished, and 2 of 6 skeptics. Every object below is an **unconfirmed candidate**. The final ranking replaces this file when the run ends.

## Rechecks by this session (own code, raw archive data, 25 December 2026)

### J0230+5950 in the open cluster Stock 2: the membership holds; what the dark companion is stays open
Gaia DR4 465093354131112960, RA 37.53152, Dec +59.84649. The object is a **known** neutron star candidate (El-Badry et al. 2024). The new part is the link to the cluster.

- **Motion:** 388 stars within 1 degree of the cluster centre give the cluster motion. After perspective correction this star is off by (+0.9, -0.7) km/s, using the bias-corrected parallax of 2.563 mas.
- **Null test:** of 113 stars within 1 degree of the target and at its parallax, 38 (including the target) share the cluster motion within 1.5 km/s. Sixteen control areas of the same size in velocity space hold 0 to 2 each, 3 in total. The expected field contamination is therefore about 0.2 stars among 38.
- **Velocity along the line of sight:** my orbit fit to 72 valid DR4 visits, with the period fixed at the DR4 value, gives a systemic velocity of 10.5 +- 0.7 km/s. The cluster predicts 10.1 at that position, and the published value is 9.4 +- 0.4. The fit is poor (chi2 167 for 67 degrees of freedom), so the real error is nearer 1.1 km/s. The fit was not needed to choose the star.
- **Place in the colour-magnitude diagram:** absolute magnitude 5.15, against a median of 4.90 and scatter of 0.62 for 70 members of the same colour.
- **Weak points:** it lies 24 pc from the centre, so it is an outer member. A web search found nobody naming both the star and the cluster, but it is a row in the December 2026 CCATS member table, so "unreported" means "not singled out". I did not re-derive the companion mass. A massive white dwarf of about 1.3 solar masses is still possible, and the small offset from the cluster motion (little or no kick) arguably favours it.

### Gaia DR4 5380578244942648704, the fast blue star: no velocity obtained
- DR4 has 50 visits for this star. All 50 velocities are flagged invalid, with a signal-to-noise near 1 per visit.
- I added the 50 spectra together (about 9 per pixel) and fitted five hydrogen lines at one shared velocity. There is no detection: the improvement in chi2 is 20, while random line positions give a median of 38, and the two halves of the data disagree (+1000 and -720 km/s).
- **Control test:** the same code gives sharp velocities for two hot stars with catalogued velocities (+40 against +48 km/s, and +20 against +36). With this star's own noise added to them, it recovers the right velocity within 150 km/s in 85 of 96 trials, with a typical chi2 improvement of 75 to 130.
- So the failure here says something: the hydrogen lines look weaker than in ordinary hot stars of this kind. The star may not be the normal 5-solar-mass star the distance check assumed. This is a hint from two control stars, not a measurement. Whether the star is unbound still rests on the parallax alone.

## Leads that skeptics have tested
| Lead | Verdict | In short |
|---|---|---|
| Wolf 489 (white dwarf, 8 pc) | survives | Moving away at about 125-160 km/s. The skeptic found the line shift was already noticed in 2021 and that DR4 lists the velocity, so only partly new |
| WDJ092345.74-302148.46 (white dwarf, 47 pc) | survives | Its motion bends at 7.5 sigma. The cause is unknown; a giant planet or brown dwarf is one option |
| Gaia DR4 4906032943405291776 (red dwarf, 69 pc) | survives | Dark companion of 0.126 +- 0.004 solar masses, probably two bodies; brown dwarfs are only one option |
| Gaia DR4 5380578244942648704 (fast blue star) | weakened | Astrometry reproduced. The chance that it is unbound falls to 0.29-0.68 at the least favourable velocity |
| HD 222029 | weakened | Orbits real, but two faint ordinary stars explain the companion. A public GitHub list already flags it as dark |
| Gaia DR4 6805951244786192768 | weakened | Looks like an ordinary very-low-mass triple as easily as a brown dwarf pair |
| Gaia DR4 2179436456644102912 | already known | Named in a public GitHub log |

## Leads not yet tested by a skeptic
- SDSS J1700+4224, J1608+0745 and J1142+2201: possible pairs of heavy white dwarfs; the first two would total about 1.8 solar masses.
- Gaia DR4 6000516440103015168 (eRASS J152318.8-441941): red giant with a 5.72-day companion and strong X-rays.
- Wide companion of HIP 65426 (AllWISE J132457.94-513238.2), and HD 253662 with its known L-type companion.
- Gaia DR4 5267765603155457408 and TYC 9224-2531-1: weak neutron star candidates.

No lead: `nsastro`, `bhrv`, `d6`, `ejected`, `flyby`. Still running: `chem`, `extremeorbit`, `spider`.
