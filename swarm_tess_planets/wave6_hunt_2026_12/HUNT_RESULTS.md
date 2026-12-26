# Wave 6 results (2026-12-22)

**Outcome: two unpublished planet candidates, both unconfirmed.** Neither is a discovery or a confirmed planet.

| | TIC 410308061 | TIC 276217653 |
|---|---|---|
| Star | close pair of red dwarfs, 43 pc | single red dwarf, 150 pc |
| Period | 0.892126 d | 3.233195 d |
| Size if it is a planet | 1.5 to 1.7 Earth radii | 3.8 to 4.1 Earth radii |
| Strength in the searched data | 9.8 sigma | 9.1 sigma |
| Seen again in data the search did not use | sector 13, 6.6 sigma (SPOC 2-minute) | sectors 11 and 38, 4.4 and 4.0 sigma |
| Strongest reason it might be false | a faint eclipsing pair bound to the system, unresolved; and the host star is unknown | an unresolved or background eclipsing pair; no sharp image exists |
| What would settle it | a transit seen from the ground with the two stars separated, plus a high-resolution image | a transit seen with 1" to 2" images (0.45 %, about 5 sigma with a 0.6 m telescope by our estimate), plus a high-resolution image |
| Details | [candidates/TIC410308061.md](candidates/TIC410308061.md) | [candidates/TIC276217653.md](candidates/TIC276217653.md) |

## Correction (2026-12-22, after the first publication)

The count of transits treated every sample as 10 minutes long. In sectors 1 to 26 a sample lasts 30 minutes, so short transits there were not counted, and the three gates that use the count
(at least 3 transits, no single transit dominates, transits present throughout) could judge wrongly. An automated code review of the pull request found this. All 3,200 stars it could affect
were measured again from their light curves; the gates themselves did not change.

- **Neither candidate is affected**: no data from sectors 1 to 26 went into the search of either star.
- 15 stars now pass that had been rejected. None is a candidate: the pixel test cannot place any of them, and 14 dip in step with at least one other star, as instrument effects do.
- 6 stars that had passed no longer do. One is 328805231, a real eclipse that the search had found at a third of its true period, so two dips in three are missing.
- 275 survivors become 284, and 52 on their target star become 50. All numbers below are the corrected ones.

## What was searched

55,539 K and M dwarfs within 400 pc (9 < T < 14), chosen from Gaia, each with at least two sectors of public QLP full-frame light curves and at least one in sectors 100 to 105.
No TOI or CTOI. All 55,539 were searched without error, for periods of 0.5 to 14 d. First list 39,841; second list 15,698 (strips of sky the first Gaia download had missed).
Selection and gates were written down before the search ([GATES.md](GATES.md)) and never changed. Every star searched is in `searched_stars.csv.gz`.

## Detection rate

- Known planets (162 hosts, pilot): the right period in 140 (86 %), and through all gates in 121 (75 %).
- Injected transits (400 targets, periods 0.6 to 12 d), share that is found and passes every gate:

| Earth radii | P 0.6 to 2 d | 2 to 5 d | 5 to 12 d |
|---|---|---|---|
| 1.5 to 2.5 | 19 % | 9 % | 3 % |
| 2.5 to 3.5 | 43 % | 7 % | 18 % |
| 3.5 to 5 | 52 % | 88 % | 50 % |
| 5 to 7.5 | 80 % | 79 % | 80 % |
| 7.5 to 11 | 89 % | 94 % | 95 % |

Each cell rests on 14 to 42 injections, so single values are uncertain by about 10 points. Small planets are mostly missed, so finding few of them says little about how many exist.

## Counts at each gate

