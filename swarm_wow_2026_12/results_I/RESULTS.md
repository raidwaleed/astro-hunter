# Hunt I: the Solar System. Results, 25 December 2026

Eight hunters, four skeptics, then checks by the session lead. Everything here is an **unconfirmed candidate**.
"Nobody reported it" always means "we did not find a report in the places listed", no more.

**Short answer:** the finished fast-spin search is the best part. Seven asteroids seem to spin faster than a loose pile of rubble
normally can, and (28874) Michaelchen, 3 km across and turning once in 1.735 hours, is the most striking.
Besides those: one first orbital period for an already suspected asteroid moon, and two weak meteor showers.

## Survivors, best first

### Fast spinners

Asteroids over about 300 m almost never turn faster than once in 2.2 hours, because a pile of rubble would fly apart.
"Density needed" is what a strengthless body would need to hold together. Ordinary stony rock is about 3.3 to 3.5 g/cm3.

| Asteroid | One turn | Size | Brightness swing | Density needed | Main search | Separate code | Gaia alone |
|---|---|---|---|---|---|---|---|
| **(28874) Michaelchen** | 1.7351 h | 3.0 km (measured) | 0.20 mag | 4.3 | -79 | -41 | -7 |
| **(86464) 2000 CU62** | 2.1083 h | 1.6 km (guess) | 0.39 mag | 3.4 | -68 | -44 | -10 |
| **(69235) 1978 VS3** | 1.854 h | 1.7 to 4 km (guess) | 0.27 mag | 4.0 | -46 | -29 | -8 |
| **(157240) 2004 RE100** | 2.022 h | 2 to 5 km (guess) | 0.14 mag | 3.0 | -26 | -12 | -15 |
| **(230476) 2002 TA3** | 2.052 h | 1.1 km (guess) | 0.38 mag | 3.6 | -31 | -36 | -12 |
| **(89518) 2001 XH62** | 2.087 h | 1.6 to 4 km (guess) | 0.13 mag | 2.8 | -24 | -12 | -4 |
| **(64185) 2001 TT67** | 2.114 h | 1.9 km (measured) | 0.13 mag | 2.8 | -25 | -16 | -5 |

The last three columns are log10 chance probabilities at that spin rate for a single trial, so more negative is stronger. "Gaia alone" uses no ground data.
Bar to beat: of 2,242 asteroids whose data were scrambled, the strongest false signal in the main search was -11.4.
For the five new ones, the fast signal is the strongest one at any rate between 1 and 50 brightness cycles a day.
The last two rows need no more density than ordinary rock, so they are fast but not extreme.

- **Michaelchen** is listed as rocky (S type). A turn of 3.47 or 5.21 h with more humps per turn would need extra signals that are not there
  (-3.7 at best), but it cannot be strictly excluded.
- **2004 RE100 has a conflicting published period:** 6.46 h (uncertainty 1 h) in Cellino et al. 2024, from Gaia DR3.
  The ground data show nothing at 6.46 h or its multiples (-4.0 at best).
- **Pan-STARRS alone** sometimes prefers a rate one cycle a day away (2004 RE100, 2001 XH62, 2001 TT67, Michaelchen). This is the usual once-a-night
  ambiguity. All stations together, and the non-Pan-STARRS stations alone, pick the periods in the table.
- We found no published period for the other new ones in the light-curve database, JPL, SsODNet, seven recent papers
  on asteroid spins (2025 and 2026), GitHub, Zenodo or a web search. Rubin's period table could not be read, so a Rubin claim is possible.
- Michaelchen is not unique on paper: the light-curve database lists 235 objects at least this fast and this bright,
  but none of those periods has its top quality grade.

**Right at the limit, real but unremarkable:** (124431) 2001 QD247 at 2.287 h, (62047) 2000 RE66 at 2.332 h, (111320) 2001 XW75 at 2.266 h,
(161553) 2004 XV102 at 2.187 h, (189252) 2004 TW19 at 2.291 h, (16755) Cayley at 2.327 h, (131644) at 2.329 h
and, more weakly, (88889) at 2.236 h.
**Likely but not confirmed:** (51635) 2001 HA48 at 2.189 h and (132398) 2002 GN99 at 2.260 h. The main search is strong (-21 and -20),
but the separate code did not pick either as its best period.
**Not confirmed by the separate code:** 27673, 99660, 136906, 7079, 32671, 126202, 94682, 27327, 85347, 89519, 34404, 142526 and 68670.
Twelve more signals between 2.26 and 2.34 h and five shorter than 1.1 h (two of them mostly TESS data) passed the scrambled-data bar but were not checked further.

