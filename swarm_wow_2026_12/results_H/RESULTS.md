# Group H (galaxies), round 2: results

25 December 2026, 08:30 UTC. 8 hunters, 4 skeptics, then a check by the session lead.
Everything here is an **unconfirmed candidate**. "No earlier claim found" means only that the checks named here were empty; the gaps are listed.

## The three strongest

**1. SDSS J083112.1+041525 (RA 127.80058, Dec +4.25642): a probable gravitational lens with two images.**
An elliptical galaxy at redshift 0.1656 has a very red spot 2.1" to the north and another 0.8" to the south, on opposite sides.
The north spot is a background galaxy at redshift 0.896: the skeptic's fit improves by 187 in chi-square, against 63 for the next best redshift,
and two arms of the spectrograph find it separately. My own fit with a different template gives the same redshift, less strongly (39 against 21).
The measured ring radius, 1.33 to 1.44", fits the 1.27 +- 0.14" expected from the galaxy's star motions. Both spots have the same colours within the
errors, and an elliptical lens explains their similar brightness. None of 27 comparison galaxies shows such a spot in the skeptic's best model.
The infrared survey UKIDSS shows the north spot clearly and the south one weakly.
*Doubts:* the south spot has no spectrum, there is only one exposure of the north one, and the comparison galaxies lean slightly towards false southern spots.
*Earlier claims:* in none of the lens lists checked (Huang, Storfer, Inchausti, Dawes, Hsu, DESI, lenscat, UNIONS, Euclid Q1) nor in SDSS SILO, though SILO
looks only for emission lines and would miss this source. Not checked: Euclid DR1 lenses, HSC lens tables, SIMBAD, all of VizieR at once.
*Settles it:* a spectrum of the south spot at redshift 0.896, or a Hubble image. Rough probability: lens 0.75 to 0.8, unreported 0.8.
Image: `images/lens1_evidence.png`.

**2. PSZ2 G084.62-15.86 (RA 327.4323, Dec +33.1728, redshift 0.367): a radio relic at the edge of a merging cluster, perhaps one of a pair.**
A smooth radio arc about 0.65 to 0.72 Mpc long lies 0.93 to 0.97 Mpc north of the centre, just outside the hot gas, which X-ray data show
stretched north to south. A smaller, fainter patch lies about 1.07 Mpc away on the south side.
The arc's flux at 144 MHz is 19 to 24 mJy in three separate measurements (mine is the lowest, inside the 3-sigma contour), but the sharper map gives 35, so it is uncertain
by about 40%. It is nearly invisible at higher frequencies, as a relic should be (spectral index about -1.1 or steeper). No host galaxy is seen.
*Doubts:* old plasma from a dead radio galaxy, and the southern patch alone is weak, so only the northern relic counts as surviving.
*Earlier claims:* not in Botteon et al. 2022 (which did not cover this field) nor in the curated list of Stuardi et al. 2026, which searched the same images but never
scored this cluster. No paper found by name. Not checked: VLASS, NED, SIMBAD.
*Settles it:* deeper images at 400 to 1400 MHz with polarisation. Rough probability: relic 0.8, true pair 0.55, unreported 0.65.
Images: `images/PSZ2_G084_radio_optical.jpg`, `images/PSZ2_G084_xray.jpg`.

