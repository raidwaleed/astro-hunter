# Group B results (final report, 2026-12-25)

Every object below is an **unconfirmed candidate**. 18 topics were searched and 12 of them returned 21 leads. Skeptics' verdicts: 10 survive, 7 are weakened, 4 are already known. No lead was shown to be a false signal, but for several the exciting reading was cut down.

Score = P(real) x P(unreported) x remarkable (0-10). The probabilities are the skeptics' and are judgements, not computed values. "Real" does not mean the same thing in every row, so each row says what it covers. The "remarkable" marks are the hunters', except the nine I lowered (listed under the table). Differences of less than about 1 point mean nothing.

Leads 1 (J0230+5950) and 4 (the fast blue star) were also rechecked from raw data by this session; see the last section.

## Best lead: J0230+5950, a known dark-companion star that appears to belong to the star cluster Stock 2

- **Position:** RA 37.5315, Dec +59.8465. Gaia DR4 465093354131112960, G = 13.1, about 390 pc.
- **What is already known:** the object itself. El-Badry et al. 2024 listed it as one of 21 neutron-star candidates: a Sun-like star circled every 1,035 days by something dark of about 1.26-1.40 Msun.
- **What seems new:** it moves with, and lies on the colour-brightness sequence of, the open cluster Stock 2 (published ages 230-450 Myr). That would give the dark object an age limit and a birthplace. The link exists only as a row in the CCATS cluster catalogue (arXiv 2612.39517, 23 December 2026). Neither the hunter nor the skeptic found anyone pointing it out.
- **Why it is believed:** its sky motion is within about 1.1 km/s of the cluster's. Its line-of-sight velocity, from ground-based spectra, is 9.4 +/- 0.4 km/s against about 10.3 predicted. Gaia DR4 lists a 2.94 +/- 0.22 day rotation period, which suits a young star. The skeptic puts chance contamination at about 0.5-1% once velocity is included.
- **What it probably is:** a very heavy **white dwarf** is at least as likely as a neutron star. Moving with the cluster to about 1 km/s means almost no birth kick. Do not call it "a neutron star in a cluster".
- **Weak points:** it is 24 pc from the centre, farther out than about 85% of bright members, so it may be in the halo or tail or no longer bound. The full VizieR search hung and SIMBAD was offline, so an older member list could name it.
- **Next:** one high-resolution spectrum (lithium and abundances against Stock 2 members), then deep Hubble ultraviolet imaging. A white dwarf this young should still be hot enough to see.

## Check of the top 3

I checked the files and reran part of the analysis. I did not repeat the literature searches, except to read the Kilic et al. 2026 table rows and text already on disk.

1. **J0230+5950 in Stock 2: numbers agree.** From the saved member table (2,553 stars) and my own cluster motion from 349 core members, the star is off by (+0.85, -0.67) km/s; members scatter by 0.56. Predicted velocity is 10.3 km/s, distance from the centre 23.7 pc, corrected parallax 2.563 mas. Absolute magnitude is 5.15 against 5.08 for members of the same colour. No plot existed, so I made one: the star sits on the sequence, but at the **edge** of the motion cloud and in the **near-empty tail** of the parallax distribution. That fits an outlying member, not a core one. The Gaia rotation period is supported by three consecutive data segments (3.00-3.13 d) and by the full data set (2.996 d); other segments give 1.6-5.7 d and one gives 21 d. This test uses the same Gaia astrometry as the catalogue, so only the velocity and rotation are independent.
2. **SDSS J1700+4224: numbers agree, total mass slightly lower.** The hunter's table gives logg 8.48, 0.906 Msun and 0.77 mag too bright (0.785 with the DR4 parallax). Rerunning the skeptic's fit gives 25,518 K and logg 8.418 +/- 0.019. I added a test: forcing a normal gravity (logg 8.0) worsens chi2 from 586 to 1,070 over 834 points, and the misfit is plain in the higher Balmer lines. The image shows one clean blue star. The published DESI table has the same mismatch (0.636 against 0.986 Msun). Use about 1.7 Msun in total, not 1.8.
3. **SDSS J1608+0745: numbers agree.** The hunter's table gives logg 8.50, 0.917 Msun and 0.73 mag too bright (0.684 with the DR4 parallax). The refit gives 24,127 K and logg 8.437 +/- 0.022; logg 8.0 worsens chi2 from 600 to 989. The image is clean. The DESI table gives 0.629 against 1.026 Msun. Use about 1.75 Msun.

