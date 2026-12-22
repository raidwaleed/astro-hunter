# TIC 394278368 (TYC 9405-29-1) — an ultra-short-period super-Earth candidate around a K dwarf

> **Update 2026-12-13 (online check):** **Scored before, not published.** The ExoMiner++ catalogue scores it 0.62 (P = 0.718 d). No paper names it. Gaia DR4 classes the star as variable (SOLARLIKE), per the literature search. The "no paper or catalogue" statement below predates this check; see the "Online check" section of [HUNT_RESULTS.md](HUNT_RESULTS.md).


**Status (2026-12-13): planet *candidate*. Not a discovery.** SPOC detected the signal once,
in its S1–S13 multi-sector search (a Threshold Crossing Event); it is not a TESS Object of
Interest, and I found no paper or catalogue that lists it. A dip of 260–300 ppm repeats every
17.2 hours and is present in all nine sectors TESS has of the star, 2019 to 2025. It passes
every check this repository has, an independent machine-learning vetter agrees, and the
pixels put the source on the star. How much that last point is worth was measured by
injecting fake dips into the star's own pixels (below): a dip on the star gets a verdict as
clean as this one in about half of 180 trials, a dip on either of the two nearest
neighbours in 1 of 180. That makes those two stars unlikely sources, not impossible ones,
and it says nothing about a companion too close for TESS to separate.

It is the only lead of this hunt whose pixel test was decided by the new full-frame-image
mode (`--ffi-pixels`, written the same day). That is a reason for extra caution; what the
mode was checked against is in "The pixel test" below.

It cannot be reported to ExoFOP as a community TOI: ExoFOP-TESS accepts community candidates
only from papers accepted in the refereed literature (help page read 2026-12-13). It may
already be in the T16 catalogue of Cycle 1 full-frame-image candidates (Roth et al. 2026,
ApJS 284, 19), which is on neither ExoFOP nor VizieR and which I could not check.

## The signal