**3. J0923-0037 (RA 140.8968, Dec -0.6255, redshift 0.239): three active galaxies in one loose group.**
Three separate galaxies, 78, 92 and 121 kpc apart, each with its own nucleus and gas lit by an active black hole. The skeptic's refit puts two of them
about 5 and 10 sigma above the line that separates active nuclei from star formation. The third is a borderline weak nucleus. Their speeds differ by only 73 km/s (133 in the hunter's fit).
*Doubts:* the widest pair breaks the 100 kpc limit we set, there is no sign of a merger, and the third member is the weak link.
*Earlier claims:* not in the Liu 2011 or Deng 2026 lists. A 2026 student poster mentions 25 unnamed DESI triplets, but closer than 50 kpc.
Rough probability: three active nuclei 0.6, unreported 0.75. Images: `images/J0923_images.jpg`, `images/triple_spectra.png`.

## Also survived, but less special
- **WISEA J152902.35+314129.8 (232.2598 +31.6916, redshift 0.597):** compact massive galaxy with gas flowing out at about 1400 km/s (fits range from 1000 to 1900), seen in
  three spectra, one of them older. A new member of a known class. It is probably not "dead": its radio emission means an active nucleus or hidden star formation.
  **Six references listed in NED were not read, because NED was down.** `images/J1529_MgII.jpg`
- **SMDG1221577+281437 (185.4905 +28.2435):** faint dwarf galaxy with 8 cluster-like dots where 1.3 to 1.4 are expected; about 0.3 such cases are expected by chance in the 2,555 galaxies searched.
  Normal for a cluster-rich dwarf, and the dots could be young clusters. `images/diffuse_leads.jpg`
- **Three gas clouds lit by active nuclei:** J1319+0131 (199.82841 +1.52428), 271.26324 +66.88897 and 266.40485 +29.13989. The gas and what lights it are real,
  but none is shown to be a faded echo: in the last two the nucleus is active now, and in the first the disc's own nucleus is enough. `images/J1319_images.jpg`
- **Two hydrogen clouds beside the elliptical Ark 130** (111.1189 +49.2373 and 111.1237 +49.4166): no galaxy at either position in four surveys. The skeptic found that
  they sit in a gas-rich group, so torn-off gas is much more likely than dark galaxies. One radio survey only; its second release could not be downloaded. `images/Ark130_cloudA.jpg`, `images/Ark130_cloudB.jpg`

## Weakened, refuted or not checkable
| Object | Verdict | Reason |
|---|---|---|
| 237.47002 -1.13652; 41.96587 -0.66853 (lenses) | weakened | two redshifts are real (0.790 and 0.882 behind), but the second images vanish in a freer fit |
| PSZ2 G200.82+27.42 | weakened | two diffuse arcs, but one touches a tailed radio galaxy and the other contains a compact source with an optical galaxy |
| PSZ2 G205.48+18.70 | weakened | a dead double radio galaxy fits equally well; 1 to 3 such lone sources are expected by chance |
| J1601+4902 (triple) | weakened | the quasar alone can light the gas of its companion |
| J0918+0425 (triple) | could not check | three nuclei seen, spectra not refitted |
| WISEA J031800.78-035858.6 (outflow) | weakened | speed only about 850 km/s; a hidden active nucleus is possible |
| WISEA J123254.62+593937.8 (relic galaxy) | weakened | star speeds of 380 km/s are real, but the size depends on the filter and rotation is not excluded |
| WISEA J164851.15+165616.0; 73.2378 -9.9821; 36.9529 +29.8225 (runaways) | weakened | old, compact and fairly isolated, but nothing shows they were thrown out; the first looks like a small S0 galaxy |
| SMDG1110550+185852 | weakened | about 66 such cases expected by chance |
| SMDG2154099-500027 | nearly refuted | the brightest dot is a background galaxy |
| FASHI 20230002905 (dark gas) | refuted | a blue, faint galaxy sits there |
| FASHI 20230056754 (dark gas) | could not check | a bright star hides part of the field |
| ACT-CL J0135.2+0847 (double relic) | refuted by the hunter | radio galaxy plus a tail in the sharper image |
| Coma A, J1005+2830, J1111-0053, FCC 224, two Saulder 2015 galaxies | already known | found again blind, so they count as controls |

## What was searched
"Null" is the same search on shifted or scrambled data.
- **darkgas:** 20,519 ALFALFA sources with an optical redshift, about 1,300 usable FASHI sources without a listed galaxy. Controls 29 of 70. Null: 102 of 150 blank positions flagged, against 53 of 791 real ones. 432 FASHI fields gave no optical catalogue; WALLABY was not searched. No clean dark galaxy.
- **ionecho:** 102,724 DESI active galaxies, and images of 8,854. Controls 6 of 10. The image search failed its null test (4.4% of active against 5.5% of inactive galaxies pass), so only the spectra count.
- **legacylens:** 61,315 close pairs of SDSS and DESI redshifts; 538 passed. 44 known lenses found again. Null: 503 to 600 pass, so passing the cuts proves nothing; the leads rest on images and spectra.
- **runawaygal:** 2,194 compact red galaxies, 196 isolated. Controls: 35 of 35 for age, 0 of 156 wrongly isolated, 4 of 18 hostless ones recovered. Null: 389 to 422 of 1,384 isolated with shuffled redshifts, against 73 real. 54 fast-moving galaxies near clusters were seen in a table only.
- **relic:** 2,550 clusters in LoTSS, 1,989 in RACS. Controls 14 of 26 (1 of 7 double relics in an earlier subset). Null: 94 real against 49 shifted single sources, 11 against 0 opposite pairs in massive clusters. The leads were found by eye, not by the code, and the eye was not blind.
- **diffuse:** 2,555 galaxies. Controls 2 of 7, so an empty result means little. Null: 0.2% against 2.5% real at p < 0.01. Missing dark matter was not searched.
- **deadgiant:** 634,728 massive DESI galaxies, 1,376 measured; 477 with usable magnesium lines. 21 known objects found again; no control was run for outflows.
- **tripleagn:** 2.31 million active galaxies, 27 groups within 100 kpc links and 65 within 200. Null: 0 and at most 4. The strict class used for the hunt recovers only 2 of 42 known multiples, so many are missed.

## Checks that failed
SIMBAD (offline), SDSS SkyServer, NOIRLab Data Lab (mostly), NED pages and references, IRSA and Euclid DR1, VizieR for much of the session, and the VizieR search over all
catalogues for the top leads (timed out again at 08:25). Zenodo and GitHub were mostly covered by web search only. These are failed checks, not empty ones.

## Shared tools
`tools.py`: the NED check in `claims()` asked for a column that does not exist and always failed. Fixed on this branch (`prefphytype`). Other groups need the same fix.

Hunters' and skeptics' own notes: `h/<topic>/` and `s/<topic>/`. Where they differ from this page, this page is the later one.