| Step | Stars left |
|---|---|
| Searched | 55,539 |
| Best signal at S/N 7 or more | 17,277 |
| S/N 8 or more with red noise included | 6,797 |
| Red noise under 2 | 6,283 |
| At least 3 transits | 5,387 |
| No single transit dominates | 2,399 |
| Transits present throughout | 2,275 |
| No deeper dips elsewhere | 2,128 |
| No secondary eclipse | 1,975 |
| Odd and even dips agree | 1,674 |
| Not from one sector only | 1,375 |
| Box-like | 1,345 |
| No aperture dependence | 297 |
| Under 16 Earth radii | **284** |
| Pixel test: on the target | 50 |
| Pixel test: on a neighbour | 54 |
| Pixel test: cannot tell | 180, of which 142 at 12.4 to 14.1 d, the period of the spacecraft orbit |

## False alarms

The same search and gates on 3,000 of the stars with the light curve turned upside down (no transit possible): 15 pass, against 16 for the real light curves of the same stars.
Eight of the 15 lie at 12.4 to 14.1 d. The other seven scale to about 130 (+-49) false alarms among the 134 survivors at shorter periods. Flares become dips in this test, so it
overstates the number, but **passing the gates is by itself weak evidence**. With periods under 5 d, one passed (S/N 8.4); above S/N 9 and under 10 d, none did, which only limits
the rate to under 1 in 1,000 stars. What supports the two candidates is their return at the predicted time in data that were not searched, not their S/N.

## The 50 survivors on their target star, and one real eclipse outside them

| Group | Stars |
|---|---|
| Unpublished candidates | 410308061 (searched as 1923244057), 276217653 |
| Unlisted eclipse, probably a small star | 394517146 (34.39 d; Gaia velocities scatter too much for a planet) |
| Real, companion of unknown nature, present in raw public tables (not one of the 50, see the correction) | 328805231 (18.51 d, probably a low-mass star or brown dwarf) |
| Already listed, but we find no room for a star | 144323895 (listed as an eclipsing binary), 92320745 (in RAVEN's signal list, no claim): giant planet or brown dwarf, unconfirmed |
| Weak, still open | 466172336, 254409641, 217923916, 364658064 |
| Already claimed or listed by others | 31 more, one by one in [vetting_log.md](vetting_log.md) |
| Rejected (eclipsing binaries, spotted stars, dips that come and go) | 10, same file |

Of the 50, 33 had already been claimed or listed by others: the search works, and being first is the hard part.

## Novelty checks and what is unverified

Checked for the two candidates, none lists them: ExoFOP TOI and CTOI (fresh download 2026-12-22 through `exofop_lists`, by number and position), NASA Exoplanet Archive, SPOC TCE tables,
T16, RAVEN, ExoMiner++ 2.0, VSX (VizieR copy), Gaia DR3 and DR4 variability tables, TESS eclipsing binaries (Kostov et al. 2025, Prsa et al. 2022), DIAmante (Montalto et al. 2020), Olmschenk et al. (2021), Zenodo by number, arXiv full texts,
web search, 15 GitHub projects.

Not verified:

- **SIMBAD could not be reached** (Strasbourg returns "page unavailable", the mirrors do not answer). This is not a pass.
- Private or unnamed candidate lists: several projects say they hold some back.
- No candidate has a high-resolution image, a ground-based transit or a mass. Neither is statistically validated: TRICERATOPS gives 0.41 (host star unknown) and 0.21 (it cannot use
  the centroid).
- Gaia mass limits assume circular orbits.

## Next step: one ground-based transit of TIC 276217653

A request for one transit was emailed on 2026-12-22 to an astronomer whose team uses suitable telescopes in Chile. No reply yet, and no time is agreed.
It asks one question: does this star dim, or a neighbour?

- One-page target sheet: [observing_request/TIC276217653_target_sheet.pdf](observing_request/TIC276217653_target_sheet.pdf) (coordinates, neighbours to check, nine dates from La Silla)
- Best nights in 2027: 11-12 May (mid-transit 06:03 UT) and 6-7 June (02:50 UT), each +- 7 minutes
- Ephemeris refitted with all five sectors: BJD_TDB 2461528.0590 +- 0.0045, P 3.233195 +- 0.000007 d. The earlier one put 2027 transits 6 minutes too early.

Nothing has been submitted to a catalogue or journal.