*To settle any of these:* one night of continuous brightness measurements on a 1 to 2 m telescope. Michaelchen first.

Details on the two found in the first round:

**(69235) 1978 VS3 seems to turn once every 1.854 hours.**
It is probably 1.7 to 4 km across (brightness H 16.14; the size is a guess, no albedo is measured).
Without internal strength it would need a density of about 4 g/cm3, more than ordinary rock.
The period was found in raw Gaia DR4 brightness data. Gaia's own pipeline throws away every period below 2.4 h, which is why the gap was open.
Three separate codes then found it in ground-survey magnitudes from the Minor Planet Center:

| Who | Data points | log10 chance probability | Best scrambled run |
|---|---|---|---|
| Hunter | 926 | -46 | not directly comparable |
| Skeptic | 1,141 | -40 | -9.2 |
| Session lead | 1,175 | -29 | -6.4 |

The lead's run also shows a weaker once-per-turn signal (0.046 +- 0.010 mag) and nothing significant at the frequencies a
doubled period would add. That supports 1.854 h, although a longer period with three or four brightness peaks per turn is not strictly excluded.
Not unique: the light-curve database lists 61 objects at least this fast and this bright, but only 2 of them with a top-quality period.

**(230476) 2002 TA3 seems to turn once every 2.052 hours.**
About 1.1 km across, listed as rocky (S type). Same method, same three codes (log10 probability -31, -37, -36; best scrambled run -10.5 and -4.9).
Pan-STARRS alone and all other stations alone give the same period. It is only modestly past the limit
(needs about 3.6 g/cm3), so it is less striking.
Its exact period has a small ambiguity between 2.0521 and 2.0523 h.

### Other leads