**Warning on the white dwarfs (2, 3 and J1142+2201).** Nobody has seen two sets of lines or a velocity change, so "pair" is inferred from brightness. The period is unknown, so no claim can be made that they will merge. In my recount of stars with S/N of 40 or more and gravity above normal, 4 of 78 are too bright by over 0.6 mag (the three leads plus one magnetic star) and 1 is too faint. At S/N of 20 or more it is 11 against 10, so the method means nothing for weaker spectra.

My plots and scripts: h/judge_B/cl.png, h/judge_B/wd.png, h/judge_B/cl.py, h/judge_B/wd.py

## Survivors

| # | Candidate (RA, Dec) | What it is ("real" covers this) | Main doubt | Verdict | Real | Unrep. | Rem. | Score |
|---|---|---|---|---|---|---|---|---|
| 1 | J0230+5950 (37.5315, 59.8465) | Known star with a dark ~1.3 Msun companion; a member of cluster Stock 2 | Outlying member; companion probably a white dwarf | survives | 0.90 | 0.75 | 7 | 4.7 |
| 2 | SDSS J1700+4224 (255.1247, 42.4147) | Probably two ~0.87 Msun white dwarfs seen as one, ~1.7 Msun in total, 187 pc | No double lines seen; period unknown; mismatch already a published table row | survives | 0.80 | 0.60 | 7 | 3.4 |
| 3 | SDSS J1608+0745 = WD 1606+078 (242.1627, 7.7618) | The same, ~1.75 Msun in total, 176 pc | Same; pair may be unequal | survives | 0.80 | 0.60 | 7 | 3.4 |
| 4 | Gaia DR4 5380578244942648704 (178.9029, -41.0903) | Luminous B star, ~5 Msun, ~9 kpc away, at least ~530 km/s: near or above escape speed | "Unbound" depends on the parallax (450 km/s at +1 sigma); no velocity | weakened | 0.55 | 0.75 | 7 | 2.9 |
| 5 | TYC 2651-253-1 (284.7906, 37.0962) | Giant on a 4.3 yr orbit, e 0.97-0.986, passing at about 1.7-3.5 stellar radii | "Grazing at 1.7 radii" needs a fully dark companion; the free fit gives 3.3 | weakened | 0.60 | 0.80 | 6 | 2.9 |
| 6 | TYC 6320-363-1 (297.5468, -19.9172) | Subgiant on a 3.8 yr orbit, e 0.971-0.982, passing at 3.5-5.5 radii | The two datasets are in tension; may not beat the older record (0.976) | weakened | 0.70 | 0.80 | 5 | 2.8 |
| 7 | Gaia DR4 4906032943405291776 (4.3375, -59.4536) | M7-M8 dwarf with a dark ~0.125 Msun companion that must be two bodies | Two of the faintest stars fit too; brown-dwarf member about 0.6 | survives | 0.85 | 0.65 | 5 | 2.8 |
| 8 | Gaia DR4 6000516440103015168 (230.8283, -44.3274) | Giant distorted every 5.72 d, with X-rays far above normal activity: possible compact companion | Active binary with an ordinary dwarf; G = 17.8 neighbour 2.7" away; no velocities | survives | 0.50 | 0.72 | 7 | 2.5 |
| 9 | TYC 3110-1502-1 (271.4526, 41.8767) | Sun-like star on a 7.7 yr orbit, e = 0.986 | That is the official value, not a record; one close passage seen | survives | 0.95 | 0.50 | 5 | 2.4 |
| 10 | SDSS J1142+2201 (175.5913, 22.0293) | Probably two white dwarfs, ~1.5-1.6 Msun in total, 153 pc | Total may drop to 1.4; only one spectrum | survives | 0.68 | 0.65 | 5 | 2.2 |
| 11 | Wolf 489 (204.1145, 3.6740) | White dwarf 8.35 pc away, receding at ~125-138 km/s; ~200 km/s in total | Motion already called "strange" in 1994; velocity is a DR4 table row | survives | 0.98 | 0.45 | 5 | 2.2 |
| 12 | Gaia DR4 6805951244786192768 (313.6309, -24.2228) | ~M6.5 dwarf with a dark ~0.107 Msun companion, two bodies | As likely an ordinary low-mass triple; weakest orbit of its type | weakened | 0.80 | 0.60 | 4 | 1.9 |
| 13 | HIP 65426 wide object (201.2413, -51.5440) | Faint cool object sharing the motion of a planet-host star, 27,000 au away; "real" = bound | Star sits among association members, one false neighbour already known; youth not shown | survives | 0.35 | 0.75 | 7 | 1.8 |
| 14 | WDJ092345.74-302148.46 (140.9404, -30.3635) | White dwarf, 47 pc, pulled by something unseen; "real" = the acceleration | Planet or brown dwarf only about 0.25; a cool white dwarf fits as well | survives | 0.75 | 0.80 | 3 | 1.8 |
| 15 | HD 222029 (354.2328, 52.2850) | Bright A star, 2.3 d inner pair, dark third body of ~1.3-1.5 Msun; "real" = compact | Two K dwarfs fit at 2-3 sigma; already in a public dark-partner list | weakened | 0.33 | 0.35 | 6 | 0.7 |
| 16 | TYC 9224-2531-1 (163.4657, -73.6513) | Giant, ~30 yr orbit, unseen ~1.5 Msun; "real" = compact | Pair of K dwarfs far more likely; already in a 2024 triples search | weakened | 0.08 | 0.65 | 3 | 0.2 |
| 17 | Gaia DR4 5267765603155457408 (113.4551, -69.2136) | Giant, orbit of 34-187 yr, unseen ~2 Msun; "real" = compact | Pair of ~1 Msun dwarfs far more likely; period barely bounded | weakened | 0.05 | 0.80 | 4 | 0.2 |

