# Follow-up request: two unconfirmed TESS transit candidates

Prepared 2026-12-22. Both are **unconfirmed candidates** found in public TESS full-frame data. Neither is a TOI or CTOI, and
neither has ground-based data that we know of. A null result or a false-positive verdict is just as useful as a detection.

| | TIC 276217653 | TIC 410308061 |
|---|---|---|
| **What is needed first** | one transit in 1" to 2" images, showing which star dims | high-resolution image of the pair, looking for a third star |
| RA, Dec (ICRS, epoch 2027.3) | 14:57:44.2, -40:42:21 | 19:56:07.2, -54:43:00 |
| Gaia DR3 | 6197244874460979328 | 6641276181407242112 and 6641275429787373696 |
| Star | red dwarf, 3560 K, 0.50 to 0.53 solar radii, 150 pc | two red dwarfs 0.91" apart, 43 pc |
| Magnitudes | G 14.73, T 13.60, J 12.2 | G 12.23 and 12.73; T 11.14 and 11.61 |
| Period (d) | 3.233174 ± 0.000008 | 0.8921236 ± 0.0000012 |
| Mid-transit (BJD_TDB) | 2460777.9576 ± 0.0015 | 2459918.1984 ± 0.0015 |
| Timing error in 2027 | about 5 min | about 3 min |
| Duration | 1.4 h | 0.96 h |
| Depth | about 0.45 % | about 0.05 % of the pair's light; about 0.08 % on the brighter star or 0.13 % on the fainter |
| Size, if a planet on this star | 3.8 to 4.1 Earth radii | 1.5 (brighter) or 1.7 (fainter) Earth radii |

Timing errors are statistical (bootstrap over transits). The TIC 410308061 times are about 5 minutes earlier than the
ephemeris in the candidate note, from a refit that adds sector 13; please allow a wider margin.

## TIC 276217653: a 1 m telescope can test this

**For.** 9.1σ in sectors 65, 102 and 103. The dip returns at the predicted time in sectors 11 and 38, which the search did not
use: 4.4σ and 4.0σ, or 4.5σ and 2.8σ in a second measurement with separate code. No secondary eclipse, odd and even transits
agree. Gaia RUWE is 1.00 and its velocities show no sign of a stellar companion in this orbit.

**Against.** An unresolved or background eclipsing pair fits as well. A G 18.3 star 15.5" away could cause the dip with a 12 %
eclipse; the TESS pixels disfavour it at 3.8σ but do not exclude it. TRICERATOPS false-positive probability: 0.21.

**Asked for.** One full transit with at least 45 minutes either side, in a red filter, resolving the star at 15.5". Then a
high-resolution image.

| Mid-transit (UTC) | Site | Altitude | Moon distance |
|---|---|---|---|
| 2027-02-23 15:43 | Australia (Siding Spring) | 52° | 47° |
| 2027-03-15 01:16 | South Africa (Sutherland) | 77° | 153° |
| 2027-03-18 06:51 | Chile (Cerro Tololo) | 72° | 112° |
| 2027-03-27 23:37 | South Africa (Sutherland) | 69° | 27° |
| 2027-03-31 05:13 | Chile (Cerro Tololo) | 64° | 61° |
| 2027-04-06 16:24 | Australia (Siding Spring) | 80° | 136° |
| 2027-04-09 21:59 | South Africa (Sutherland) | 60° | 162° |
| 2027-04-13 03:35 | Chile (Cerro Tololo) | 56° | 131° |
| 2027-04-19 14:46 | Australia (Siding Spring) | 79° | 45° |
| 2027-04-22 20:22 | South Africa (Sutherland) | 51° | 18° |
| 2027-04-26 01:57 | Chile (Cerro Tololo) | 47° | 45° |
| 2027-05-02 13:08 | Australia (Siding Spring) | 72° | 118° |

Full transits only: Sun below -12° and star above 30° from 45 minutes before the transit to 45 minutes after. All 31
opportunities in 2027 are in [transits_TIC276217653_2027.csv](transits_TIC276217653_2027.csv).

## TIC 410308061: imaging first

**For.** 9.8σ in the search, seen in five sectors from 2019 to 2026. Sector 13 was not searched and shows it in SPOC 2-minute data
at 6.6σ (6.2σ in a second measurement with separate code). No secondary eclipse, odd and even transits agree. Gaia velocities
exclude a companion above about 9 Jupiter masses in this orbit, but the two spectra overlap at 0.9".

**Against.** We do not know which star dims. A faint eclipsing pair bound to the system is not excluded. TRICERATOPS gives a
false-positive probability of 0.41 and is weak evidence here.

**Asked for.** Speckle or adaptive-optics imaging of the pair. A transit at this depth is probably out of reach of most ground-based
telescopes; space photometry, or a large telescope that separates the pair, would be needed. Dates are given in case they help.

| Mid-transit (UTC) | Site | Altitude | Moon distance |
|---|---|---|---|
| 2027-03-30 01:56 | South Africa (Sutherland) | 42° | 31° |
| 2027-04-05 07:48 | Chile (Cerro Tololo) | 41° | 72° |
| 2027-04-07 02:37 | South Africa (Sutherland) | 52° | 92° |
| 2027-04-13 08:29 | Chile (Cerro Tololo) | 52° | 149° |
| 2027-04-18 16:56 | Australia (Siding Spring) | 48° | 105° |
| 2027-04-24 01:23 | South Africa (Sutherland) | 51° | 46° |
| 2027-04-26 17:37 | Australia (Siding Spring) | 58° | 31° |
| 2027-04-30 07:15 | Chile (Cerro Tololo) | 51° | 48° |
| 2027-05-02 02:04 | South Africa (Sutherland) | 60° | 66° |
| 2027-05-04 18:18 | Australia (Siding Spring) | 65° | 95° |
| 2027-05-05 15:43 | Australia (Siding Spring) | 47° | 105° |
| 2027-05-08 07:56 | Chile (Cerro Tololo) | 60° | 135° |

All 143 opportunities from January to mid-October 2027 are in [transits_TIC410308061_2027.csv](transits_TIC410308061_2027.csv).

## Novelty and limits

- Not found in ExoFOP TOI or CTOI, NASA Exoplanet Archive, SPOC TCE tables, VSX, RAVEN, ExoMiner++ 2.0, T16, Zenodo or arXiv.
- **SIMBAD was offline** and could not be checked. Private candidate lists cannot be checked.
- Passing our automated gates is weak evidence by itself: inverted light curves passed almost as often (14 against 17 of 3,000).
  The case rests on the dips returning in sectors that were not searched.
- The analysis was carried out with AI assistance (Claude) and has not been checked by a professional astronomer.

Full notes: [TIC 276217653](https://github.com/raidwaleed/astro-hunter/blob/43d19aa/swarm_tess_planets/wave6_hunt_2026_12/candidates/TIC276217653.md), [TIC 410308061](https://github.com/raidwaleed/astro-hunter/blob/43d19aa/swarm_tess_planets/wave6_hunt_2026_12/candidates/TIC410308061.md),
[how the search was done](https://github.com/raidwaleed/astro-hunter/blob/43d19aa/swarm_tess_planets/wave6_hunt_2026_12/HUNT_RESULTS.md).

Times were made with `fit_ephemeris.py` and `predict_transits.py` in this folder. Mid-transits are converted from barycentric
time to UTC at each site.