**Asteroid moon: (6051) Anaximenes, a first orbital period, 3.090 days, for a suspected moon.**
The moon itself was already suspected from its light curve (Manzini and Behrend 2021, listed in Johnston's archive).
We found no published orbital period. Gaia DR4 positions of this 9 km asteroid wobble by 2 to 3 km with that period.
- For it: three codes give 3.0895 to 3.0900 d as the best period. The path comes out nearly circular, as a real moon's would.
  The orbit's axis lies about 11 degrees from the published spin axis, roughly a 1% coincidence.
- Against it: there are only 86 Gaia passes. When the data are cut in half, only some halves find the period.
  The skeptic's null test gave 0 matches in 1,500 scrambles, but the lead's more flexible fit gave 3 in 327, about 1%.
  None of the two whose path shape was recorded was near circular. About 8,600 asteroids were searched,
  so the wobble alone does not exclude chance.
- *To settle it:* the moon and the asteroid should cross in front of each other around February to June 2027 (months uncertain).
  Amateur-size telescopes could see that.

**A weak meteor shower around 27 February (lead A).**
Solar longitude 338.9, from RA 240.3, Dec +45.9 (Hercules), 42.5 km/s. In Global Meteor Network data the skeptic counts 99 meteors
where 15 to 25 are expected; the excess is clear in 2023, 2025 and 2026. No known parent body.
Two older networks (SonotaCo, CAMS) lean the same way but do not confirm it on their own.

**A weak meteor shower around 11 October (lead B).**
Solar longitude 198.1, from RA 156.9, Dec +67.2 (Ursa Major), 51.5 km/s. The skeptic counts 84 where 16 to 24 are expected,
with an excess in all eight years. SonotaCo adds 6 against 1.3. It may be related to the October Ursae Majorids, 7 degrees away.
Neither shower is in the official shower list of 23 December 2026. Several groups are searching the same data now,
so either could be claimed by someone else any week.
*To settle both:* a check by the network's own team, and the returns of 27 February and 11 October 2027.

## Weakened

- **Meteor lead D (about 5 August, Fornax, solar longitude 132.8, 56 km/s).** The clump is real, but it may be the late part of a longer
  stream: there is an unlisted neighbour at longitude 127 to 131. Its rate fell sharply in 2026.
- **Two smaller meteor clumps.** C (178.1, Ursa Major) is clean, but 24 of its 31 meteors are from 2025 and 2026.
  J (343.5, Hercules) is strong in SonotaCo (14 against 2.1) and absent in CAMS.
- **(14254) 2000 AT64, a possible moon at 1.638 days.** Most half-data tests fail. **(1741) Giclas**: the period is not secure (not given to a skeptic).
- **(2021 XZ3), A/2019 G3, C/2016 S1, locked to Jupiter while moving backward or nearly so.** The lock is reproduced in 60 of 60 clones each,
  but about a quarter of 112 known backward-moving objects do the same. 2021 XZ3 is a small new entry at most.
  A/2019 G3 may already be in Li et al. 2019, a table nobody here could open.
- **2026 EW147, possible 2020 and 2021 images** of a distant object: too faint, and 2% of random trials do as well. Not given to a skeptic.

## Already known

- **2025 ON9, a Mars horseshoe companion.** The motion is real (101 of 101 clones for 7,000 years each way), but a public GitHub project
  described it on 10 November 2026 and another listed it on 16 November.
- **2024 WA14, a Mars quasi-satellite.** Mentioned in Skydex, and its 24-day arc is too short for a firm claim.
- **C/2026 P2 (PANSTARRS).** Jupiter will throw it out of the Solar System after passing at 0.32 au in April 2029. CBET 5734 has the numbers.
- **2026 DE92.** Our blind search found it in 2014 and 2016 images, but the same link went onto Zenodo on 22 December 2026.
  The two orbits agree well (closest point to the Sun 50.84 against 50.85 au), a good test of the method.
- **P/2024 OC2 with asteroid 2015 DA54.** The link was already suggested on the BAA comet page. Our clone test supports a shared origin
  (300 comparison orbits never came as close), but does not prove a split.
- 2010 XS58, 2014 JB80 (Uranus), 2022 OU15, 2025 NE203 (Neptune), and several companions of Earth and Venus: published or listed.

## What was searched

| Topic | Searched | Result |
|---|---|---|
| coorbital | 1,941 objects near the orbits of Venus, Earth, Mars; 393 poor Mars orbits not screened | nothing unlisted |
| trojan | 268 forward and 148 backward orbits near the giant planets | 3 ordinary Jupiter locks |
| interstellar | 877 JPL orbits with clones, 227 MPC comets | no new object from outside |
| farobject | 8,484 distant objects; own orbit fits for 52; 24 of 184 resonance tests | nothing solid |
| fastspin | 9,242 asteroids without a period, now complete: 8,845 searched with the final method, 12 had too few measurements, 382 already had a clear slow Gaia period; tumblers not searched | 7 fast spinners |
| wobble | 8,620 asteroids, 555,262 Gaia passes | moon of 6051 |
| meteors | 3.85 million GMN orbits, 363 fireballs; broad showers not covered | 2 weak showers |
| splitcomet | 1,882 long-period objects; 1,022 comets against 4,485 asteroids | no new pair |


## Failed or missing checks

- Not readable: Li et al. 2019 table (A&A, 403), Carruba et al. 2026 full text, Behrend's light-curve page, the Rubin DP2 rotation table
  (9,417 objects), Minor Planet Mailing List, NOIRLab archive API, Fink. A direct CBET search for Anaximenes was not done.
- GitHub code search by designation was run for the fast spinners and Anaximenes and found no claim. For the meteor leads only two rough keyword searches were run.
- Not read for the meteor leads: eMetN 2023 to 2025, the Jenniskens Atlas, CAMS maps after 2016.
- The session lead checked the fast spinners and Anaximenes on the raw data. The five new fast spinners were not given to a separate skeptic; both codes are the lead's or adapted by the lead. The meteor counts rest on the hunter and one skeptic.

- Zenodo lookups for 2026 FZ35, 2025 OK742 and 2026 EP142 were not done. None is a lead.
- The final spin search ignores periods under 0.48 h. Its signals near 0.50 h come from the TESS spacecraft's (station C57) sampling and were dropped.

## Things that went wrong

- The hunters' instructions said rebound 5.2.5; installing `assist` had left 4.6.0. One skeptic then upgraded it by mistake for about a minute
  (07:51 to 07:52 UTC). Two runs loaded 5.2.5 in that minute: one on A/2019 G3 and one for the farobject hunter. No survivor depends on either.
- One hunter stopped its own jobs with a command that could also hit others'. The trojan clone runs were checked and are complete.
- The CAMS server refused the default download client, and a skeptic fetched the public file with a browser-type name instead.
  The CAMS counts are supporting evidence only.

## Lesson for later hunts

Search GitHub code for the bare designation first. It showed in seconds that two of our leads were already public, after web and arXiv searches had missed it.

Notes and scripts: `h/<topic>/` for hunters, `s/sk1` to `s/sk4` for skeptics, `s/me` for the lead's own checks,
`s/fs2` for the completed fast-spin search.