Marks I lowered: J0230+5950 (8 to 7, object known); TYC 2651-253-1 (8 to 6) and TYC 6320-363-1 (7 to 5), smallest distances not established; 4906032943405291776 (6 to 5) and 6805951244786192768 (6 to 4), brown dwarfs not required; TYC 3110-1502-1 (6 to 5), not a record; J1142+2201 (6 to 5), lower mass; Wolf 489 (6 to 5), motion noted before; WDJ0923 (5 to 3), scored for the acceleration only.

For rows 15-17 the **orbits** are solid. The low scores are for the compact-object reading.

**Cheapest next steps:** the B star (row 4) needs a single spectrum to fix its velocity and type. Row 8 needs 6-8 spectra over one 5.7-day orbit. TYC 6320-363-1 next passes closest about mid-June 2027, uncertain by about a week.

## Already known

| Lead | Why it is out |
|---|---|
| Gaia DR4 2179436456644102912 (M5-M6 dwarf) | Named in a public GitHub log (Zer0codestuff/exploringtheuniverse) as having a companion that must be a close pair. That log also says ordinary faint stars fit. |
| HD 253662 + L0.5 companion | The wide companion was published in 2014 (arXiv 1407.2938) and the planet candidate is official (Gaia-ASOI-00544). The combination is probably in the table of arXiv 2612.28484, which could not be opened. |
| TYC 1016-239-1 (metal-poor giant) | The Pristine-Gaia catalogue already gives [Fe/H] = -3.51, and two later catalogues list it. The hunter wrongly said Pristine had no metallicity for it. The skeptic measures about -3.0. |
| Gaia DR4 2091672231615720576 (metal-poor, disc-like orbit) | Three catalogues already give -2.7 to -2.8, and one also tabulates the orbit. No chance test was run, and such stars are a known group. |

**Refuted outright:** none of the 21 leads. The hunters' own rejects worth remembering:

| Object | Why it was rejected |
|---|---|
| 2020131304964980992 ("11 Msun" companion) | Extra blue light points to an ordinary B star. |
| 6439846445770281472 (ejected from NGC 6752?) | Too metal-poor for the cluster. |
| WD 1312+537 (passing within 0.2 pc?) | Its spectrum has no lines, so its velocity means nothing. |
| EGGR 199, official planet candidate | Probably false: DR4 used a radial velocity of 746 km/s. Already claimed on GitHub. |
| PSR J1213-4415 optical companion | Looks genuine, but already reported in GitHub skydex PRs 1811 and 3336. |

## What each topic searched