| | |
|---|---|
| Star | TYC 9405-29-1, RA 150.209138, Dec −80.588678 (J2000); T = 10.75, G = 11.26 |
| Host (TIC v8) | Teff 5,408 K, R* 0.842 R☉ (K0 dwarf); 142.5 pc |
| Period | 0.7177107 ± 0.0000015 d (17 h 13.5 min) |
| Mid-transit | BTJD 2457.6631 ± 0.0017 (cycle 1199 of T0 = 1597.12803) |
| Duration | 1.44 h (a central transit of this star would last 1.43–1.46 h) |
| Depth | 297 ppm (hunter, stitched box), 261 ± 19 ppm (mean of 281 single transits), 295 ppm (SPOC's fit) |
| Radius | ≈ 1.5–1.6 R⊕ (SPOC's own fit: 1.55 R⊕ at impact parameter 0.49) |
| Orbit | a/R* ≈ 3.9; equilibrium temperature ≈ 1,900 K (zero albedo, heat spread evenly) |
| Detection | stitched S/N 16.5 in the hunter (188 transits in the 7 sectors it read: six show the dip on their own at 5.4–8.5σ, S66 at 2.8σ); 281 single transits in 9 sectors |

The ephemeris is a straight line through the mid-times of eight sectors (the ninth, S39,
shows the dip at only 2.3σ and was left out): rms 5.1 min, χ² = 3.7 for 6 degrees of freedom.
Single transits are too faint to time (each is a 1σ event). The hunter's own refit
(0.7177106 d, T0 = 1597.12742) predicts the same times to within 1.3 minutes through 2026.

Per sector (`candidates/tic394278368_transits.csv`, made with `tools/transit_depth_check.py`):

| Sector | Light curve | Transits | Depth (ppm) |
|---|---|---|---|
| S11 (2019) | SPOC, 2 min | 22 | 322 ± 64 |
| S12 (2019) | SPOC, 2 min | 28 | 268 ± 55 |
| S13 (2019) | SPOC, 2 min | 33 | 305 ± 60 |
| S38 (2021) | TESS-SPOC full-frame, 10 min | 33 | 259 ± 53 |
| S39 (2021) | TESS-SPOC full-frame, 10 min | 37 | 174 ± 82 |
| S64 (2023) | TESS-SPOC full-frame, 200 s | 36 | 215 ± 46 |
| S65 (2023) | TESS-SPOC full-frame, 200 s | 36 | 300 ± 51 |
| S66 (2023) | TESS-SPOC full-frame, 200 s | 26 | 186 ± 79 |
| S93 (2025) | QLP full-frame, 200 s | 30 | 268 ± 59 |

All 281 transits: 261 ± 19 ppm (13.5σ), χ² = 297 for 280 degrees of freedom against a
constant depth. The nine sector means agree with one depth (χ² = 5.1 for 8); no sector is 3σ
short of half the depth of the others.

A single transit is a 0.9σ event, so none can be seen on its own. Their statistics can be
checked instead: 33 of the 281 reach 2σ (32.5 expected for a dip of this depth, 6.4 for no
dip) and 63 come out negative (60.6 expected with the dip, 140 without). Three lie more than
3σ from the mean, where chance allows about one: a deep one in S11, and two neighbouring
transits of S66 (BTJD 3117.24 and 3117.96) that read −1,651 and +1,690 ppm with errors of
403. Something disturbs that sector's light curve there; the two nearly cancel in the mean.

Scanning the period with the first transit held fixed gives 0.7177088 d as the best period,
1.3σ from the timing value, and 269 ± 19 ppm.

## Checks passed

| Check | Result |
|---|---|
| In every sector, not only the ones that found it | yes (table above) |
| Odd vs even transits | 255 ± 27 ppm (140) vs 267 ± 27 ppm (141): 0.3σ. Odd transits 0.5 min apart in time from even ones (0.1σ) |
| Secondary eclipse | none at phase 0.5 (−1.2σ) or at any other phase (largest dip 1.05σ) |
| Duration vs host density | 0.88 of a central transit in the hunter (my estimate from Teff and radius: 1.0) |
| Raw (SAP) flux | same depth as the corrected flux (ratio 0.96) |
| Background flux in transit | no change (0.2σ) |
| Flux-weighted centroid in transit | no shift (1.5σ) |
| SPOC's own difference image (S1–S13) | source 4.6 ± 4.6″ from the star |
| Pixel-level difference image, 2-minute pixels (86 transits, 3 sectors) | INCONCLUSIVE: 0.19 px (4.0″) from the star with an error of 0.62 px; the peak reaches only 2.9σ |
| ... with full-frame cutouts added (297 transits, 9 sectors) | **ON-TARGET**: 0.03 px (0.6″) from the star, error 0.25 px, peak 5.0σ |
| Gaia DR3 astrometry | RUWE 0.86, non_single_star = 0 |
| Gaia DR3 radial velocities | 19 visits, amplitude 4.7 km/s, variability p-value 0.10. A stellar companion in a 0.72 d orbit would move the star by more than 25 km/s; even a 30 M_Jup brown dwarf by 7 km/s |
| Crowding | 98.3% of the light in the aperture is the star's (CROWDSAP 0.983) |
| Catalogues | not a TOI or CTOI (ExoFOP, 2026-12-13); not in the NASA Exoplanet Archive; SIMBAD type "star"; web searches for both names return nothing |

## The pixel test

TESS observed the star at 2-minute cadence in three sectors only (S11–S13, 86 transits). Their
stacked difference image peaks next to the star but at 2.9σ, too faint for a verdict: that is
where the hunter left it (`NEEDS_CENTROID_FOLLOWUP`). The other six sectors exist as
full-frame images. With `--ffi-pixels` the hunter cuts 13 × 13 pixels around the star out of
them (TESSCut), removes the sky from every frame, makes one difference image per transit, drops
the noisy ones (8 of 219) and stacks everything on a common sky grid: 297 transits.

![Stacked difference image](candidates/tic394278368_pixels.png)

The stack shows one source, on the star: 0.5″ west and 0.4″ south of its Gaia position, with
an error of 3.9″ east–west and 3.6″ north–south (the error is from resampling whole transits,
plus a floor of 0.15 px for systematics).

Sector by sector: each of the six full-frame sectors on its own puts the source within 0.6 px
of the star, none further than 1.5σ. The three 2-minute sectors on their own are too faint to
place it (peaks of 2.7–3.0σ) and should not be read: S13 alone puts its peak 4.1 px away, on
a pixel that the other 263 transits show empty (−1.0σ, against 4.7σ at the star), and 34 of
the 86 two-minute transits drawn at random land more than 2 px off in a third of the draws
(`VETTING_ROADMAP.md` 4.4, lesson 17).

Gaia DR3 lists ten stars within 42″. Eight are bright enough to produce the dip if they were
eclipsing binaries. Where they sit against the measured centre:

| Gaia neighbour | Separation | Eclipse it would need | Distance from the centre of the dip |
|---|---|---|---|
| G = 18.5 | 12.4″ south | 24% | 3.4σ |
| G = 17.4 (RUWE 4.35) | 15.2″ south-east | 8% | 4.1σ |
| G = 18.7 | 25.4″ north | 27% | 7.1σ |
| G = 17.9 | 27.7″ south-west | 14% | 7.3σ |
| four more, G = 15.6–19.1 | 34–41″ | 1.6–40% | 8.8σ or more |

For a position measured on two axes, 3.4σ happens by chance 0.3% of the time and 4.1σ 0.02%,
if the errors are right. The hunter's own figure for the nearest neighbour, which uses one
error for both axes, is 3.2 (`tpf_neighbour_sigma`; 3.1 to 3.3 over 40 seeds of the resampling
behind the error). Below 3 it would add the warning `NEIGHBOUR_NOT_EXCLUDED`, so the margin is
thin, and the threshold of 3 was set the same day with this star's injection runs in view.

### What the verdict is worth: an injection test

"ON-TARGET" says the centroid fits the star. It does not say how often a dip on the star
12″ away, 0.6 of a TESS pixel, would get the same verdict. `tools/pixel_injection_test.py`
measures that on this star's own pixels: it removes a dip's worth of the star's light, with
the shape of the star's own image, at the star or at a neighbour, at times when the light
curve is flat, and runs the hunter's pixel test on each. 180 trial times at 270 and at
240 ppm, either side of the 261 ± 19 ppm measured transit by transit
(`candidates/tic394278368_injection_270ppm.csv` and `_240ppm.csv`):

| Depth | Dip injected | ON-TARGET | INCONCLUSIVE | NEB | ON-TARGET with no warning |
|---|---|---|---|---|---|
| 270 ppm | nowhere | 1 | 179 | 0 | 1 |
| | at the star | 175 | 5 | 0 | 87 |
| | at the neighbour 12″ away | 80 | 33 | 67 | 1 |
| | at the neighbour 15″ away | 51 | 32 | 97 | 1 |
| 240 ppm | nowhere | 1 | 179 | 0 | 1 |
| | at the star | 161 | 19 | 0 | 83 |
| | at the neighbour 12″ away | 79 | 49 | 52 | 1 |
| | at the neighbour 15″ away | 53 | 50 | 77 | 1 |

"No warning" means that no neighbour bright enough to make the dip lies within three errors
of the centroid. The real signal, run through the same tool, is in that column: ON-TARGET,
peak 4.8σ, 1.0″ from the star, nearest such neighbour 3.2 errors away.

What this says:

* **A dip on the star is found on the star.** ON-TARGET in 175 of 180 trials at 270 ppm and
  in 161 at 240 ppm; never NEB.
* **The verdict alone does not rule out the neighbours.** A dip on the star 12″ away is also
  called ON-TARGET in 80 of 180 trials (44%), and one on the star 15″ away in 51 (28%). The
  centroid then lies part of the way to the neighbour, 7 to 8″ from the target in the
  median, and the hunter adds the warning `NEIGHBOUR_NOT_EXCLUDED` (in every case but the
  one described below).
* **The clean verdict is what separates them.** ON-TARGET with no warning came out of 87 of
  the 180 dips on the star (83 at 240 ppm) and out of 1 of the 180 dips on each neighbour.
  No dip on a neighbour reached the real signal's margin of 3.2 errors (the highest was 3.14);
  69 of the dips on the star did (67 at 240 ppm).
* **That 1 is the same trial time in every row,** including the row with nothing injected.
  At that time (a trial period of 0.801 d) the 2-minute pixels on their own show a 3.6σ dip
  4.8″ from the star with no dip added, just above the 3.5σ an ON-TARGET verdict needs. So
  once in 180 tries the star's own noise imitates a weak dip on the star, and a dip injected
  at a neighbour on top of it is pulled back to the star.
* **How far this goes.** At face value the clean verdict is 80 to 90 times more frequent for
  a dip on the star than for the same dip on either neighbour. With a single event in 180
  trials the factor could be as low as about 18 (95% limit, if the trials were independent,
  which they only partly are). This is a ratio of how often the test gives this result. It is
  not the probability that the planet is real: that also depends on how often a faint star
  like these is an eclipsing binary with a 24% or an 8% eclipse, and it leaves out anything
  within 2″ of the target.
* **The threshold was chosen on part of these data.** The cut at three errors was set after
  a first run of 54 trial times, 46 of which are among the 180. On the 134 trial times the
  choice had not seen, the clean verdict came out of 65 dips on the star and 1 on each
  neighbour (64 and 1 at 240 ppm): the same picture.
* **The warning is cautious, and the real centroid was lucky.** Half of the ON-TARGET dips on
  the star get the warning too (88 of 175). The real centroid is 0.6 to 1.0″ from the star,
  closer than a dip on the star usually lands (3.7″ in the median, within 1″ in 8 of 180
  trials); with an error near 3.7″ on each axis that is luck, and it is why the margin is 3.2
  and not the 3.0 that is typical of a dip on the star.

The fake dips are boxes with the star's own image as their shape, so the test is as good as
that image; it says nothing about a companion closer than about 2″, which no TESS pixel test
can see. The trial times use the star's own data at other phases and at periods up to 19%
away; neighbouring trials share part of their comparison frames, and the two depths use the
same times, so the trials are fewer independent tries than their number.

### The new mode on known answers

On the 155 benchmark stars that pass every other gate (115 confirmed planets, 40 false
positives), cutouts were called in for 8. Three planets went from INCONCLUSIVE to ON-TARGET,
none became NEB, and the false positives did not change (planets 93 / 21 / 1 → 96 / 18 / 1;
false positives 34 / 5 / 1 both times). Among this hunt's 67 survivors the cutouts joined 28
stacks. Of 27 that the 2-minute pixels had left INCONCLUSIVE, 22 stayed so and 5 became
ON-TARGET: this star; HIP 54922 b, a candidate published by others; and three that the second
opinions rate against or mixed (TIC 229675950, 421335009, 445051391). One star whose
ON-TARGET had rested on a single transit became INCONCLUSIVE with four. A first version of
the mode, which added cutouts to every weak stack, undid two clear NEB verdicts and was
changed (`VETTING_ROADMAP.md` 4.4, lesson 14).

## Second opinions

| Source | What it says |
|---|---|
| SPOC multi-sector search S1–S13 | TCE at 0.7177 d, 295 ppm, S/N 8.4, 1.55 R⊕, impact parameter 0.49. No TCE in any single sector or later multi-sector search |
| ExoMiner++ 2.0 (Zenodo 17707413) | 0.64: planet candidate |

Both read the same TESS light curves, so this is a second reading and not an independent
measurement.

## Caveats (why this is only a candidate)

1. **No ground-based observation yet.** Everything above is TESS data.
2. **The pixel verdict comes from a mode written the day it was used.** Its benchmark and
   the injection test are above. The 2-minute pixels alone do not decide.
3. **The two neighbours 12″ and 15″ south are disfavoured, not excluded.** They are 3.4σ and
   4.1σ from the measured centre. In the injection test a dip on either of them got a
   verdict as clean as the real one in 1 of 180 trials, against about half for a dip on the
   star. One of them has a Gaia RUWE of 4.35, which usually means an unresolved companion
   (though with a period of months to years, not 17 hours). An eclipsing pair of equal
   stars with twice the period, 1.4354 d, would also show no secondary eclipse and no
   odd/even difference.
4. **A companion within about 2″ is not excluded** by any of this: an eclipsing pair up to
   8 magnitudes fainter than the star, bound to it or behind it, would look the same in TESS.
   Gaia sees 412 stars bright enough within 5′, so 0.02 are expected within 2″ by chance. A
   bound pair is not rarer than an ultra-short-period planet by a wide margin, so this cannot
   be argued away with statistics; it needs imaging or spectra.
5. **The tidy transit-by-transit statistics rest on a rule written after looking at this
   star.** That morning the tool measured 286 transits and they scattered far more than
   their errors (χ² = 512 for 285), because of one transit at the very start of sector 64
   that read 4,189 ppm. The rule that now leaves out a transit with data on one side only
   (`VETTING_ROADMAP.md` 4.4, lesson 15) is sound and applies to every star, but it was
   written with this outlier in view. It moved the mean depth from 280 to 261 ppm.
6. **Sector 66 is disturbed** (the two outliers above), and sectors 39 and 66 show the dip
   at only about 2σ each. Both are consistent with the mean depth.
7. **No archival spectra.** The ESO archive has no reduced spectrum within 30″ (checked
   2026-12-13).

In the planet's favour: the dip is flat-bottomed and lasts as long as a central transit of
this star should, which a blended binary matches only by coincidence, and planets of this
kind exist (55 Cancri e, K2-141 b and TOI-561 b are similar in size and period).

## What would settle it

* **Photometry of the two southern neighbours** through one predicted transit. An eclipse of
  8% or more on the G = 17.4 star, or 24% on the G = 18.5 star, is within reach of a 0.4 m
  telescope, and the star is circumpolar from southern sites (Dec −80.6°). Seeing both stay
  constant would remove caveat 3. The dip itself is too shallow for most ground-based
  telescopes.
* **High-resolution imaging** (speckle or adaptive optics) for a companion inside 2″.
* **Radial velocities.** A rocky planet of this size (about 4 M⊕) gives a semi-amplitude of
  about 3 m/s with a 17-hour period, several orbits per observing run; an eclipsing companion
  would give kilometres per second.

Predicted mid-transit times (UTC at Earth; formal error ± 6 min, allow ± 20): 2026-12-14 12:34,
12-15 05:47, 12-15 23:00, 12-16 16:14, 12-17 09:27, 12-18 02:41, 12-18 19:54, 12-19 13:08,
12-20 06:21, 12-20 23:35; then every 17 h 13.5 min.

## Reproduce

    # transit by transit
    python tools/transit_depth_check.py 394278368 0.7177107 1597.12803 1.43853 --scan-period --csv out.csv
    # the hunter's final stage with full-frame cutouts (its row: final_stage_ffi/vetted_multisector_tce_planets.csv)
    python swarm_tess_planets/wave3_multisector_tce/multisector_tce_rescue.py --all-tables \
        --max-candidates 4000 --ffi-pixels --only-tics <file with the TIC number>
    # injection test
    python tools/pixel_injection_test.py 394278368 0.7177107 1597.12803 1.43853 270 --ffi --trials 180 --out out.csv

The injection runs quoted here were made with the same code on a saved copy of the pixels.
A run of 54 trial times straight from MAST gave the same images and, in 3 of 216 cases, a
different verdict (lesson 17).