- **bhrv:** 1,479 velocity orbits with mass function above 2 Msun; about 20 checked closely. No leads.
- **nsastro:** 4.24 million astrometric orbits filtered for hot subdwarfs; 134 good ones, 8 refitted. No leads; the good cases are already listed.
- **accel:** 3.37 million accelerating stars cut to 423; about 35 fitted. 2 leads, both weakened.
- **multiorb:** 17,834 multiple-orbit rows, 883 matched outer orbits, 3 refitted. 1 lead, weakened.
- **wdcompanion:** 94 accelerating white dwarfs within about 140 pc; 5 refitted. 1 lead, survives.
- **bdmass:** 34,213 orbits of 22,690 M and L dwarfs; 10 refitted. 1 survives, 1 weakened, 1 known.
- **neighbours:** the 359-star 10 pc sample, about 1,300 orbit and acceleration rows, and 151 nearby white dwarfs. 1 lead, survives.
- **hyperv:** about 8,000 fast stars from 81% of the source list. 1 lead, weakened.
- **d6:** about 95% of the sky; 8,181 fast stars cut to 26. No leads; 8 known supernova survivors recovered and no excess over chance.
- **ejected:** 213,942 stars near 44 globular clusters, plus 162,614 fast stars partly traced back. No leads.
- **widepair:** about 11,000 ultracool dwarfs against white dwarfs and planet hosts, on roughly 40% of the sky. 1 survives, 1 known.
- **flyby:** a published list of 555 close-passing stars, plus 113 nearby stars lacking Gaia velocities. No leads.
- **ellipsoid:** 6,224 compact-companion candidates against X-ray catalogues and NVSS. 1 lead, survives.
- **dwd:** 15,472 SDSS white dwarfs; 95 too bright, 24 spectra downloaded. 3 leads, all survive.
- **chem:** 16,492 metal-poor entries, about 1,900 plausible giants, 67 spectra measured. 2 leads, both known.
- **extremeorbit:** 7,121 velocity orbits with e above 0.8, plus 12,245 short-period giants; 6 refitted. 1 survives, 2 weakened.
- **clusterdark:** 215,469 orbits against 12,495 clusters; 1,445 matches. 1 lead, survives.
- **spider:** 544 of 2,340 unidentified gamma-ray sources, plus published pulsar positions. No leads.

## Topics that failed in part or deserve a second look

No topic failed outright. Most were cut short because the Gaia archive was overloaded. In order of value:

1. **dwd:** eclipsing and short-period white dwarfs were not searched at all. Five weaker cases with the same signature remain (J0741+3153, J1016+3901, J1143+4836, J0327+0012, J1138+1919). The published DESI table (arXiv 2602.07246) can be searched for the same mismatch at no cost.
2. **ellipsoid:** the velocity half was never run, and the match to the deeper eRASS:3 catalogue is known to be incomplete. It missed its own lead.
3. **clusterdark:** velocity-only orbits, supplementary tables and over-massive single white dwarfs were not searched. 6243302076522733056 (delta Sco group, 34 d, ~1.6 Msun) was not checked.
4. **extremeorbit:** 6462329706208638464 (official e = 0.9926) may be more extreme than any lead. Three giants with official passages of about 2.5 radii were not refitted, and purely astrometric orbits above e = 0.95 hit a row limit.
5. **spider:** 77% of the gamma-ray sources and the whole Galactic plane remain. Matching to published pulsar positions worked best. 5532139531921567360 near PSR J0749-4421 needs only a radio position to settle.
6. **widepair:** about 60% of the sky was not fully searched.
7. **hyperv:** 19% of the source list is missing, and faint stars were not matched to DESI, SDSS or LAMOST velocities.
8. **neighbours:** the search for new stars within 20 pc failed. It is open, not a null result. HL 4 and CD-32 5613 deserve the Wolf 489 treatment.
9. **accel:** most of the 423 stars were not fitted. Expect ordinary triples.
10. **bhrv:** 54 systems never got their data. 2029696648129291904 and 251157906379754496 need a blue or ultraviolet spectrum.
11. **ejected:** young clusters, the Galactic centre and opposite pairs were not searched. The known ejected star J0731+3717 was not recovered, so this null is weak.
12. **chem:** the r-process and lithium parts were not done, and only 67 of about 1,900 giants were measured. Check the Pristine tables first next time.
13. **wdcompanion:** white-dwarf orbits were not searched independently. Only 6 of 24 control stars arrived; finish those before spending telescope time on the lead.

Low priority: nsastro, flyby, multiorb and bdmass, where other groups have already covered most of the ground, and d6, which gave a fairly clean null.

## Limits on every "unreported" claim

- SIMBAD was offline for everyone, and NED mostly failed.
- The VizieR mirror sometimes returned error pages that the shared tool saved as "nothing found" (77 of 586 cached files when one hunter checked). An empty VizieR result is not evidence of novelty.
- Gaia bulk queries stop at 50,000 rows without warning, so some large pulls may be incomplete.
- Large catalogues such as OpenOrbit (4 million orbits, arXiv 2612.30798) were never searched by ID. This matters most for rows 5, 6, 7, 9 and 12.
- Some hunters stopped processes by script name and may have hit each other's jobs. The `multiorb` VizieR lookup is the one most likely to be incomplete.

For the top leads, repeat the SIMBAD, VizieR and OpenOrbit checks before telling anyone they are new.

---

# Rechecks by this session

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
