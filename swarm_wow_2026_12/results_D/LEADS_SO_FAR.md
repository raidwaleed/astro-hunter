# Group D: leads so far (interim)

18 of 18 hunters finished, 20 leads checked by a skeptic. Every object is an **unconfirmed candidate**; probabilities are the hunters' own guesses. RESULTS_D.md will replace this.

## WISEA J003015.70-222423.0 (LS DR10 ls_id 10995330203000033)
RA 7.565438, Dec -22.406419

A small, round, red galaxy sits in the middle of a faint, bluer, complete ring about 50-55 kpc across, separated from it by a dark gap, with a faint plume of light trailing off to the south-east; it resembles Hoag's Object but is fainter and more distant.

**Skeptic:** survives (key number reproduced: True). From a fresh Legacy Surveys DR10 cutout with my own profile code: g surface brightness 26.69 at 4-5 arcsec, rising to 25.74 at 7-8 arcsec (contrast 0.95 mag); r 25.66 rising to 25.07 at 6-7 arcsec; the same rise in i and more weakly in z. All 12 azimuth sectors are positive in g and r through the ring. The missing second survey now exists: the Pan-STARRS r stack, a different telescope and camera, shows a dip at 4-5 arcsec (4 sigma) and a separate peak at 7-8 arcsec (11 sigma). Those figures come from a rendered JPEG, so they are approximate. The ring is therefore not an artefact or a halo of the core. The Hoag-type reading is less sure: in a polar plot the ring radius drifts from about 6 to 9 arcsec with angle, its west and north sides are clearly brighter, and a plume leaves to the south-east. That fits a tightly wound arm, an outer ring or a disturbed (accreted or collisional) ring about as well as a true Hoag analogue. The physical size rests on a photo-z of 0.216 that I could not query again. p_real is for a genuine detached ring-like structure; for a true Hoag analogue I would say about 0.35.

**Numbers:** Core r=19.28, g=20.58, z=18.49, Sersic n=6 (at the fit limit), shape_r=0.62 arcsec, inner g-r=1.45. DR10 photo-z 0.216 +/- 0.010 (95% range 0.196-0.233); no spectroscopic redshift. Ring peaks at radius 7-8 arcsec, about 27 kpc at 3.6 kpc/arcsec. Ring surface brightness in g: 25.74 mag/arcsec2 at 7-8 arcsec against 26.74 in the gap at 4-5 arcsec, so 1.0 mag brighter; in r 25.14-25.28 against 25.69. Ring g-r = 0.5-0.7. Formal S/N per 1-arcsec annulus is about 24-28 in g and 29-30 in r (pixel noise only; correlated noise and sky-level errors not included). All 12 of 12 azimuth sectors are detected in g from 5 to 9 arcsec. Fainter light continues to about 14-15 arcsec (about 50 kpc), mostly the SE plume. Possible companion 18.2 arcsec to the NE (about 65 kpc projected): r=19.86, photo-z 0.210 (0.175-0.250).

**Evidence:** (1) Ring and gap are visible by eye in the g and r images separately and measured in g, r and i. (2) It was the only one of 3,233 scored profiles with contrast >0.12 and full azimuth coverage (>=95%). (3) The core is extended, so this is not a star with a halo: 37% of its 3-arcsec flux falls within 0.6 arcsec against 61% for a nearby star, and Gaia DR4 gives G=21.28, about 2 mag fainter than the total r. (4) AllWISE W1-W2 is about 0.2, normal for a galaxy without a strong AGN. (5) GALEX has a marginal NUV source (21.27 +/- 0.42, artifact flag set) about 4 arcsec south, possibly young stars in the ring; weak evidence only.

**Null test:** Scrambled-sector test: 20,000 fake objects, each built from 12 azimuth sectors taken from different real cutouts. At contrast >0.12 and azimuth coverage >=0.95: 1 real of 3,233 (this object) against 0 of 20,000 scrambled. At the looser coverage >=0.5 the cut is not clean: 72 of 3,233 real (2.2%) against 476 of 20,000 scrambled (2.4%), and by eye nearly all of those are neighbouring stars or galaxies. The significance rests on the complete ring plus the image, not on the loose cut. These thresholds were tabulated after the object had been found.

**Boring explanation:** Most likely alternative: a giant low-surface-brightness spiral or an outer-ring (R)SA0 galaxy whose tightly wound arm looks like a closed ring; the brighter western edge and the SE plume could be one arm. That would be less rare but still unusual at this size. Against it: no bar or inner disc is seen and the gap goes nearly all the way round. Other options are a tidally accreted or collision ring linked to the NE companion, or a wrong photo-z, which would change the physical size. A lensed ring is unlikely: it is broad, diffuse and 7-8 arcsec in radius around a single modest galaxy.

**Already listed:** Listed only as an anonymous source: AllWISE/NED (WISEA J003015.70-222423.0, no type, no redshift), Legacy Surveys DR10, Gaia DR4 source table. Not within 10 arcsec of any entry in the JHMW atlas or Zhang+2025 (whose sample is r<17.5). No matching name found in the COUGS-DESI atlas text. Not among the names I read in the Yang & Li 2026 table of 30 Hoag-type galaxies, but I read only part of that table. Abraham+2025 used SDSS images; I assumed this position is outside SDSS and did not check. An arXiv listing of the 40 newest ring-galaxy abstracts (to 2026-12-18) and two web searches by name showed nothing on it.

**Failed checks:** VizieR all-catalogue cone gave unreliable output (empty at 6 arcsec although AllWISE and GALEX rows exist), so treat as not done. SIMBAD offline. Pan-STARRS cutout failed, so there is no second imaging survey confirming the ring. COUGS table not on the CfA mirror (atlas names only). Galaxy Zoo and strong-lens candidate lists not checked. Gaia DR4 result tables and parallax error not checked. Euclid DR1 coverage of this position not checked.

P(real) 0.93, P(unreported) 0.8

## (883607) 2016 TA56
RA 319.7733, Dec -4.0062

A roughly 1 km 'asteroid' on a comet-like orbit is being pushed off its gravity-only path about as hard as the best-known 'dark comet' (2003 RM), and I found no paper that mentions it.

**Skeptic:** already_known (key number reproduced: True). The push is real, but it was already published as a dark comet candidate. My own ASSIST fitter, using fresh MPC data and star-catalogue debiasing, gives A2=(-3.15+-0.33)e-12 au/d^2 (9.4 sigma). chi2 falls from 133 to 44 on the same data. Without debiasing it is -3.26e-12. JPL gives (-3.19+-0.36)e-12. The 2007 positions fit to about 0.1 arcsec with A2; the gravity-only fit is off there by up to 0.6 arcsec, and by 1 arcsec in 2025.

**Numbers:** Position is my prediction for 2026-12-25 (V~24.8). a=2.694 au, e=0.782, q=0.588 au, i=32.3 deg, T_J=2.69, H=18.13 (D~0.8 km for albedo 0.14, larger if dark). My fit: A2=(-3.46+-0.18)e-12 au/d^2 (about -7e-11 m/s^2). JPL: (-3.19+-0.36)e-12. chi2 falls from 477 to 117 for one extra parameter (~193 dof). Rough Yarkovsky maximum for this size is ~3.6e-14, so the push is ~90 times too large. Water-ice force law: -3.64e-12+-0.19e-12, equally good fit.

**Evidence:** An independent orbit fit to raw MPC data reproduces the JPL value. Hold-out tests: without 2007 data, the A2 fit predicts the 2007 position to ~1 sigma along-track and 0.12+-0.07 arcsec cross-track, while gravity-only misses by 3.45 arcsec. Without 2025-26 data, A2=(-3.58+-0.93)e-12 predicts those positions to 0.2 arcsec, while gravity-only misses by 5.1 arcsec. The value is stable when the 2020, 2022, 2025 or 2026 data or NEOWISE is dropped. I checked the key 2007 precovery myself: a trailed source lies on the predicted line in CFHT frames 942303, 942307 and 942312, with no obvious coma by eye. No planet came closer than 0.14 au (Venus) or 0.21 au (Jupiter) during the arc.

**Null test:** 20,000 simulated gravity-only data sets with white noise plus an equal-size bias shared by each station-night gave A2 scatter 4.0e-13 and a largest value of 1.65e-12. Observed is 3.46e-12 (8.6 sigma, 0 of 20,000 exceed). In 142 refitted control asteroids A2/sigma had a robust width of 1.04. Control 2003 RM: I get 3.26e-12, JPL gives 3.29e-12.

**Boring explanation:** A wrong link to the 2007 precovery. That data is essential: without it A2=(-2.1+-2.3)e-12 is unconstrained. I doubt a wrong link because the 2007 position matches to 0.1 arcsec cross-track, the motion over the night matches, and the 2025-26 data independently ask for the same A2. Yarkovsky is ~90 times too weak.

**Already listed:** Listed, not singled out: JPL SBDB carries the A2 value (solution of 2026-06-17). NEODyS has no non-gravitational term. Not mentioned in the text of arXiv 2212.08115, 2407.01839, 2412.07603, 2311.10175, 2410.06874, 2611.31643, 2611.10275 or 2612.04628. arXiv and web searches on the name returned nothing.

**Failed checks:** The Farnocchia et al. 2026 Nature Astronomy paper on 1998 SH2 could not be opened (503/403), so its tables may name this object. The ESA NEOCC Yarkovsky list was unreachable. Only ~2.5 kB of arXiv 2411.09750 text beyond the abstract page was available. No quantitative coma limit was measured. MPEC/CBET notices were not checked. Size and albedo are unmeasured.

P(real) 0.92, P(unreported) 0.7

## 2010 MA151 - 2017 BD92
RA 54.4835, Dec -17.6872

Two small asteroids of nearly equal brightness on almost exactly the same orbit, which may have parted only a few thousand years ago.

**Skeptic:** survives (key number reproduced: True). The pairing is about as secure as orbits allow, and I ran the close-encounter test the finder had not done. Over 6,000 years, 99% of 24x24 clone pairs with random Yarkovsky drift come within 5,000 km: best 95 km, median 780 km, at only 0.035 m/s (0.018-0.051). Median time is 2,760 years ago (5-95%: 2,370-3,920). The nominal along-track crossing is at 2,850 years. In my scan of 1.60 million orbits the partner is 1,800 times closer than the next neighbour, so chance is negligible (below 1e-9). They are not one object listed twice: both were measured on 4 common station-nights. The caution is the age. The orbits differ by under about 0.1 m/s throughout the last 4,000 years, so an encounter at the along-track crossing is almost automatic. The crossing could be a later re-alignment of an older pair, and my 6,000-year window cut off the finder's tail to 14,000 years. Treat 'a few thousand years' as the simplest reading, not a proven age.

**Numbers:** Position is geocentric for 2026-12-25; 2017 BD92 is at 52.076, -18.349. H = 19.23 +/- 0.28 and 19.22 +/- 0.36, or roughly 0.4-0.5 km each for an assumed albedo of 0.2 (not measured). a = 1.88999 au, e = 0.0662, i = 24.18 deg. Differences: da = -9.2e-6 au, de = -5.2e-6, di = -4e-5 deg, dnode = -5e-5 deg, dperi = 0.0014 deg, dM = 1.38 deg. Longitude crossing: median 2.8 kyr (5-95%: 2.3-14.3), found in 86% of clone combinations. Orbit-difference minimum: median 2.0 kyr (1.0-16.8). Current orbit difference is only 0.07 m/s.

**Evidence:** Sixth-closest match among 1.33 million orbits. The nominal orbits converge to about 0.01 m/s with a longitude crossing at 2.85 kyr. They are certainly two bodies: Pan-STARRS measured both on 5 common nights, for example about 2 deg apart on 2023-07-23. Near-equal sizes are unusual, because spin-up fission is expected to release a clearly smaller secondary.

**Null test:** Pairing: 0 pairs with D < 0.3 in four jittered catalogues, against 127 real. Convergence: 8 of 592 random-direction fakes passed the < 0.03 m/s test, against 3 of 37 real pairs, one of which is the known 458271-796785.

**Boring explanation:** A real pair that is older than it looks. The present orbit difference is so small that convergence is easy, and Yarkovsky drift lets the crossing move from 2 to 14 kyr. No close-encounter run was done for this pair. Equal brightness could also hide different albedos or shapes.

**Already listed:** Not found in Johnston's list or in the text search of the same 11 arXiv papers. Web searches on both names found nothing.

**Failed checks:** Same as lead 1: Kyrylenko 2024 not read directly, the Kuznetsov paper failed to download, Wang & Xu 2025 and the ApJ 2026 paper not read in full, SIMBAD offline, claims() not run, MPML only through web search.

P(real) 0.95, P(unreported) 0.75

## (48514) 1993 FN22 - 2014 QS487
RA 331.2336, Dec -10.4495

Two asteroids, one about 2 km wide and one several times smaller, that seem to have been a single object or a bound pair until about 2,200 years ago.

**Skeptic:** survives (key number reproduced: True). Everything important reproduced with separate code. I used fresh JPL orbits and covariances, 24x24 clones, planets plus four large asteroids, and random Yarkovsky drift. All clone pairs come within 5,000 km: best 32 km, median 1,570 km, at a median 2,250 years ago (5-95%: 2,117-2,380) and 0.064 m/s (0.011-0.121). The along-track gap crosses zero at about 2,220 years, and the orbit-shape difference reaches its minimum of 0.03 m/s at 2,330 years. In my own count over 1.60 million MPC orbits, the partner is 228 times closer than the next neighbour. The chance of any such match is below about 3e-5. They are two bodies: both were observed on 8 common station-nights and differ by 3 mag. The remaining weakness is the age, since a lucky line-up of an older pair cannot be fully excluded (the finder's 1.5% rate, which I did not repeat).

**Numbers:** Position is geocentric for 2026-12-25; the secondary is at 332.150, -10.165. H = 15.72 and 18.76 +/- 0.31. JPL lists a primary diameter of 1.85 +/- 0.32 km and albedo 0.355 +/- 0.087. a = 2.5451 au, e = 0.238, i = 3.81 deg. Osculating differences: da = -6.3e-5 au, de = 6.8e-5, di < 1e-5 deg, dnode = 0.005 deg, dperi = -0.010 deg, dM = -0.86 deg. Age from longitude crossing: 2.24 kyr (5-95%: 2.10-2.46). Age from the minimum of the orbit difference: 2.33 kyr (2.10-2.48). JPL observation counts are 1774 and 81, both condition code 0.

**Evidence:** Two partly independent clocks agree: the four eccentricity and orbit-plane differences shrink to about 0.01 m/s at 2.33 kyr, and the along-track separation crosses zero at 2.24 kyr. In the close-encounter run all 1,600 clone combinations came within 10 Hill radii (one Hill radius is about 430 km). Closest approach was 16 km at best and 1,540 km in the median; relative speed was 0.017-0.13 m/s (5-95%), against an escape speed of about 1.1 m/s. The same code gives 7.0 kyr for 87887-415992 and 18.4 kyr for 5026-2005 WW113, near the published values (about 7-8 and 18 kyr).

**Null test:** Pairing: jittering nodes and perihelia by 3 or 10 deg gave 0 pairs with D < 0.3 in four trials, against 127 real ones, so chance alignment is very unlikely. Convergence: 592 fake secondaries with same-size offsets in random directions passed the < 0.05 m/s plus longitude-crossing test 9 times (1.5%), against 6 of 37 real pairs. About 0.6 of the 37 would pass by luck, so the age is less certain than the pairing. The fakes did not go through the clone or close-encounter runs.

**Boring explanation:** A genuine but older pair whose orbits happen to line up again about 2.2 kyr ago. This is unlikely because every clone converges and the encounter is slow, but a 1.5% luck rate applies. They are not one object listed twice: JPL has both observed on 13 common nights and they are now about 1 deg apart.

**Already listed:** Not found in Johnston's list (updated 2026-09-20), which carries 40 rows tagged to Kyrylenko 2024, 10 to Kyrylenko 2021 and 47 to Nesvorny 2024. Not found in a text search of arXiv 1901.05492, 2009.04523, 2107.10345, 2208.06207, 2310.17985, 2407.18221, 2508.00753, 2602.20382, 2606.25772, 2612.04628 or 2601.03990. Web searches on both names found nothing.

**Failed checks:** The A&A page of Kyrylenko 2024 returned a bot check and was not read; its 40 pairs were checked only through Johnston's list. A Kuznetsov group paper (CAOSP 51, 226) failed to download. Wang & Xu 2025 (Astron. Nachr.) and the 2026 ApJ near-Earth pair paper were not read in full. SIMBAD is offline, the claims() helper was not run, and the MPML archive was only reached through web search.

P(real) 0.93, P(unreported) 0.75

## J1705+1721 broken radio ring (three arcs)
RA 256.431, Dec 17.365

Three glowing radio arcs lie on one circle about 2 arcminutes across with nothing detected inside, apparently in a distant galaxy cluster; if they belong to it, the circle is about 2.5 million light-years wide.

**Skeptic:** weakened (key number reproduced: True). The radio emission is real and the geometry reproduces, but the likeliest reading is ordinary cluster radio sources, and the cluster was already catalogued.

Reproduced from fresh LoTSS DR3 FITS cutouts with my own code:
- 6 arcsec map: patches of 9.1 (E), 11.8 (S), 2.3 and 2.3 (NW) mJy, total 25.5 mJy.
- Circle fit radius 58.7 arcsec, scatter 6.2 arcsec; 11 of 18 azimuth bins above 4 sigma; interior 3+-11 uJy/beam against ring 160.
- 20 arcsec map gives a radius of 59.8 arcsec but twice the scatter (13 arcsec). There the S and NW pieces nearly join.
- E and S arcs are visible by eye in RACS-low and RACS-mid, so they are not LOFAR artefacts. I did not re-measure those fluxes. NW was not evident to me there. Nothing is visible in the VLASS image.

What weakens it:
- The lead says the nearest catalogued cluster is 118 arcsec away. That is wrong. WHL J170547.5+172201 (Wen+2012 and Wen & Han 2015; photo-z 0.5125, 12 members) is centred on 256.44806+17.36707, the bright galaxy on the E arc. NED also lists WHL J170546.2+172155 (z 0.522) about 40 arcsec from the search centre.
- In my radio-on-optical overlay that brightest cluster galaxy sits at the north tip of the E arc, which runs south and then bends west. That looks like a head-tail radio galaxy belonging to the central galaxy.
- That leaves the S arc and faint NW patches as separate relic, tail or fossil emission. A single ring is not needed. I did not calculate the chance of three sources lying on one circle.

Radius is 389 kpc at z=0.555, if the cluster association holds.

**Numbers:** Circle fit to the arcs: radius 58.6 arcsec, flux-weighted radial scatter 6.5 arcsec. 144 MHz flux: E arc 9.0+-0.9, S arc 11.8+-1.2, NW arc 2.3+-0.3 plus 2.4+-0.3 mJy; total 25.6+-1.6 mJy; map rms 61 uJy/beam. Interior mean -11+-8 uJy/beam against ring mean 130 uJy/beam. Emission is above 4 sigma in 11 of 18 azimuth bins (20 deg each); the gap is on the north side. RACS-low (888 MHz) in 28 arcsec apertures: E 2.8+-0.5 mJy (5.4 sigma), S 2.0+-0.5 mJy (3.8 sigma), NW 2.9 sigma. Rough 144-888 MHz index -0.5 (E) and -0.8 (S), untrustworthy because beams differ. Likely redshift 0.55-0.58 (photometric only), giving radius about 390 kpc if the arcs are at that distance.

**Evidence:** All three arcs are clear in both the LoTSS 6 arcsec and 20 arcsec images. The E and S arcs are also seen independently at 888 MHz (RACS-low) and 1.37 GHz (RACS-mid, 5.7 and 5.8 sigma), so these two are not LOFAR artefacts. Legacy Survey DR10 photo-z show 7 galaxies with z 0.50-0.62 within 1.3 arcmin where 1.3 are expected, and 21 within 3 arcmin where 6.8 are expected. The brightest (256.4480+17.3671, z_phot 0.555+-0.015) sits on the E arc.

**Null test:** Same filter on sign-flipped images of 809 cells: 158 detections at q>2.2 against 115 in the same cells unflipped, so the filter score alone proves nothing. I looked at 49 flipped-image stamps by eye (taken when about 650 flipped cells were done) and none looked like a real arc or ring. This object scored q=3.0. The null tests noise and sidelobes; it does not test whether three real sources could line up on a circle by chance.

**Boring explanation:** Most likely two or three tailed or relic radio sources in one cluster that happen to lie on a circle, with the E arc being a radio galaxy whose host is the z=0.555 galaxy, or a set of cluster merger relics. I doubt pure chance somewhat because the curved S and NW arcs have no obvious host in the optical image and the interior is empty, but no central host galaxy was identified, so it is not a textbook odd radio circle.

**Already listed:** The pieces are 7 separate rows in the LoTSS DR3 source catalogue (e.g. ILTJ170542.46+172100.7, ILTJ170547.65+172152.1), not singled out as one object. Not in the 18 LoTSS circles (arXiv 2602.18294), the chingchang/odd-radio-circle GitHub list, the LoTSS DR3 cluster catalogues (Zenodo 20022649, nothing within 5 arcmin) or the Skydex findings (text search). No hit in the extracted text of the Peyton Survey III preprint. Nearest catalogued cluster is Wen+2024 J170550.0+172030, z 0.604, 118 arcsec away. Web searches on several forms of the name found nothing. A MORX radio/X-ray association entry exists within 60 arcsec; I did not read the row.

**Failed checks:** SIMBAD offline; NED query failed for this position; VLASS and FIRST images could not be loaded; Koribalski review arXiv 2612.21336 full text unreadable; RAD@home paper (arXiv 2510.01999) not read in full; no spectroscopic redshift found.

P(real) 0.93, P(unreported) 0.8

## HD 75860 (Gaia-BHOI-104, bow shock G264.1438+00.2735)
RA 132.721797, Dec -43.751485

A blue supergiant pushing a glowing arc of dust ahead of it is also one of Gaia's 'uncertain' black-hole candidates, and Gaia DR4's orbit shows its true motion is slower than published and points close to the arc.

**Skeptic:** not checked yet

**Numbers:** Orbit (DR4): P=1888.6+-36.7 d, e=0.751+-0.013, a0=2.032+-0.035 mas, i=115.1+-0.7 deg, significance 57, astrometric mass function 4.10 (3.77-4.46) Msun. Star: G=7.35, B2-3 I, Teff=21800+-1100 K, M=32+-6 Msun, L=6.3e5 Lsun (Kobulnicky 103-star paper). My unseen-companion mass: 23.2 (+2.4/-2.6) Msun for M1=32+-6, or 15.9+-1.7 for the older M1=15.5; assumes the companion gives no light. Proper motion: DR3 (-6.680+-0.043, +4.792+-0.048) with RUWE 2.50; DR4 orbital solution (-5.505+-0.013, +4.323+-0.018) mas/yr. LSR tangential speed: DR3 22+-4 km/s at PA 277; DR4 11-17 km/s at PA 251-274, depending on parallax zero point (0.366 or 0.425 mas) and rotation speed (225-240 km/s). Published arc: PA 260, standoff 59 arcsec.

**Evidence:** Position match to the Kobulnicky+2016 bow-shock star is 0 arcsec. The arc is visible in W3 and W4 on the side the star moves toward. The DR4 orbit predicts a false single-star motion over the DR3 time window of (-1.16, +0.43) mas/yr; the observed DR3 minus DR4 difference is (-1.17, +0.47). This supports the orbit and shows the published runaway speed (25-31 km/s) and traceback to cluster Cl 1594 (arXiv 2604.11988) used a motion contaminated by the orbit. Separately, arXiv 2612.09953 found 58 flagged Gaia velocities and a 2017 UVES velocity consistent with the orbit (K=39.5+-0.6 vs 37.8 km/s predicted).

**Null test:** The blind scan recovered this arc at PA 240 with W4 score 2.98; at score >3 the scan gives 10 aligned vs 5 opposite, so the image score alone is weak evidence. Chance of a random direction falling within about 15 deg of the arc is about 8%. The DR3-DR4 agreement uses the same satellite, so it is a consistency check, not fully independent.

**Boring explanation:** The companion is probably an ordinary main-sequence O star. By my rough estimate a 16-23 Msun O star would give only about 4-5% of the visible light and could be missed beside this supergiant. That is why the Gaia team rated it 'uncertain'. The arc lies in the Gum 18 H II region, so some of the dust structure may be unrelated.

**Already listed:** Both halves are published separately: bow shock and runaway (Kobulnicky 2016 and later papers; arXiv 2604.11988), and black-hole candidate (arXiv 2612.04279, 2612.09953; its orbit is also in 2612.30798). I found nobody linking them: none of 13 recent black-hole/DR4 binary papers I text-searched contains 'bow shock', and a web search for the pair found no such claim.

**Failed checks:** SIMBAD offline. NED not checked: the claims() run timed out before printing. VizieR answered (581 tables) but I only skimmed titles. X-ray: no rows in XMM, ROSAT 2RXS, Chandra or eRASS1 tables near the star; three Swift pointings lie nearby and were not analysed. No independent long-baseline proper motion was tested.

P(real) 0.9, P(unreported) 0.7

## Thin cold stream candidate 7-9 deg south of Indus, crossing in front of the LMC (possibly the 'Indus spur')
RA 63.0605, Dec -73.9636

A long, very narrow ribbon of stars about 10 kpc away, probably the shredded remains of a star cluster, passes in front of the Large Magellanic Cloud, and pieces of it had been catalogued as clusters belonging to the Magellanic Clouds.

**Skeptic:** survives (key number reproduced: True). I pulled Gaia DR4 again (level-4 HEALPix pixels over RA 20-96, Dec -78 to -66) and used no orbit and none of their code. I fitted smooth curves in position and proper motion through the 8 RV stars, then counted other stars along that curve in 0.5 deg strips.

G 19-20.3: 162 stars within 0.5 deg of the track, against 24-31 per strip just outside it, so about 107 excess. Four proper-motion offsets of 1.2 mas/yr gave 23-74 in the same place, with no comparable narrow peak.
G 18-19: 27 stars, against about 4-9 per neighbouring strip.
G 11-16.5: 9 stars, against 0-2 in the offset tests.
The excess is present in every 2 deg bin along about 17 deg (5, 11, 14, 19, 22, 19, 21, 24, 29). LMC contamination only appears more than 0.5-1 deg off the track at the eastern end.

RVs: all 8 match a straight-line trend from 111 to 165 km/s within 9 km/s. Of the stars with matching proper motion and RV within 10 km/s, 9 lie within 0.3 deg of the track and only 4 are scattered elsewhere. The ninth on-track star is 4639758925402603392 (RV residual -3 km/s). The RV is about 40-50 km/s higher than the published Indus track at the same RA (about 73 km/s at RA 51, against about 122).

What is weaker than claimed: separateness from Indus. The angular momentum depends strongly on the assumed distance. I get (-1108,1304,-454) at 9 kpc, (-1655,1638,-588) at 10.3 kpc and (-2247,1961,-764) at 11.5 kpc, and its direction is within about 7 deg of one published Indus track. So it is a real, narrow, cold structure, but it could be Indus debris and not a separate cluster stream. I did not redo the orbit fit (chi2, pericentre, apocentre), the metallicities or the colour-magnitude diagram.

**Numbers:** Followed from about RA 25, Dec -74 to RA 88, Dec -70.5; the track is still visible to the edge of my data, and four catalogue fragments on the same orbit span RA 0-93. The single orbit fitted to 8 RV stars gives chi2 = 23 for 26 degrees of freedom. Reference star (G=12.9): RA 63.060, Dec -73.964, pm (7.14, 1.02) mas/yr, RV 125.2+-0.5 km/s. RV rises from 111 km/s (RA 42) to 165 km/s (RA 88). Fitted distance 10.3+-0.8 kpc. Rms width of the RV stars 0.22 deg (about 40 pc). Pericentre 9.7 kpc, apocentre 13.3 kpc in a static Milky Way potential without the LMC. Angular momentum (kpc km/s) = (-1696, 1647, -578) with star-to-star scatter (23, 21, 42), against (-1530, 2368, -987) with scatter (137, 157, 73) for Indus stars in the same region. XP [M/H] of the 8 stars is -0.7 to -1.4; RVS [M/H] of the two brightest is -1.45 (-1.75 to -1.13) and -0.81 (-1.07 to -0.35). RV stars, DR4 ids: 4640317408590535424, 4641036008159041920, 4629358193944150144, 4653355932868798592, 4652627162819320832, 4651313413932750592, 4657085304569528192, 4657308367947707264.

**Evidence:** (1) Nine DR4 RV stars share proper motion and velocity in a region offset from Indus; 8 of them lie within about 0.45 deg of one orbit over roughly 14 deg, while 14 Indus stars in the same region miss that orbit by 5-12 deg. (2) The orbit was fixed from RV giants with G<16.1, then tested on fainter stars with no RV. Counts within 0.5 deg of the predicted track, against the count expected from offset proper motions: 118 vs about 6.5 at G 19-20.2, 17 vs about 3 at G 18-19, 11 vs about 0.7 at G 16-18. (3) The excess runs along the whole track and its colour-magnitude diagram shows a subgiant branch and main-sequence turnoff at the fitted distance. (4) An independent DR4 clustering catalogue has four low-significance groups on this orbit with matching proper motions.

**Null test:** Whole pipeline on a catalogue with velocities shuffled among neighbours in position: 128 seeds with score >3, against 236 in the real data; most of the shuffled finds are leftover Omega Cen stars, plus at least one Sgr group (I listed the top 12 of 19 groups). For this feature: 124 windows displaced in proper motion and/or RV, same sky area, gave a mean of 0.10 and a maximum of 2 stars, against 9 observed. For the faint stars: 157 candidates within 0.5 deg of the track against 20-34 per equal-area strip at 1.5-3.5 deg, so roughly 130 excess stars.

**Boring explanation:** It is a piece of the known Indus stream: the published Indus spur, or debris stripped from the same dwarf galaxy. This is quite possible as an origin. Against it being just the edge of Indus: the angular momentum differs clearly, the track is much narrower, and few stars lie between the two. Distances for the angular-momentum comparison came from a smooth assumed distance trend for Indus, so that offset needs a proper joint fit. LMC contamination is not a good explanation, because LMC stars differ by about 5 mas/yr in proper motion and roughly 100 km/s in RV.

**Already listed:** Partly. Yang et al. (arXiv 2603.09305, MNRAS 547 stag488) mark a small overdensity below Indus with five STREAMFINDER stars, call it a possible spur, give no RVs for it, and mask the LMC where this track continues; my track passes through the same area of their residual map. Hunt et al. (arXiv 2612.39517) list CCATS_3234 (87.4, -70.6), CCATS_3209 (92.6, -69.6), CCATS_3686 (18.7, -74.4) and CCATS_3827 (0.1, -70.4) as separate low-significance groups flagged as LMC/SMC and not as Galactic. None of the 217 galstreams tracks matches within 2 deg with similar proper motion. I found no paper presenting it as one stream, nor any with its velocities or orbit. Beas, Wayfinding, Achelous and Sita do not match its position and motion.

**Failed checks:** VizieR (CfA mirror) timed out or returned errors, so the STREAMFINDER 2024 member table could not be read and I could not check whether its five spur stars are the same stars. SIMBAD offline. Via Machinae 2026 candidates have no coordinates in the page text I read, so not compared. The Euclid DR1 stream positions were not compared. No non-Gaia photometry or spectroscopy was checked. LMC gravity was not included in the orbit.

P(real) 0.98, P(unreported) 0.55

## EUCL streak at J043349.98-510426.9 (host WISEA J043349.97-510426.7)
RA 68.45825, Dec -51.07414

A small galaxy with one perfectly straight, thin, bluish streak about 11 arcsec long (roughly 50 kpc if the rough distance is right) sticking out of one side only, with no counterpart on the other side.

**Skeptic:** weakened (key number reproduced: True). The feature is real, but the likely answer is ordinary: an edge-on, one-sided tidal tail. I cut out Euclid DR1 tile 102018679 again and measured it with my own code. In a box 3-11 arcsec from the host I get g 24.79, r 23.50, i 23.11, z 23.12, VIS 23.15, Y 22.81, J 22.74, H 22.74, all within about 0.1 mag of the claim. My noise estimate includes sky confusion, so significance is about half the claimed value: VIS 7.5 sigma, r 7.4, J 5.2, H 4.9, Y 4.8, i 4.4, g and z only about 2.5. VIS and ground-based r still agree independently, so it is not an artefact, trail or spike. Median VIS width is about 0.5 arcsec. No curvature is detected (1.1 sigma). Nothing positive shows on the opposite side, and nothing lies beyond 11.5 arcsec. The line misses the nucleus by 0.50+-0.04 arcsec (claim 0.38+-0.03), which counts against a wake or jet from the nucleus. The brightness is also more uneven along its length than claimed, with peaks varying by about a factor of 2-3. The finder's own sheet shows two other hosts with similar thin tails. There is no redshift. Interesting as a very straight tail, not as a runaway black hole candidate.

**Numbers:** Host: VIS 20.58, photo-z 0.32 (70% range 0.21-0.39, 90% 0.18-0.48). Streak: main catalogue object -684613151510753381 at 68.46132 -51.07534, plus -684598485510746769 nearer the host; host object -684582474510741422. The streak runs to about 11.5 arcsec from the host nucleus, position angle about -54 deg. Straight to 0.026 arcsec rms over 3-10 arcsec. VIS FWHM 0.51+-0.02 arcsec (not deconvolved), so resolved, about 2.4 kpc at z=0.32. The fitted line misses the host nucleus by 0.38+-0.03 arcsec. Flux in a 1.7 arcsec wide box from 3 to 11 arcsec: g 24.7+-0.2, r 23.47+-0.08, i 23.1+-0.13, z 23.2+-0.2, VIS 23.14+-0.05, Y 22.8+-0.1, J 22.7+-0.1, H 22.7+-0.1. Streak r-H = 0.77+-0.13 against 1.77 for the host in the same kind of box; g-r = 1.26+-0.2 against 1.18. Surface brightness is nearly uniform along the length. The same box on the opposite side (4-6 arcsec) shows nothing positive. Streak photo-z is loose: median 0.51 (70% range 0.43-3.66) and 0.40 (0.15-0.50) for the two pieces.

**Evidence:** Seen in two independent telescopes' data: Euclid VIS (23 sigma), Y, J, H (11-12 sigma each) and the ground-based DES r (14 sigma), i (8 sigma), g (6 sigma), taken years apart. That rules out a satellite, asteroid, cosmic ray or detector artefact. It is not a diffraction spike: it ends, is resolved, and starts at a galaxy.

**Null test:** Among 809 flat, narrow streaks, 51 have a bright source (>30 sigma) just beyond a tip, against 25.3+-3.5 when the search direction is rotated at random (ten rotated sets). So about half of all 'streak pointing at a source' cases are chance, and part of the excess is leftover star spikes. Alignment alone therefore proves little. This object rests on its one-sided shape and on joining the host in the image, not on that statistic.

**Boring explanation:** A one-sided tidal tail seen nearly edge-on, like the Tadpole galaxy; I think this is by far the most likely answer. Points for it: the streak is about 2.4 kpc wide where a runaway black hole's wake should be much thinner, it misses the nucleus by 0.38 arcsec, it blends into the host's lopsided outer light, and its g-r matches the host. Points against a plain tail: it is very straight and uniform, no opposite tail or merging partner is visible, and it is 1 mag bluer than the host in r-H. A lined-up edge-on galaxy or a background lensed arc is also possible. A synchrotron jet looks unlikely because the light drops from r to g.

**Already listed:** Listed, not singled out: automatic rows in the Euclid DR1 MER and photo-z catalogues, and AllWISE. NED has only the WISE source, with no redshift. RACS-low radio catalogue (J/other/PASA/38.58) returned no rows within 60 arcsec. arXiv searches found no Euclid streak or runaway black hole search and no paper naming this position. The Anomalus paper (2612.25535) covers spectra in the northern deep field only.

**Failed checks:** VizieR all-catalogue cone timed out twice (partial answer only, not read for matches). Gaia DR4 cone gave no answer. IRSA TAP failed. Data Lab query for the Legacy Surveys photo-z failed; the Legacy photo-z catalogues tried on VizieR printed no rows, not confirmed as empty. SIMBAD offline, TNS not checked. VLASS does not reach this declination. No spectrum looked for in Euclid NISP or DESI beyond NED.

P(real) 0.97, P(unreported) 0.85

## 2002 GJ8
RA 155.8783, Dec 10.1606

A ~0.5 km near-Earth asteroid that a 2014 study flagged as a possible dead comet from its unstable orbit also seems to be getting a comet-like push that neither JPL nor NEODyS includes.

**Skeptic:** survives (key number reproduced: True). I tried to break it and could not, but it is a moderate signal rather than a secure one. My own fit, with fresh MPC data, Eggl debiasing (which the finder had not applied) and fully correlated nights, gives A2=(-3.93+-0.55)e-12, 7.1 formal sigma; chi2 falls from 102 to 51. Without debiasing it is -3.76e-12. Hold-outs: without 2007, -4.1+-0.7e-12, and 2007 is predicted to 0.4 arcsec while gravity-only misses by 2.1. Without 2012, -3.5+-0.9e-12, and gravity-only misses by 2.9. Without 2023 it is only 1.4 sigma, and without both 2007 and 2012 there is no constraint. So the result rests on three positions in 2007 and three in 2012, tied to 2023. Shifting 2002 by 0.4 arcsec or dropping any one main station leaves -3.5 to -4.2e-12. The main worry was the 0.052 au Jupiter pass in June 2015, since ASSIST has no Jupiter oblateness or moons. I computed that missing kick (about 1.3 cm/s) and also let a free kick absorb the signal. With a 1-10 cm/s allowance A2 stays at -3.5 to -3.7e-12 at 3.8-5.3 sigma. Gravity-only then needs a kick of about 19 cm/s, over ten times the expected size, and still fits worse (62 against 51). Doubling the later errors gives 3.8 sigma. The search covered about 340 objects, so a realistic confidence is around 4 sigma before that penalty.

**Numbers:** Position is my prediction for 2026-12-25 (V~27). a=3.223 au, e=0.684, q=1.018 au, i=30.4 deg, T_J=2.605, H=19.57. A2=(-3.25+-0.44)e-12 au/d^2 formal; realistic error with night-correlated noise ~0.85e-12, so 3.8 sigma. chi2 falls from 169 to 116 (245 dof). Roughly 50 times the Yarkovsky limit; similar size and strength to 2003 RM.

**Evidence:** Data span 2002, 2007, 2012 and 2023. Hold-outs: without 2007, A2=(-3.05+-0.58)e-12 predicts 2007 to 0.3 arcsec, while gravity-only misses by 2 arcsec. Without 2012, A2=(-3.60+-0.60)e-12 predicts 2012 to 0.3 arcsec, while gravity-only misses by 2 arcsec. Without 2023, A2=(-3.1+-1.4)e-12. All agree. The result survives shifting all 2002 positions by 0.4 arcsec, doubling the 2002 errors, or using only good 2002 stations (-3.0 to -3.5e-12). Water-ice force law: (-3.14+-0.43)e-12.

**Null test:** 20,000 gravity-only simulations with night-correlated errors: 4 reach the observed A2. Among 340 comet-like-orbit asteroids refitted the same way, this is one of 3 with formal |A2/sigma|>5; the others (2010 HY22, 2019 PA) are weaker cases, so the search does have non-Gaussian tails.

**Boring explanation:** Bad old astrometry combined with a close pass by Jupiter (0.052 au on 2015-06-02) that magnifies small errors. I added the missing Jupiter plus Galilean-moon quadrupole kick (~1.3 cm/s) and random kicks of equal size: A2 stayed between -3.1 and -3.5e-12. The 2007 epoch is only 3 Spacewatch positions; dropping all station-291 data leaves (-2.8+-0.7)e-12, 3.9 sigma formal.

**Already listed:** The push itself: not found. The JPL solution of 2025-03-27 has no model parameters and NEODyS has none. Fernandez et al. 2014 (arXiv 1405.1448) names it among 8 near-Earth asteroids on unstable comet-like orbits that 'might be inactive comets', from dynamics only.

**Failed checks:** No star-catalogue debiasing was applied and station weights are my own approximations. Pan-STARRS z warps of 2012-10-30 show nothing at either predicted position (V~21.1, too shallow, inconclusive); the 2012-11-11 g frames miss the target. The Farnocchia 2026 paper and ESA NEOCC list were unreachable. No image was checked for coma.

P(real) 0.65, P(unreported) 0.88

## (51498) 2001 FW80 - 2016 EF349
RA 166.2693, Dec 19.7272

A kilometre-sized asteroid and a much smaller one that appear to have separated about 3,500 years ago.

**Skeptic:** weakened (key number reproduced: True). The pair is genuine, but the 3,500-year age is not secure. In my scan of 1.60 million orbits the partner is 453 times closer than the next neighbour, with a chance match below about 1e-5. My independent backward run has the nominal along-track crossing at 3,430 years and the smallest orbit difference (0.03 m/s) at 3,530 years, close to the claim. However, the clones spread widely: closest approaches run from 320 to 5,460 years (5-95%), with a median of 3,630, and the relative speed reaches 0.76 m/s at the upper end. There is a second along-track crossing at about 320 years, though the orbits differ by about 0.8 m/s then, so that one is not a separation. After about 3,000 years the along-track gap stays small and the clones' median orbit difference is 0.2-0.4 m/s, so close passes happen over a long stretch and do not fix a date. The secondary has only 22 observations on 6 nights. Fair statement: a new, very young pair, probably about 3,000-5,500 years old or older.

**Numbers:** Position is geocentric for 2026-12-25; the secondary is at 164.200, 21.195. H = 15.16 and 18.48 +/- 0.35; primary about 2.8 km for an assumed albedo of 0.2. a = 2.41775 au, e = 0.139, i = 12.96 deg. Differences: da = -9.4e-5 au, de = -5.5e-5, di = 2e-5 deg, dnode = -0.0019 deg, dperi = 0.0018 deg, dM = 1.65 deg. Orbit-difference minimum: 3.42 kyr (5-95%: 3.26-5.37). Longitude crossing: 3.94 kyr (3.21-5.27). JPL condition codes 0 and 1; the secondary has 22 observations.

**Evidence:** All clone combinations have a longitude crossing. In the close-encounter run, limited to 3-5 kyr ago, 1,235 of 1,600 combinations came within 10 Hill radii (one Hill radius is about 555 km) at a median 3.4 kyr and a median 0.12 m/s, against an escape speed of about 1.5 m/s. The best approach was 49 km.

**Null test:** Same tests as lead 1: 0 jittered pairs with D < 0.3 against 127 real, and 9 of 592 fakes against 6 of 37 real pairs at < 0.05 m/s.

**Boring explanation:** The longitude difference crosses zero several times in the nominal run (about 0.3, 3.5, 7.5, 9.3 and 11.1 kyr), so the 3.5 kyr match has more chances to be luck than in lead 1. The pairing itself is secure; the age is the weak part, helped little by a secondary with only 22 observations.

**Already listed:** Not found in Johnston's list or in the text search of the same 11 arXiv papers. Web searches on both names found nothing.

**Failed checks:** Same as lead 1: Kyrylenko 2024 not read directly, the Kuznetsov paper failed to download, Wang & Xu 2025 and the ApJ 2026 paper not read in full, SIMBAD offline, claims() not run, MPML only through web search.

P(real) 0.88, P(unreported) 0.75

## Concentration of Barbara-like (L/Ld-type) asteroids around (234) Barbara: candidate old, dispersed family
RA 268.169, Dec -14.444

Asteroid Barbara is the prototype of a rare, odd class of space rock thought to be rich in some of the solar system's oldest solids, and it was thought to have no relatives nearby; Gaia DR4 colours show 38 small asteroids with nearly the same unusual colour crowded into the same narrow band of orbits.

**Skeptic:** not checked yet

**Numbers:** The RA/Dec given is Barbara's geocentric position on 2026-12-25 (it moves). Barbara's proper elements: a=2.3857 au, e=0.1735, sin i=0.2409; its DR4 spectrum has S/N 296, albedo 0.205. Selection for 'red': DR4 S/N>20, smooth spectrum, slope 480-690 nm >1.4 per micron, slope 730-970 nm >0.4 per micron, albedo >0.1 or unknown. In the box a=2.3-2.5 au, sin i=0.225-0.265, 39 of 229 asteroids pass (17%, Barbara included), against 37 of 2,137 (1.7%) at other inclinations (sin i 0.12-0.36) in the same distance range. The lower edge is sharp: 6 of 229 at sin i 0.21-0.23, 27 of 134 at 0.23-0.25. The 38 others have mean a=2.419 (scatter 0.037), e=0.175 (0.042), sin i=0.245 (0.008), diameters about 1.8-7.4 km, median albedo 0.265 (16-84%: 0.20-0.34). Brightest: (7133) Kasahara, (2642) Vesale, (68414), (122596), (52799), (74203).

**Evidence:** (1) Of 385 same-size boxes across the main belt, the ones with the highest fraction of this spectral type are here (24 of 80 = 30% at a=2.35-2.45, sin i=0.24-0.28; median box 0%). (2) The median spectrum of the 38 follows Barbara's to about 1-3% from 400 to 930 nm; the red cut forces part of this likeness. (3) A different telescope agrees: with SDSS colours, 64 of 301 asteroids in the box look L-like against 22 of 317 in a control zone at lower inclination (Fisher p=1.7e-7). For asteroids with no DR4 spectrum at all it is 15 of 118 against 8 of 146 (p=0.03), so that fully separate sample is only weak support. (4) The excess is present at every S/N level (box against sin i 0.12-0.20: 15/119 vs 32/1171 at S/N 12-20; 9/65 vs 5/370 above S/N 50). (5) A 2015 paper on Barbara (arXiv 1502.00460) said no family was visible and that future spectroscopic surveys could reveal an anomalous concentration of L/Ld asteroids in this region.

**Null test:** Shuffling the colour labels among the 2,366 asteroids at a=2.3-2.5 au, sin i 0.12-0.36, 2,000 times: the largest excess in any 0.04-wide sin i window was 15.6, against 33.1 observed. The box limits and the red cut were chosen after I had seen the cluster, so the shuffle test, which scans all windows, is the fair number. The test that would point to a true collisional family (smaller members lying farther from Barbara in distance from the Sun, the V-shape) is NOT significant: rank correlation 0.21, permutation p=0.10.

**Boring explanation:** The grouping of colours looks solid, but it may not be one break-up. It could be a region where primordial L-type asteroids simply survived, or fragments of several parents. No standard clustering link exists: only 1 object lies within 100 m/s of Barbara, and the spread in eccentricity is far larger than a simple ejection from a body of about 45 km would give, so a family would have to be very old and stirred by resonances. Against pure background: other parts of the inner belt with the same distances lack these colours, and the sin i edge near 0.23 is sharp. The one known family in the box, (1892) Lucienne (450 members in my clustering), contains none of the red objects and is S-type.

**Already listed:** No published Barbara family or inner-belt L-type concentration found. arXiv 1502.00460 states that no family is identified. Not mentioned in the DR3 L-type family paper (2407.08522), the Scania L-type family paper (2509.17642, which names Barbara only as the prototype), the DR4 family paper (2612.04578, which studies Eos, Koronis, Massalia and Scania/Henan), the DR3 primitive-asteroid paper (2601.13925), or 2612.31543, 2612.28291, 2612.26710 and 2603.29806 (text search for 'Barbara'). The individual asteroids carry DR4 class numbers (mostly 13 and 5), so they are listed but, as far as I found, not singled out as a group.

**Failed checks:** Could not open A&A 705 A121 (2026, 'Two faces of L-type asteroids'), which discusses Barbara and is the paper most likely to pre-empt this, nor the JWST paper PSJ ae374e. The DR4 taxonomy paper (Galluccio & Delbo 2026) was not found online. SsODNet gave no usable family or taxonomy data for the members, and the AstDyS and Nesvorny family lists did not load, so catalogue memberships were not checked. SkyMapper and VISTA colours were not analysed. SIMBAD offline. 'claims' was not run (it is position-based and does not suit moving objects). Conference abstracts only partly checked.

P(real) 0.7, P(unreported) 0.75

## J0114+0825 (radio core ILT J011446.9+082517)
RA 18.69544, Dec 8.42146

A distant galaxy firing two opposite jets that end in bright radio clouds spanning roughly 3 million parsecs (about 10 million light years), which would put it among the largest known galaxy-powered structures.

**Skeptic:** weakened (key number reproduced: True). A real, convincing giant double, but the headline size of more than 3 Mpc is not established.

Reproduced from fresh LoTSS DR3 FITS cutouts:
- Lobes of 190 and 184 mJy inside 3 sigma at 20 arcsec resolution, both with tails pointing inward (the claim's figures come from fitted catalogue components, so they differ).
- Peaks about 363 arcsec apart on 4 arcsec pixels (claim 372). The 3 sigma edges reach 215 and 218 arcsec from the core, about 430 arcsec end to end (claim 417).
- Compact central source of 4.9 mJy near the midpoint (claim 6.25).
- Lobes are also visible in NVSS, TGSS, RACS-low and RACS-mid.

Size with Planck18:
- 417 arcsec is 2.76 Mpc at z=0.55, 2.99 at 0.655, 3.16 at 0.755 and 3.45 at 1.021.
- 372 arcsec between peaks is 2.66, 2.82 and 3.08 Mpc at z=0.655, 0.755 and 1.021.

Why it is weakened:
- The only spectroscopic value, DESI z=1.0214, has a delta-chi2 of only 11.4, and its fibre sat on the neighbour 1.7 arcsec from the radio core.
- The host's DR8 photo-z of 0.655+-0.114 is flagged unclean. So the source is safely above about 2.5 Mpc if the host is right, but 3 Mpc is close to a coin toss.
- The rival compact source about 80 arcsec south-east of the centre is present in both LoTSS maps and RACS-mid, while the claimed core is barely visible at 1.4 GHz and absent from the VLASS picture. The core is therefore not secure.

**Numbers:** Outer 3-sigma extent 417" (6.95'); peak-to-peak lobe separation 372"; arms 176" and 196"; bend 3.4 deg. 144 MHz flux (LoTSS DR3): lobes 212.3+/-3.0 and 148.0+/-2.2 mJy (a further 78 mJy component is fitted in the east lobe), core 6.25+/-0.39 mJy. NVSS 1.4 GHz lobes 17.9+/-1.1 and 13.3+/-1.0 mJy. Host redshift is not settled: photo-z 0.76+/-0.10 (LS DR9) or 0.66+/-0.11 (DR8, flagged unclean) for the galaxy 0.3" from the radio core; DESI DR1 z=1.0214 (ZWARN=0 but delta-chi2 only 11.4) for a blended neighbour 1.7" away. Projected size from the outer extent: 2.98 Mpc (z=0.655), 3.16 Mpc (z=0.755), 3.45 Mpc (z=1.021). From lobe peaks only: 2.8 Mpc at z=0.755 and 3.08 Mpc at z=1.021. Planck18 cosmology.

**Evidence:** Classic edge-brightened double: both lobes have tails pointing back to a compact radio source near the midpoint, which coincides with a red galaxy (AllWISE J011446.92+082516.8, W1=16.24). Both lobes are detected independently in NVSS, TGSS and RACS-low.

**Null test:** Shuffling the position angles gave 2906, 2981 and 2939 aligned pairs against 3183 real ones, so alignment alone proves little. Requiring tails on both lobes: 65 pairs with strong inward tails against 38 with outward tails. This object scores 6.1 on a cut of 1.0 and was one of a few dozen that looked like obvious doubles by eye. I ran no blind by-eye null. The same search recovered 10 of the 100 known >3 Mpc giants north of the equator, so it is only about 10% complete.

**Boring explanation:** It is an ordinary giant slightly under 3 Mpc: at the photo-z of 0.66, or measuring between lobe peaks, it falls below 3 Mpc. A second compact radio source (FIRST 1.21 mJy, VLASS 0.83+/-0.23 mJy, at 18.71246 +8.40798, near the east lobe) could be the true core instead. The central source is not in FIRST or VLASS, so it has a steep spectrum, which is unusual for a core. The alternative has no catalogued optical counterpart within about 5"; its redshift, and so the size, would then be unknown, and the arms would be lopsided (about 100" and 273").

**Already listed:** Not in Oei+2023, Andernach & Brueggen 2025, the LoTSS-DR3 giant list (2611.13185), or the VizieR versions of Proctor 2016, Kuzmicz 2018 and 2021, SAGAN I and SAGAN III. A web search on the name found nothing. The lobes are separate rows in NVSS, TGSS and LoTSS DR3. The position has no LoTSS DR2 sources, so DR2-based lists should not cover it. Andernach's private compilation (over 12,000 giants) may include it.

**Failed checks:** NED did not answer. SIMBAD is offline. The all-catalogue VizieR cone returned nothing even though DESI and other catalogues do have entries there, so I count it as failed. The full table of the TGSS giant-candidate paper (arXiv 2608.08410, 5,595 candidates) was not accessible, and that is the most likely place for it to be listed. The VLASS image cutout failed, so only the VLASS catalogue was used. Zenodo was not checked.

P(real) 0.92, P(unreported) 0.65

## [O III] halo around KUV 03459+0037 (WD 0345+006, SDSS J034831.33+004616.3)
RA 57.130571, Dec 0.771175

A very hot dying star about 1,300 light-years away sits at the centre of a faint glowing cloud of oxygen, wider than the full Moon looks, that I could not find in any list I checked.

**Skeptic:** already_known (key number reproduced: True). The nebula is real, but it is already published, with the same star named as its source.

Reproduced from fresh NSNS cutouts: [O III] excess 1.52, 1.30, 0.98, 0.72, 0.42, 0.22 R in their rings. The inner 6 arcmin give 1.41 R, against at most 0.18 R in 200 offset positions.
Reproduced from 254 SDSS spectra that I downloaded and measured with my own code (sky positions of the fibres came from the earlier agent's list): 5007 = 6.94+-1.94 (under 6 arcmin), 2.74+-0.52 (6-12), 0.44+-0.27 (12-18), -0.14+-0.25 (25-45), and 4959 = 1.44+-0.85 and 1.53+-0.38. Three line-free wavelengths show no positive signal.

**Numbers:** Star: DAO white dwarf, G=15.72, DR4 parallax 2.510+-0.030 mas (398+-5 pc), published Teff about 84,000-87,000 K. NSNS [O III] 5007 above background: 1.55, 1.35, 1.02, 0.78, 0.47, 0.27 Rayleigh at 0-3, 3-6, 6-9, 9-12, 12-15, 15-20 arcmin (scatter of nearby patches 0.08 R). Half-brightness radius about 9-12 arcmin (1.0-1.4 pc); traced to about 18 arcmin (2 pc). Emission centroid 0.4 arcmin from the star. SDSS fibres, 5007 flux in 1e-17 erg/s/cm2 per fibre: 6.78+-1.10 (<6 arcmin, 13 fibres), 2.87+-0.37 (6-12 arcmin, 44), 0.72+-0.37 (12-18 arcmin, 82), 0.17+-0.22 and -0.12+-0.13 further out. 4959 line: 1.67+-0.80 and 1.03+-0.35.

**Evidence:** Two independent datasets: narrowband images and SDSS spectra of unrelated galaxies, quasars and stars that happen to lie around the star. Both show [O III] peaking at the star and fading outward, and the spectra put it at the rest wavelength of 5007. The weaker 4959 line is present at a ratio consistent with 1:3. It has the highest [O III] score of the 588 white dwarfs in the wide scan (13.3). No matching round H-alpha or [S II] feature; H-alpha there is patchy (scatter 0.7 R). No Gaia star brighter than G=9 lies within 0.35 deg, so a bright-star ghost is unlikely.

**Null test:** Images, wide scan, [O III] score > 5 with all 8 sectors positive: 18 of 588 real positions against 2 of 588 positions shifted by 2.2 deg; score > 8: 9 against 0. Small scan, score > 5: 21 of 588 against 3 of 588, and one of those 3 false positions is this same nebula seen off-centre; score > 8: 11 against 0. These counts include already-known nebulae. SDSS spectra: 126 random centres in the same field gave at most 0.93 (1.3 sigma) within 9 arcmin, against 5.36+-0.67 at the star.

**Boring explanation:** Most likely ordinary interstellar gas lit up by the star's ultraviolet light, like the haloes around PG 0108+101 and KPD 0005+5106, and not a true planetary nebula shell. That is still a real star-centred nebula. A chance patch of [O III] is unlikely given the centring and the null tests. The shape is a filled, smooth glow, not a ring.

**Already listed:** The star is well known (B/wd, Kleinman 2013, Kiso survey). No nebula listed there in: planetarynebulae.net full list (about 1,300 entries, updated 23 Dec 2026; nothing within 2.5 deg), Chornay & Walton 2021, Acker V/84, MASH, Lynds and Green catalogues, Yuan & Liu 2013 (faint planetary nebulae in SDSS spectra; text search only), Frew 2008 thesis (text search for the star name), arXiv 2612.34184 and 2604.20280, and web and arXiv searches. The emission itself is visible in the public NSNS DR0.2 map, so its authors or amateurs may already know of it.

**Failed checks:** HASH planetary nebula database (server unreachable); SIMBAD (offline); the all-catalogue VizieR cone never returned; NED and Zenodo not queried. DESI DR1 has no fibres within 0.45 deg of the star; DESI DR2 needs a login and was not used. The SDSS spectrum viewer refused bulk requests (403), so spectra came from the public SDSS file server.

P(real) 0.96, P(unreported) 0.6

## EUCL J031846.8-324940 (blue giant arc near a z~1.13 cluster)
RA 49.69486, Dec -32.82783

A long, thin blue streak curves around a massive red galaxy seen about 8 billion years in the past, most likely a much more distant galaxy stretched by gravity.

**Skeptic:** survives (key number reproduced: True). I pulled fresh Euclid DR1 mosaics in VIS, Y, J, H and DES g,r,i,z from the archive's S3 store and wrote my own segmentation and fit. Arc (both pieces joined): 8.4 arcsec long, axis ratio 5.1, circle radius 5.4+-0.2 arcsec, centre (-0.7+-0.1, -0.9+-0.2) arcsec from the red galaxy. That matches the claim. The arc shows in VIS, Y, J, H and in ground-based r and i, so it is not an image artefact. The long straight streak nearby is a separate feature, probably a trail or ghost. New support: in matched 0.7 arcsec apertures both pieces drop out in g and are flat redward (west g-r 1.29+-0.18, r-i 0.33; east g-r 1.80+-0.36, r-i 0.12). That is what one source at z about 3.5 would show, and it weakens the conflict between the two photo-z values. Queried again: red galaxy 1.17 (90% range 0.98-1.21); main piece 3.61, but its 90% range is 0.44-3.78, with a small second peak at 0.47. Against: the east piece is about 0.4+-0.17 mag redder in VIS-H (faint red clumps overlap it), there is a kink at the east end, no counter-image is shown, and there is no spectrum. A tidally stretched foreground galaxy is less likely but not excluded.

**Numbers:** Main arc piece 6.9 arcsec long, with a fainter knot continuing it to the east. Circle fit: radius 5.4+-0.3 arcsec, centre (-0.7+-0.2, -0.8+-0.3) arcsec from the red galaxy in image x,y. Main arc piece VIS 22.10, H 21.52, VIS-H 0.58 (my photometry); red galaxy VIS-H about 2.6. Red galaxy Euclid photo-z 1.17 (70% range 1.02-1.19). Main arc piece photo-z 3.61 (3.47-3.72), but the eastern piece gets 0.43 (0.33-0.52). Rough isothermal velocity dispersion about 580 km/s if z_lens=1.15 and z_source=3.6 (hand estimate, not a lens model).

**Evidence:** The arc bends around the red galaxy, its fitted centre lies about 1 arcsec from that galaxy, and it is about 2 mag bluer in VIS-H. The WH24 catalogue has a cluster at photo-z 1.126 (richness 46) whose centre is 55 arcsec away, close to the galaxy's own photo-z. The ground-based Legacy Surveys image shows the red galaxy and a faint smudge at the arc position. ECLIPSE network ensemble score 0.999, volunteer score 2e-4, never shown to experts.

**Null test:** Blind grading failed as a general test: I gave an A to 31/140 candidates, 11/40 ECLIPSE non-lens (X) controls and 6/20 true grade-A controls, so my grade alone proves nothing. Separate geometry test: with 6 similar red galaxies in the 36 arcsec field, a random arc centre falls within 1.1 arcsec of one 1.8% of the time. That number was worked out after choosing the object, so it is only indicative.

**Boring explanation:** A disturbed or tidally stretched blue galaxy, or two blue galaxies in line, near the cluster. The streak has a kink at its east end and two bright knots, and the two pieces have conflicting photo-z values. The smooth curve centred on the red galaxy and the matching blue colour favour lensing.

**Already listed:** Not in ECLIPSE (nearest entry 826 arcsec), the Q1 list, lenscat, Zhang+2026 cluster lenses, or the Ma+ 23 Dec 2026 DR1 cluster-lens list (2612.39596). Ma+ did screen this cluster field, scored it 56 and marked it 'below_threshold', so it was looked at but not reported. Its scores are rows in the ECLIPSE cutout table: listed, not singled out.

**Failed checks:** The catalogue of 2612.10219 (4,432 further DR1 lens candidates) needs a login, so it was NOT checked; this is the main novelty risk. The full VizieR cone search timed out (two named catalogues worked). SIMBAD offline. The 'dark-source' DR1 search cited by Ma+ was not found. Two GitHub collections (euclid-oddities, euclid-dr1-cosmic-telescopes) were cut off at 30 MB and only partly searched.

P(real) 0.8, P(unreported) 0.5

## WISEA J025555.04+472219.9
RA 43.97949, Dec 47.37212

An apparently ordinary Sun-like star 247 light-parsecs (about 800 light-years) away shines ten times too brightly at 12 microns, as if surrounded by a large amount of warm dust like the debris of a recent planetary collision.

**Skeptic:** not checked yet

**Numbers:** DR4: G=12.27, BP-RP=1.02, parallax 4.051 mas (247 pc), RUWE 1.02, Teff 5476 K, logg 4.50, [M/H] +0.28, RV 14.3+-0.5 km/s, speed relative to local standard of rest 46 km/s (U,V,W = -37,-27,-2). AllWISE W1 10.404+-0.060, W2 10.272+-0.021, W3 7.913+-0.019, W4 6.980+-0.105. Observed/photosphere: W1 1.06, W2 1.20, W3 10.3, W4 23.8. Excess 19.5+-0.4 mJy at 12 um and 12.9+-1.3 mJy at 22 um. Single blackbody: about 396 K, dust/star luminosity about 1.8% (chi2 1.9). DR4 rotation period 9.05 d. NEOWISE W2 range 0.11 mag over 21 visits (reduced chi2 6.0).

**Evidence:** W3 centroid is 0.2 arcsec from the Gaia position moved to 2010.5 (peak/rms 114). The NEOWISE W1/W2 position moves at (32.1+-1.3, -16.2+-1.3) mas/yr against Gaia (32.9, -17.0); this mostly tracks the starlight, so it does not prove that the 12 um source moves too. The nearest other DR4 source is 15.9 arcsec away and 6 mag fainter. No H-alpha emission in the DR4 XP spectrum. W2 scatter exceeds all control stars.

**Null test:** W3 centroid test: contaminating galaxies should be spread evenly in area. Of 34 stars with 12 um excess above 7 mJy whose centroid was measured, 14 lie within 0.35 arcsec and only 1 lies at 1-3 arcsec, which predicts about 0.02 chance alignments inside 0.35 arcsec. Variability control: 23 similar normal stars gave W2 ranges up to 0.11 mag and reduced chi2 up to 3.0, against 0.11 mag and 6.0 here, so the variability is only mildly significant.

**Boring explanation:** Most likely a genuine warm debris disc around a star of a few hundred Myr, which is rare but a known class. By my rough estimate a 9-day rotation at this temperature means about 0.5-0.7 Gyr, so it is NOT shown to be old. A dusty background galaxy exactly behind the star is possible but unlikely from the centroid test. A close binary is not excluded: DR3 lists an RV amplitude of 11.9 km/s, with a constancy p-value of only 0.04.

**Already listed:** Listed, not singled out: it is a row in the automatic WISE YSO-candidate catalogue of Marton et al. 2016 (J/MNRAS/458/3479). A LAMOST DR7 spectrum exists (Teff 5532, logg 4.61, [Fe/H] +0.34). Not in Contardo and Hogg 2024, the 25-star list of arXiv 2612.25147, or the VizieR tables queried for the Assef AGN, Hunt clusters, ASAS-SN and VSX lists. No hit by Gaia id or WISE name in Zenodo or web search, nor in local copies of the AstroSolver files, the skydex and oddstar repositories and the W3-screen repository. Not in the NVSS or VLASS catalogues.

**Failed checks:** SIMBAD offline; NED did not answer; ZTF light curve query failed; GitHub code search was not done, only web search and cloned repositories; no Legacy Survey image could be loaded (unWISE and W3 images only); LAMOST spectrum not inspected; nearby comoving stars not searched; alpha Per membership not formally tested, though proper motion and distance do not match as I remember them.

P(real) 0.88, P(unreported) 0.6

## 2010 LU108
RA 270.2202, Dec -38.7416

A very dark 0.8 km near-Earth asteroid that has just been re-observed drifts about 10 times faster than sunlight-driven heating should allow, much like the listed 'dark comet' 2001 ME1.

**Skeptic:** already_known (key number reproduced: True). The acceleration is real in the data, but two public notes this month already make the claim. My own fit with debiasing gives A2=(+5.79+-0.58)e-13 au/d^2 (10.1 sigma); chi2 falls from 143 to 42. Without debiasing it is +6.19e-13. JPL gives (+5.56+-0.57)e-13. Whether it is outgassing or an unusually strong heat-driven push is disputed.

**Numbers:** Position is my prediction for 2026-12-25. a=2.229 au, e=0.823, q=0.394 au, i=9.5 deg, T_J=3.07, H=19.95, D=0.825 km, albedo 0.026 (NEOWISE). My fit: A2=(+6.11+-0.35)e-13 au/d^2; JPL: (+5.56+-0.57)e-13. chi2 falls from 409 to 111 (311 dof). About 15 times a nominal Yarkovsky value, ~9 times even for a density of 0.5 g/cc.

**Evidence:** My independent fit reproduces the JPL value over four epochs (2010, 2016, 2020, 2026). Without 2016 data, A2=(6.8+-0.5)e-13. Without 2010, (5.3+-1.9)e-13. Without 2026, it is not significant: (2.3+-2.3)e-13. The low albedo and orbit fit a dormant comet.

**Null test:** 20,000 gravity-only simulations with night-correlated noise: scatter 7.5e-14, maximum 3.0e-13; observed 6.1e-13 (8.2 sigma, 0 exceed).

**Boring explanation:** An unusually strong Yarkovsky effect on a small-density body, or biased 2010 astrometry (with 2010 held out, its positions are off by 0.5 arcsec in the well-constrained direction). It would need a density well below 0.5 g/cc to be Yarkovsky, but the margin is much smaller than for 2016 TA56.

**Already listed:** Listed, not singled out: JPL SBDB carries the A2 value (solution of 2026-12-01). It is absent from the dark-comet papers checked on arXiv, and name searches found nothing.

**Failed checks:** The Farnocchia 2026 paper and ESA NEOCC list were unreachable. NEODyS was not checked for this object. No images were inspected for coma. My Yarkovsky limit is a scaling from Bennu, not a thermal model.

P(real) 0.75, P(unreported) 0.7

## J1812+4409 (ILT J181213.89+440821.2, extended)
RA 273.00409, Dec 44.15224

A quasar whose old radio clouds stretch about 2 million parsecs, while its centre is bright at high radio frequencies, as if the engine recently switched back on; an earlier catalogue recorded only half of it.

**Skeptic:** already_known (key number reproduced: True). It is already in a published giant radio galaxy catalogue, so it cannot be offered as a new giant. The lead named that table as the one it could not check.

Published entry: Mostert+2024 (J/A+A/691/A185) lists ILTJ181213.89+440821.2 with this host position, 1.68+-0.38 Mpc, 3.64 arcmin, z=0.789+-0.446 (photometric), credited to Hardcastle et al. 2023.

What may still be new is a correction to that entry: a secure redshift, and a second lobe to the north-west that doubles the angular size.

Reproduced:
- DESI DR1 z=0.33168+-0.00007, QSO, ZWARN 0, delta-chi2 105, fibre on the host. Seen in both NOIRLab and VizieR.
- 144 MHz fluxes: SE lobe 52.5 mJy, core 8.7, NW patch 6.9 inside 3 sigma (claim 23.8 for the full diffuse lobe, which I did not recover).
- Peaks at 201 arcsec on each side, almost exactly opposite; about 402 arcsec is 1.98 Mpc, and the claimed 428 arcsec outer extent is 2.11 Mpc.
- Core is brighter at 1.4 GHz (NVSS peak 14.7 mJy/beam) than at 144 MHz, and is bright in the VLASS picture, so a rising spectrum is supported.

Remaining doubt: the NW patch is faint, diffuse and invisible in NVSS, and it could be unrelated. The symmetry favours a real lobe. With the correct redshift and only the published 3.64 arcmin, the source would be about 1.07 Mpc, so the published size is wrong either way.

**Numbers:** DESI DR1 z=0.33168+/-0.00007, type QSO, ZWARN=0, delta-chi2=105. Outer extent 428" (7.14') = 2.11 Mpc; peak-to-peak 403" = 1.98 Mpc; arms 199" and 204"; bend 0.9 deg. 144 MHz: SE lobe 56.2+/-0.8, NW lobe 23.8+/-1.8, core 9.5+/-0.3 mJy. Core at higher frequency: NVSS 17.2+/-0.6 mJy (1.4 GHz), VLASS 32.6+/-0.4 mJy (3 GHz, quick-look calibration), so flux rises with frequency. WISE W1-W2=1.21.

**Evidence:** The VLASS core lies about 0.3" from the quasar. The quasar sits almost exactly midway on the line joining the lobes. The SE lobe is brightest at its outer end with a tail towards the core. The NW lobe is diffuse, shows no obvious host galaxy in the Legacy image, and was not seen in a quick look at the NVSS image, suggesting a steep spectrum and old plasma.

**Null test:** Same search as above: 3183 aligned pairs against about 2940 with shuffled angles; 65 inward-tail pairs against 38 outward. This pair's tail score is 0.9, just below the strong cut of 1.0. An on-axis central source is common by chance (253 pairs above 15 sigma against 234 off-axis), so the case rests on symmetry and on the core being a quasar. A rough estimate of an unrelated diffuse source landing this symmetrically is about 1 in 1000 per object, before allowing for the 1,780 pairs examined.

**Boring explanation:** The NW patch is an unrelated faint relic or cluster source, leaving a one-sided source of 216" (about 1.1 Mpc). I doubt this because of the matched arm lengths and the 0.9 deg bend. The rising core spectrum may be variability, since the surveys were taken decades apart. A wrong DESI redshift is possible: the Legacy photo-z values are higher (0.44 to 0.79) but very uncertain.

**Already listed:** Partly. Hardcastle+2023 (LoTSS DR2) lists the same optical host with only the SE lobe and core (LAS 216", 69.8 mJy) and no redshift. Not in Oei+2023, Andernach & Brueggen 2025, the LoTSS-DR3 giant list, the giant-quasar lists of Kuzmicz 2021 and SAGAN III, Proctor 2016 or SAGAN I. The quasar is a row in DESI DR1. The 2.1 Mpc size and the NW lobe were not singled out in anything I could read.

**Failed checks:** The Mostert+2024 LoTSS DR2 giant table (over 11,000 objects, covering this area) was not available on the VizieR mirror, and that is the most likely place for it to be listed. The full TGSS candidate table (arXiv 2608.08410), NED, SIMBAD, Zenodo and the all-catalogue VizieR cone were not checked. There is no RACS coverage. No web search was made on this name.

P(real) 0.85, P(unreported) 0.6

## CWISE J030820.35-385201.2
RA 47.085123, Dec -38.866599

A very faint, very cold brown dwarf candidate, probably 400-500 K and roughly 25-30 light-parsecs-scale nearby (about 25-30 pc), seen by WISE at 4.6 microns and by Euclid as a point with methane colours.

**Skeptic:** not checked yet

**Numbers:** Euclid AB (2 FWHM aperture): Y 23.31+-0.11, J 23.00+-0.08, H 23.35+-0.10, VIS 26.2 at only 2.4 sigma. CatWISE W2 16.67+-0.09, W1 19.47 (S/N 1.1, so W1-W2 about 2.8 is really a lower limit). J_E(Vega approx)-W2 = 5.42+-0.12. On the same scale known T8 = 4.07-4.5, T9 = 4.5-4.95, known Y0 WISEA J0302-5817 = 6.02. CatWISE motion (-0.03+-0.12, +0.33+-0.12) arcsec/yr. WISE-to-Euclid offset 1.74 arcsec, about 0.18 arcsec/yr for the assumed 9.6 yr baseline (Euclid observed 2025-01-18/19). Distance about 25-30 pc if its absolute W2 is about 14.3-14.8; this is an estimate from memory of the T9-Y0 sequence, not a parallax.

**Evidence:** Clean point source in the Euclid Y, J and H images, almost nothing in VIS. Y-J=0.31 and J-H=-0.35 are near the colours of the recovered known late-T dwarfs. The offset from the WISE position is consistent with the CatWISE motion (1.7 sigma). It is the reddest source in J-W2 among those I consider clean and found in no list.

**Null test:** Whole search: 95 real matches against 0-3 when Euclid positions were shifted by 1-2 arcmin (four shifts). For J-W2>4: 44 real against 0-3. Flipping the sign of the motion still gave 52 matches (19 with J-W2>4), because most objects move slowly, so motion alone is weak proof here.

**Boring explanation:** An ordinary T9 dwarf near 500 K, or a WISE source that is a blend and only partly due to the Euclid source, which would make it look too red. The images show no other source within about 3 arcsec, but W2 has only S/N 12. J-H=-0.35 is at the weak end of the methane range.

**Already listed:** Automatic CatWISE and Euclid catalogue rows only. Not found in: SPHEREx blind search catalogue and known list (it is fainter than their W2<16.5 limit), SPIFF table (16,917 objects), Backyard Worlds 2026 Table 1 (about 3,000 objects), UltracoolSheet, Euclid DR1 LTY paper names in the text (2611.35138), and VizieR tables of Meisner+2020a,b, Kirkpatrick+2021 and 2024, CatWISE motion list.

**Failed checks:** SIMBAD not available. Full VizieR cone search timed out; only 7 specific tables were read. The full Euclid LTY table (to be put at CDS) was seen only as far as names printed in the paper. Unpublished Backyard Worlds lists cannot be checked. No SPHEREx or Euclid spectrum was examined.

P(real) 0.85, P(unreported) 0.75

## CWISE J094834.98+692622.4
RA 147.146104, Dec 69.43973

A slow-moving, very cold brown dwarf candidate at the T/Y boundary, the kind that motion searches miss.

**Skeptic:** not checked yet

**Numbers:** Euclid AB: Y 23.18+-0.11, J 22.53+-0.06, H 23.08+-0.09, VIS not detected (S/N 0.6). CatWISE W2 16.45+-0.08, W1 19.12 (S/N 3.7), W1-W2 = 2.67. J_E(Vega approx)-W2 = 5.16+-0.10 (known T9 = 4.5-4.95, known Y0 = 6.02). CatWISE motion (0.08+-0.09, 0.01+-0.10) arcsec/yr, not significant; WISE-to-Euclid offset 0.76 arcsec, about 0.08 arcsec/yr. Distance about 23-30 pc if absolute W2 is about 14.1-14.6 (estimate from memory, not a parallax).

**Evidence:** Point source in Euclid J and H, blank in VIS, with no neighbour within about 4 arcsec. Y-J=0.65 and J-H=-0.55 match late-T/Y methane colours. Brightest in W2 of the clean unlisted candidates redder than T9.

**Null test:** Same search-wide test: 44 real against 0-3 shifted matches for J-W2>4.

**Boring explanation:** A normal T9 dwarf. With no significant motion a compact galaxy is possible in principle, but blue J-H, red Y-J and no VIS light together are hard for a galaxy to produce.

**Already listed:** Automatic catalogue rows only. Inside the nominal selection of the SPHEREx blind search (W2<16.5, W1-W2>=1.5) but absent from its published 976-object catalogue and known list, so it probably fell below their threshold there; that is a caution as well as an opportunity. Not in the SPIFF table, Backyard Worlds 2026, UltracoolSheet, or the 7 VizieR tables checked.

**Failed checks:** SIMBAD not available; full VizieR cone search not completed; full Euclid LTY table not seen; the Euclid Y-band image cutout came back empty (the Y value is from the catalogue); no spectrum examined.

P(real) 0.85, P(unreported) 0.75

## Compact [O III]-only nebula around Gaia DR4 3400710338530870272
RA 81.217901, Dec 18.542528

A little-studied hot white dwarf candidate about 1,660 light-years away sits in a small round patch of oxygen glow that does not show up in hydrogen light.

**Skeptic:** survives (key number reproduced: True). Reproduced, but from the same survey images only. Fresh NSNS cutouts give [O III] excess 1.52, 1.04, 0.54, 0.23, 0.10 R in their rings. The inner 6 arcmin give 1.28 R, against at most 0.44 R (scatter 0.10) in 200 offset positions in the same field. Centroid 0.8 arcmin from the star. The H-alpha excess (0.38 R) is far inside its 1.1 R scatter, and [S II] shows nothing.

Artefact test: bright stars do leave [O III] blobs in this survey. My search of the 2.5 deg field found three blobs. The other two sit at the positions I remember for the naked-eye stars 111 Tau and 115 Tau (from memory, not looked up). The third is this one, and it has no Tycho star brighter than V 9.5 within 6 arcmin. The nearest star brighter than V 8.5 is V 7.5 at 20 arcmin and shows no obvious blob of its own. So a stellar ghost is unlikely.

Gaia DR4 confirms the star's numbers: G=16.57, BP-RP=-0.154, parallax 1.963+-0.045 mas, RUWE 1.03. There is still no second dataset and no spectrum of the star, so its temperature is a photometric guess. It ranks below PG 0046+078 on evidence.

**Numbers:** Star: G=16.57, BP-RP=-0.15, DR4 parallax 1.963+-0.045 mas (509+-12 pc), catalogue Teff about 64,000 K from photometry only. NSNS [O III] excess: 1.49, 0.98, 0.52, 0.23, 0.11 Rayleigh at 0-3, 3-6, 6-9, 9-12, 12-15 arcmin (patch scatter 0.11). Half-brightness radius roughly 5-6 arcmin (about 0.8 pc). H-alpha excess 0.13 R at the centre, but the H-alpha scatter there is 1.7 R. Centroid about 1 arcmin from the star.

**Evidence:** Clear round [O III] patch on the star in NSNS, scores 9.0 (small scan) and 10.6 (wide scan); nothing matching in H-alpha, [S II] or the continuum image. ONE DATASET ONLY.

**Null test:** No shifted position scored above 8 in [O III] in either scan (0 of 588 and 0 of 588). At real positions 11 and 9 did, most of them already-known nebulae.

**Boring explanation:** Interstellar gas ionised by the star, or an unrelated [O III] patch or image artefact in a crowded, dusty region (galactic latitude -9.6).

**Already listed:** No nebula in planetarynebulae.net (nothing within 2.5 deg), Chornay & Walton 2021, V/84, Lynds or Green catalogues. The star is not in B/wd, B/mk or the hot-subdwarf list; it is a row in the Gaia white dwarf catalogue.

**Failed checks:** No independent confirmation: DESI DR1 has no data there and the nearest SDSS spectra are more than 0.5 deg away. HASH unreachable; SIMBAD offline; all-catalogue VizieR, NED, Zenodo and Gaia DR4 table checks not completed.

P(real) 0.8, P(unreported) 0.6

## J0823+4353 (SDSS J082311.26+435318.5 = PGC 2231560, plus companion nucleus SDSS J082311.52+435316.4)
RA 125.79801, Dec 43.8879

A disturbed galaxy known to hold one feeding black hole appears to have a second bright, independently flickering one 3.4 arcsec away; if both are in the same galaxy they are about 10 kpc apart and probably merging.

**Skeptic:** not checked yet

**Numbers:** Separation 3.43 arcsec (about 10.5 kpc if both are at z=0.182). A: G=17.10, z=0.1824 (SDSS broad-line quasar). B: G=18.42, BP-RP=1.10, RUWE 1.13, parallax 0.06+-0.14 mas, proper motion (0.04+-0.07, 0.03+-0.04) mas/yr, DR4 quasar probability 0.9995. Gaia G over 34 visits: A 16.88-17.41, B 18.14-18.76; scatter within a visit 0.012 (A) and 0.015 mag (B); chi2 against constant 5203 and 5717 for 33 degrees of freedom. Spearman correlation of A with B is -0.33 (p=0.055).

**Evidence:** 1) B has zero parallax and proper motion and is classed as a quasar and as a variable AGN in DR4. 2) Gaia resolves the two nuclei and both vary far above the within-visit scatter, with different histories: in 2014-15 A faded while B brightened. 3) ZTF, a separate survey, resolves both; B is brightest near MJD 58590 (r=17.57, g=18.04) and fainter by MJD 58780-58846 (r=17.74-17.84, g=18.37-18.33), matching Gaia (G=18.14-18.19 at MJD 58589-58640, 18.5-18.6 at MJD 58775-58827). 4) Legacy Survey model-subtracted image shows both points inside one lopsided, tidal-looking envelope. 5) The calibrated Gaia BP/RP spectrum of B has a blue continuum and a broad bump at about 775 nm, where H-alpha falls at z=0.182.

**Null test:** For B's variability: scatter within single Gaia visits is 0.015 mag against 0.14 mag overall. Removing a scan-angle pattern only lowers the overall scatter from 0.142 to 0.127 mag, and brightness does not depend on scan direction relative to A (p=0.63), so this is not light leaking from A. No blank-field or shuffled-sky null was run for the pair itself. Rough chance-alignment estimate, not a measured null: about 6 quasars per square degree at G<18.7 gives about 2e-5 per target, or about 0.002 over the 112 images viewed.

**Boring explanation:** The main worry is that B is an unrelated background quasar at z about 0.53-0.55. The DR4 redshift for B is 0.533, and my crude line fit prefers 0.55 over 0.182 (chi2 336 against 431 for 252 points). That fit is not reliable: the same model gives 421-464 for A at its true redshift, and the low-resolution spectrum of B may contain light from A. In favour of one system: the shared envelope and the low chance-alignment rate. A foreground star is ruled out by zero motion plus the variability.

**Already listed:** A is a known quasar (SDSS DR16Q, Milliquas; radio source in FIRST, VLASS and LOFAR). B is only a separate SDSS photometric object classed as a galaxy in NED, a DR4 quasar candidate, and component 2 of a two-component system in the DR4 lens-search table, where is_quasar is False. Listed, not singled out. No match in eight papers read as full text (arXiv 2611.38152, 2504.06415, 2607.00093, 1910.02969, 2603.03042, 2612.05683, 2510.09059, 2612.02681) or in web searches. The low-redshift Gaia pair search 1910.02969 stopped at 3 arcsec, just inside this separation.

**Failed checks:** DESI DR1 spectra and Legacy Survey catalogue at NOIRLab (service down); SIMBAD (offline); TNS; the VizieR cone search looked at only 133 catalogues, so I queried Milliquas and DR16Q directly; eight other VizieR tables returned no rows, but I did not confirm those queries were valid; X-ray archives and other dual-AGN compilations not checked; Zenodo search by name returned nothing.

P(real) 0.5, P(unreported) 0.75

## Faint [O III]+[N II] halo around PG 0046+078
RA 12.157895, Dec 8.045706

A hot helium-rich white dwarf about 860 light-years away is surrounded by an extremely faint glow of oxygen and nitrogen gas; an earlier search around this same star recorded no nebula.

**Skeptic:** survives (key number reproduced: True). I downloaded the DESI DR1 spectra again (8 coadd files) with my own reader and line measurement, in 1e-17 erg/s/cm2 per fibre.

5007: 1.19+-0.15 (under 6 arcmin, 38 fibres), 0.32+-0.08 (6-12), 0.02+-0.05 (12-21), 0.00+-0.03 (21-45).
4959: 0.49+-0.13 under 6 arcmin, close to the expected 1:3 ratio.
[N II] 6585: 0.70+-0.08, 0.65+-0.05, 0.36+-0.04, -0.07+-0.02.
H-alpha: 0.94+-0.14, 1.01+-0.09, 0.50+-0.05, -0.10+-0.02.
Line-free wavelengths (5030, 4982, 6610) are consistent with zero.
Fresh NSNS cutouts: [O III] excess 0.56, 0.37, 0.23 R; the inner 6 arcmin give 0.47 R, against at most 0.18 R in 200 offset positions.

Correction to the lead: a star of about V 4.6 lies 28 arcmin south, and its halo makes the bright H-alpha and [S II] blob there. The claim that the H-alpha patch is 'brighter to the south' is therefore at least partly a stellar artefact. It does not affect the DESI lines.

The likely nature is interstellar gas ionised by the star, a known type of object (PG 0108+101 and PG 0109+111 are published examples). It is real but scientifically modest.

**Numbers:** Star: DO white dwarf, G=15.54, DR4 parallax 3.781+-0.027 mas (264+-2 pc). DESI DR1, 1e-17 erg/s/cm2 per fibre: 5007 = 1.22+-0.13 (<6 arcmin, 38 fibres), 0.35+-0.07 (6-12 arcmin, 111), 0.06+-0.05 (12-21 arcmin), -0.01+-0.03 beyond; 4959 = 0.51+-0.12 (<6 arcmin); [N II] 6585 = 0.71+-0.07, 0.67+-0.05, 0.35+-0.04, -0.05+-0.02 in the same rings. NSNS [O III] excess: 0.55, 0.37, 0.23 Rayleigh at 0-3, 3-6, 6-9 arcmin (patch scatter 0.07).

**Evidence:** DESI fibres and NSNS images independently show [O III] peaking at the star. [N II] fades more slowly outward than [O III], the layering expected around a hot ionising star.

**Null test:** 25 random centres in the same DESI field gave at most 0.22 (2.0 sigma) within 7 arcmin, against 1.09+-0.11 at the star. A line-free wavelength (5030) gave -0.11+-0.12. In the images alone it is marginal (small-scan score 4.9, wide-scan 5.4), a level where shifted positions also give a few false hits.

**Boring explanation:** Interstellar gas ionised by the star. The H-alpha patch is off-centre and brighter to the south, so the star may simply be lighting part of a larger cloud.

**Already listed:** The star is in Table 2.4 of Frew's 2008 thesis (targeted H-alpha nebula search around hot white dwarfs) with nebula 'no'. No nebula there in Chornay & Walton 2021 (matched by star id) and no hit in one web search. I did not run the wider catalogue cones I ran for the first lead.

**Failed checks:** HASH unreachable; SIMBAD offline; no VizieR cone, NED or Zenodo check made for this star; SDSS query for this field not completed.

P(real) 0.93, P(unreported) 0.6

## J2037-6022 (candidate compact triple quasar at z~2.8)
RA 309.358545, Dec -60.378978

Three quasar-like points of light sit within 13 arcseconds of each other, and Gaia puts all three at about the same distance (light from roughly 11 billion years ago); they could be three quasars close together in space, or less likely one quasar seen several times.

**Skeptic:** weakened (key number reproduced: True). Every catalogue number I rechecked reproduces: G 19.10/20.63/20.57; separations A-B 3.77 and A-C 12.67 arcsec; redshifts 2.772, 2.811, 2.795; combined proper-motion significance 1.8, 2.8, 1.4 sigma; epoch G reduced chi2 23.5 (A), 1.8 (B), 5.9 (C). A is a secure quasar. C is probably one: classed AGN from variability with score 0.92. B is weak. DR4's own spectral classifier calls both B and C 'star' and leaves their joint class 'unclassified'. B hardly varies and has a variability-AGN score of only 0.005. B's redshift may also not be independent: it lies 3.8 arcsec from A, which is 1.5 mag brighter, and Gaia's BP/RP windows are about 3.5 arcsec long, so A's light could leak into B's spectrum and copy its redshift. I could not test that because the spectra would not download. The agreement of B's spectrum with A's is therefore not clean evidence. What stands is a good candidate wide pair A-C (12.7 arcsec, about 100 kpc), with B an open question. I did not re-derive the 0.003 chance rate.

**Numbers:** A = 6455030834492098304: G 19.10, BP-RP 0.76, z_QSOC 2.772 (2.766-2.777), zscore 1.000, flags 0. B = 6455030834495551872: G 20.63, BP-RP 0.76, z 2.811 (2.786-2.837), zscore 0.946, flags 2076, alternative z 1.575. C = 6455030834492262656: G 20.57, BP-RP 0.99, z 2.795 (2.777-2.813), zscore 0.938, flags 28, alternative z 0.488. Separations: A-B 3.8", B-C 10.1", A-C 12.7" (about 30, 80 and 100 kpc at z 2.8). Redshift differences: A-C 0.023+-0.019, A-B 0.040+-0.026. Proper motion significance: A 1.6, B 2.9, C 1.3 sigma. Parallax significance: 0.7, 1.7, 1.3 sigma. Legacy Surveys DR10 g-r: A 0.32, B 0.48, C 0.39. AB z-W1: A 0.09, B 1.0, C 0.44 (W1 for A and B is blended).

**Evidence:** (1) Independent Gaia redshift estimates agree within about 1.5 sigma for all three. (2) Gaia's spectral comparison of A and B is good: reduced chi2 1.19, gof 1.4, Wasserstein distance 0.024. The unrelated red star beside A gives 2.0-3.0 and 0.14 against the same sources. (3) Legacy Surveys photometry is a separate dataset: all three are point sources with nearly the same optical colours and an infrared excess that ordinary stars of that colour lack. (4) G-band epoch photometry shows A (reduced chi2 23.5) and C (6.0) varying as quasars do. (5) All three are in the Gaia CRF4 quasar-candidate list with zero-like astrometry. The image shows no lens galaxy or cluster between them (nothing non-stellar brighter than about z=22 in the Tractor list), so a physical triple or a partly chance grouping is favoured over lensing.

**Null test:** Shuffling redshifts among the same sky positions gives 451-491 loose same-redshift groups of 3+ (about <100" links) against 802 real, so loose groups are mostly chance. For groups as compact as this one (<=12.7"), a uniform-sky estimate from the measured density (53 per square degree, 4.8% redshift match) expects 0.003 chance triples over the whole search; I found 3, and the other two are J1931-1653 and the known quad GraLJ1651-0417. This null does not cover wrong QSOC redshifts, stars given the same false redshift, or real quasar clustering.

**Boring explanation:** B, the weakest member, may be a star or a quasar at another redshift: it hardly varies (reduced chi2 1.8), has a poor redshift flag, a 2.9 sigma proper motion and a slightly redder optical colour. That would leave only a wide quasar pair A-C, which is much less rare. C's redshift is also flagged. I doubt the star reading because B's Gaia spectrum matches A's and it seems to have an infrared excess, but its W1 flux is blended with A and the red star.

**Already listed:** Listed individually, not singled out as a triple as far as I found. All three are in gaiadr4.qso_candidates and in the Gaia CRF4 external cross-match (A as J203726.08-602244.5, C as J203724.59-602249.5). A and C are separate targets in the DR4 lens tables; B is a component of A's field, and C is outside the 6" radius. Not in the GraL compilation, not in the 63-candidate table of arXiv:2612.05683, and not found in three web searches or in the text of five recent lensed/dual-quasar papers.

**Failed checks:** SIMBAD offline. NED gave no usable answer for this object. VizieR worked on one try but its listing covered only astrometric and Gaia catalogues, so quasar-pair and lens-candidate lists were not checked there. IRSA/CatWISE timed out. XP spectra download failed (HTTP 500). The CURLING-III wide-separation lens paper (A&A 2026) returned 403. GitHub repository skydex could not be opened from this session, so its entries were only checked through web search.

P(real) 0.45, P(unreported) 0.7

## WISEA J072335.79-331006.4
RA 110.89912, Dec -33.1684

A small orange star about 850 light-years away gives off seven times more 12-micron light than it should, consistent with hot dust, and its infrared brightness appears to flicker.

**Skeptic:** not checked yet

**Numbers:** DR4: G=14.35, BP-RP=1.59, parallax 3.834 mas (261 pc), RUWE 0.98, Teff 4492 K, logg 4.65, RV 39.1+-1.6 km/s, speed relative to local standard of rest 52 km/s (U,V,W = -47,-21,-10). AllWISE W1 11.414, W2 11.154, W3 9.388+-0.032, W4 8.04+-0.20. Observed/photosphere: W1 1.13, W2 1.51, W3 7.2, W4 25. Single blackbody about 532 K, dust/star luminosity about 2.7% (chi2 6.4, so more than one temperature is likely). NEOWISE W2 range 0.18 mag, reduced chi2 19.8 over 20 visits; W1 range 0.11 mag, chi2 8.3.

**Evidence:** W3 centroid is 0.15 arcsec from the Gaia position at 2010.5 (peak/rms 35). Excess is seen in W2, W3 and W4. No other DR4 source within 13 arcsec, and all neighbours within 18 arcsec are at least 3.3 mag fainter in G. W1 and W2 vary by more than any control star.

**Null test:** 23 similar normal stars gave W2 ranges up to 0.11 mag and reduced chi2 up to 3.0, against 0.18 mag and 19.8 here. W3 centroids of all 75 measured stars: 19 within 0.35 arcsec and 16 at 1-3 arcsec, so for fainter excesses like this one contamination is more common; that predicts about 0.25 chance alignments among the 19.

**Boring explanation:** A dusty galaxy or AGN aligned behind the star (galactic latitude -8, crowded field), or a young star not recognised as such. Several W2 visits alternate high and low from one half-year to the next, which can come from scan-angle dependent blending with neighbours rather than real change. DR4 found no rotation signal, and the space motion is not typical of a young group, but its age is not measured.

**Already listed:** One VizieR row in the automatic WISE YSO-candidate catalogue of Marton et al. 2016. No hit by Gaia id or WISE name in Zenodo or web search, nor in local copies of the AstroSolver files, skydex, oddstar and the W3-screen repository (those files mostly cover higher latitudes). Not in Contardo and Hogg 2024 or the Hunt cluster members.

**Failed checks:** SIMBAD offline; NED not checked; full VizieR cone not done; no radio or optical image check; proper motion of the infrared source not tested; H-alpha equivalent width -0.147+-0.023 in the DR4 XP spectrum not interpreted; scan-angle test of the variability not done.

P(real) 0.65, P(unreported) 0.65

## CWISE J031836.34-593947.6
RA 49.653332, Dec -59.662678

A faint cold brown dwarf candidate that moved about 4 arcseconds between the WISE and Euclid pictures.

**Skeptic:** not checked yet

**Numbers:** Euclid AB: Y 23.27+-0.11, J 22.61+-0.06, H 23.06+-0.08, VIS 25.7 (S/N 3.4). CatWISE W2 16.81+-0.08, W1 18.93+-about 0.17, W1-W2 = 2.12. J_E(Vega approx)-W2 = 4.88+-0.10, like known T9 dwarfs. CatWISE motion (0.48+-0.10, 0.26+-0.10) arcsec/yr. WISE-to-Euclid offset (3.47, 1.96) arcsec, i.e. 0.41 arcsec/yr for the assumed 9.6 yr baseline.

**Evidence:** The motion fitted within WISE data predicts the Euclid position (1.2 sigma), so two datasets agree on the motion. Clean point source in Y, J and H with J-H=-0.45 and Y-J=0.65, methane-dwarf colours.

**Null test:** Same search-wide test: 44 real against 0-3 shifted matches for J-W2>4.

**Boring explanation:** An ordinary T8-T9 dwarf at about 25-30 pc, warmer than 400 K. W1-W2=2.12 is bluer than expected for T9, so W1 is probably contaminated by a nearby galaxy, or the type is earlier.

**Already listed:** Automatic catalogue rows only. Fainter than the SPHEREx search limit. Not in the SPIFF table, Backyard Worlds 2026 Table 1, UltracoolSheet, names in the Euclid LTY paper, or the 7 VizieR tables checked.

**Failed checks:** SIMBAD not available; full VizieR cone search not completed; full Euclid LTY table not seen; no spectrum examined.

P(real) 0.9, P(unreported) 0.7

## J1132+3108 closed radio loop
RA 173.0195, Dec 31.1485

A small, nearly closed radio loop with a massive elliptical galaxy on its brightest side, most likely a jet tail that has curled round into a ring about 800,000 light-years across.

**Skeptic:** weakened (key number reproduced: True). The source is real, but this is an ordinary radio galaxy with a curled or bent tail, and its radio-host match was already published. Only the loop shape seems unremarked.

Reproduced:
- 144 MHz flux is 26.2 mJy within 45 arcsec (claim 23.5+-2.4).
- Radius 19 arcsec is 119 kpc at z=0.4955.
- The 6 arcsec contours show faint emission curving round from the bright south-west part.
- The bright radio peak and a VLASS spot both lie on the brightest cluster galaxy.

Weak points:
- The hollow is marginal. My best circle (radius 16 arcsec) has its faintest 30 degree sector at 0.175 mJy/beam and its centre at 0.122, with rms 0.074 mJy/beam. The difference is less than 1 sigma per beam, so 'nearly closed' is generous. The contours look more like two streams joined at the galaxy, open or very faint to the east.
- The other radio maps do not resolve the loop, so its shape rests on LOFAR alone.

**Numbers:** Radius 19 arcsec, about 120 kpc at the host redshift 0.4955 (spectroscopic). 144 MHz flux 23.5+-2.4 mJy; ring mean 316 against interior 188 uJy/beam, so only partly hollow. All 18 azimuth bins are above 5 sigma, but the SW side is about 5 times brighter than the rest. NVSS 1.4 GHz 4.7+-0.4 mJy; RACS-low 4.0+-0.4 mJy; VLASS component 4.2+-0.9 mJy near the host.

**Evidence:** The loop is seen in both LoTSS DR3 and LoTSS DR2 images (overlapping LOFAR data, so not independent). The source is detected in NVSS, RACS-low, RACS-mid and VLASS, but those maps do not resolve the loop.

**Null test:** Same flipped-image run as the first lead: 158 flipped against 115 real detections at q>2.2 in 809 cells, and no ring among 49 flipped stamps viewed. This object scored q=3.7, but the bright SW side drives much of it.

**Boring explanation:** A bent or looped radio-galaxy tail from the brightest galaxy of a small cluster. I think this is the probable answer: the compact VLASS source is at the galaxy, and the brightest radio emission starts there.

**Already listed:** The host is the centre of cluster WH-J113204.2+310844 (Wen+2024, z 0.4955). The radio source is in NVSS and VLASS catalogues, and the host is labelled GLUE J173.0176+31.1456 FG in NED. The ring shape is not in the 18 LoTSS circles, and I found no match in the chingchang list. One web search found nothing on it.

**Failed checks:** SIMBAD offline; VLASS and FIRST images could not be loaded; LoTSS value-added host catalogue not checked; RAD@home paper not read in full.

P(real) 0.97, P(unreported) 0.6

## EUCL J054347.2-550913 (possible pair of lenses in one small field)
RA 85.94673, Dec -55.15368

Two red galaxies about 7 arcsec apart each seem to have their own blue arcs, which would be two separate gravitational lenses almost side by side.

**Skeptic:** weakened (key number reproduced: True). The sources are real and I reproduced their photo-z values: main galaxy 0.96 (90% range 0.86-1.13), companion 0.98, west arc 1.16 (1.08-1.29), south-east object 1.58 (1.39-1.78). The case for two lenses is thin. The west arc is nearly straight, does not curve round the galaxy, and its 90% photo-z range overlaps that of the galaxy, so an edge-on blue galaxy in the same structure explains it. In the individual bands the south-east object is an irregular set of red and blue clumps plus a separate linear piece, with no clear ring or matched images; a clumpy or merging galaxy at z about 1.6 is the simpler reading. The finder's own geometry test did not support the west arc, and their blind grading failed. One of the two may still be a lens; both being lenses is unlikely.

**Numbers:** Main red galaxy photo-z 0.96 (0.87-1.06), VIS 22.21, H 20.01; its close companion photo-z 0.98 (0.85-1.08). Western arc 1.6-1.7 arcsec from the main galaxy, photo-z 1.16 (1.11-1.26), catalogue VIS 23.14, H 22.14. Second red galaxy to the south-east photo-z 1.58 (1.47-1.68), with a curved feature of fitted radius 1.0+-0.5 arcsec.

**Evidence:** A thin blue arc stands beside the main galaxy, bluer (VIS-H 1.0 against 2.2) and at a higher photo-z. The south-eastern object shows a hook-shaped blue feature around a red core. Two ECLIPSE cutouts here have network scores of about 0.999 and 1.000; volunteers scored one 2.5e-6 and the other about 1.0. No expert graded either.

**Null test:** Same failed blind test as lead 1 (31/140 candidates, 11/40 non-lens controls, 6/20 true lenses graded A). The geometry test does not support this one: the western arc is nearly straight and its fitted centre is about 5 arcsec from the galaxy, with an error of 2 arcsec.

**Boring explanation:** The western arc could be an edge-on blue galaxy, and the south-eastern object could be a clumpy, merging or spiral galaxy at z~1.6. The photo-z gap between the main galaxy and the arc is small.

**Already listed:** Not in ECLIPSE (nearest entry 768 arcsec), the Q1 list, lenscat, Zhang+2026 or Ma+ 2612.39596. NED shows only WISE sources in the part of its answer I read. Its scores are rows in the ECLIPSE cutout table: listed, not singled out.

**Failed checks:** The 2612.10219 catalogue needs a login and was NOT checked. Full VizieR cone timed out. SIMBAD offline. The double-source-plane paper (2611.20166) was only text-searched for coordinates. Two GitHub collections only partly searched.

P(real) 0.5, P(unreported) 0.55

## EUCL J142238.2+732515 (compact blue arc hugging a very red galaxy)
RA 215.65926, Dec 73.42081

A bright blue arc wraps closely around one side of a very red, probably distant galaxy, as expected when a background galaxy is lensed.

**Skeptic:** weakened (key number reproduced: True). The geometry reproduces from fresh mosaics: arc 4.0 arcsec corner to corner, circle radius 1.6+-0.1 arcsec, centre (0.0, -0.6) arcsec from the red galaxy. The photo-z values, which the finder did not have, go against lensing. Red galaxy 1.24 (90% range 1.09-1.30); north part of the arc 1.02 (0.89-1.48); south knot 0.74 (0.70-0.95). The knot is placed in front of the supposed lens and the arc at or in front of it. Blending with the red galaxy makes these values shaky, but nothing positively puts the arc behind it. The proposed counter-image to the north does not match the south knot: VIS-H 0.41 against 0.92 and J-H 0.01 against 0.29, with errors under 0.1 (some contamination of the knot by the red galaxy is possible). Its own photo-z is poorly constrained. The shape, a bright compact knot with a tail bending past a red galaxy, also fits a disturbed blue companion.

**Numbers:** Arc 3.8 arcsec long. Circle fit: radius 1.7+-0.2 arcsec, centre (-0.1+-0.2, -0.6+-0.1) arcsec from the red galaxy in image x,y. Arc plus end knot VIS 22.63, H 21.84, VIS-H 0.8. Red galaxy H 20.85, VIS-H about 3.0. No photo-z obtained.

**Evidence:** The arc is centred on the red galaxy to about 0.6 arcsec and is about 2 mag bluer. A blue source 2.9 arcsec away on the north side has a similar colour (VIS-H about 0.5) and could be a counter-image or a neighbour. ECLIPSE network ensemble score 0.9996, volunteer score 3e-6, never shown to experts.

**Null test:** Same failed blind test as lead 1 (31/140 candidates, 11/40 non-lens controls, 6/20 true lenses graded A). Geometry: it is the only such red galaxy in the 36 arcsec field, so the chance of an arc centre landing within 1.1 arcsec of it is 0.3%, worked out after selection.

**Boring explanation:** A blue companion being torn apart by, or simply passing near, the red galaxy: the bright knot at the arc's south end looks like a small galaxy with a tail. No counter-image has been demonstrated.

**Already listed:** Not in ECLIPSE (nearest entry 1221 arcsec), the Q1 list, lenscat, Zhang+2026 or Ma+ 2612.39596 (field not in its parent sample). Its scores are rows in the ECLIPSE cutout table: listed, not singled out.

**Failed checks:** The 2612.10219 catalogue needs a login and was NOT checked; that search covers this brightness and image scale, so a prior listing is quite possible. NED connection reset. Full VizieR cone timed out. SIMBAD offline. The photo-z query had not returned when I stopped. Two GitHub collections only partly searched.

P(real) 0.7, P(unreported) 0.45

## NSVS 5759590 (VSX NSVS 5873479, bow shock G083.9246-00.6778)
RA 312.959174, Dec 43.324935

A star catalogued as the driver of an infrared bow shock is a tight pair of massive stars, probably trading gas, with an unseen-in-the-spectrum partner that Gaia puts at 15 or more Suns.

**Skeptic:** not checked yet

**Numbers:** DR4 single-lined orbit: P=8.23278+-0.00094 d, K=192.5+-6.6 km/s, e=0.05+-0.03, spectroscopic mass function 6.06 Msun, 37 velocities. DR4 mass table: M1=9.95 (9.50-9.99) Msun, M2 lower limit 15.1 Msun. G=12.52, Teff about 17,100 K, A_G about 4.5 mag, parallax 0.239+-0.006 mas. LSR tangential speed only about 7-8 km/s.

**Evidence:** DR4 epoch photometry folded on 8.2328 d shows two deep minima per orbit in G, BP and RP, total range about 0.63 mag in G, with strongly curved shoulders. VSX and ZTF independently give 8.23336 d. So the orbit is real and the shape suggests a star filling its Roche lobe. The W4 image shows bright extended emission around the star.

**Null test:** None specific to this object. It came from matching published bow shocks to DR4 orbits, where it had the largest spectroscopic mass function. The period is confirmed by two independent surveys.

**Boring explanation:** Two deep eclipses mean the companion is a large, light-blocking object: a massive star, perhaps inside a gas disc (beta Lyrae type), not a black hole. The low speed means the 'bow shock' may be ejected gas or a dust wave. M1 comes from a single-star model and may be wrong.

**Already listed:** Eclipsing binary in VSX and ZTF (8.23336 d), listed as a Cepheid with half the period in ASAS-SN; bow-shock candidate in Kobulnicky 2016 and 2022; orbit is an official DR4 row. I did not find a paper stating the large mass function together with the nebula.

**Failed checks:** SIMBAD offline; full VizieR cone search and the rvs_two_body_orbit query did not finish; NED, Zenodo and X-ray archives not checked; no full literature search beyond one web search and the bow-shock papers.

P(real) 0.85, P(unreported) 0.45

## LS 948 (TYC 6562-3453-1)
RA 121.03558, Dec -27.485787

A fast-moving hot O-type star has a small smudge of warm dust shifted roughly toward the direction it is travelling, which may be an unlisted bow shock.

**Skeptic:** not checked yet

**Numbers:** G=9.43, listed type O8/9(Ib), DR4 Teff about 30,500 K, parallax 0.183+-0.015 mas, LSR tangential speed about 39 km/s at PA 131. W4 emission about 53 arcsec across, peak about 19 arcsec from the star at PA about 145; best blind template at PA 165 (34 deg from the motion). DR4 orbit: P=904+-18 d, e=0.63+-0.13, a0=0.214+-0.032 mas, but significance is only 6.7 and goodness of fit is a poor 9.5.

**Evidence:** W4 score 5.3, in the only score range where the scan favours the motion direction (7 aligned vs 1 opposite). By eye it is an extended blob, not a resolved arc.

**Null test:** At score >5 the scan gives 7 aligned vs 1 opposite, but this object misses the 30 deg cut by 4 deg and two of the 7 are already known.

**Boring explanation:** A faint unrelated dust cloud or a blended 22 um source close to the star. W3 shows no matching arc, and the W4 signal is only about 1 image count at peak.

**Already listed:** Star listed in the ALS/Reed and Tycho-2 spectral catalogues and as an official DR4 orbit. No entry within 150 arcsec in the bow-shock, runaway or WISE H II catalogues I loaded, nor in the skydex scan.

**Failed checks:** The Peri 2015 main candidate table could not be read in the position list; SIMBAD offline; the full VizieR search timed out before reaching this star; no literature search by name; NED and X-ray not checked.

P(real) 0.35, P(unreported) 0.7

## What finished hunters searched

- Euclid DR1 wide survey. I streamed the public ECLIPSE score table (Zenodo 19654904): all 67,609,627 cutouts, of which 30,553 were seen by experts. - Cut: 299,438 cutouts were flagged by the networks, seen by volunteers or in the random sample. Of these, 269,393 were never graded by an expert. - Ranking: a classifier trained on the expert grades (cross-validated AUC 0.89 for A+B) ordered the ungraded ones. I dropped anything within 15" of an ECLIPSE entry or within 10" of the Q1 list or lenscat, and kept about 5,700. - Images viewed: Euclid VIS+Y+H cutouts of 200 objects graded blind (140 candidates, 60 hidden controls), then 60 more from the channel 'networks >0.97 but Space Warps <0.01'. That channel holds 1,472 objects among the top 6,000. I viewed about 4% of it, plus those already in the blind set. - Images came from the public NASA S3 bucket, because the IRSA cutout service refused cutout requests.
  - Problems: - Main gap: the public link for the 2612.10219 catalogue (4,432 extra DR1 candidates, excluding only cutouts within 5 arcsec of ECLIPSE A/B) redirects to a login page. I did not create an account. A person with access should cross-match all leads against it before anyone calls them new. - My blind visual grading did not separate real lenses from ECLIPSE's rejected objects (28% of non-lens controls graded A, against 22% of candidates and 30% of true lenses). The leads therefore rest on arc geometry and colour, not on my grade, and the chance-alignment figures were computed after choosing the objects. - I ranked and graded from a partial stream (about two thirds of the final flagged rows). I re-ranked on the full table before viewing the wide-arc channel, but did not repeat the blind test. - No lens modelling was done and there are no spectra. All redshifts are photometric. - The IRSA cutout service refused cutout requests, IRSA TAP was slow, the VizieR cone search timed out and NED was intermittent. - The Q1 and deep fields were excluded from the ECLIPSE table and I did not search them. - One download exceeded the 300 MB folder limit briefly (345 MB); it is now about 150 MB.
- I returned no leads: nothing survived the null test.  **Why SDSS-V DR20.** Papers from 2025-2026 have already searched the nearby data for little-red-dot analogues: - DESI DR1: arXiv 2604.14551, 2605.14233, 2605.21574 - SDSS DR16 quasars: 2606.26098 - SDSS broad-line objects at z<0.35: 2608.05267 and 2606.04712 - VIPERS: 2609.10319 - Rubin DP2: 2612.29260  I found no paper that searched SDSS-V DR20 (released mid-2026), so I used that as the main data set. This rests on arXiv title/abstract searches plus the text of the papers I downloaded.  **Data.** - The DR20 quasar property catalogue: 243,257 rows, of which 69,234 have z<1. - The DR20 spectrum summary table: 8.66 million rows. From it I built a parent sample of 120,244 broad-line or catalogued-quasar entries at 0.02<z<1, one per catalogue ID, so some objects repeat.  **Cut.** - For z<0.57: broad H-alpha with rest EW>250 A, FWHM 800-7000 km/s, broad H-alpha/H-beta>4, weak [N II], no [Ne V], a red optical colour and a blue UV colour. - For z>0.57: an equivalent H-beta cut. - This left 2,322 spectra of about 2,106 objects. I downloaded 2,305 of them and measured UV and optical slopes, calcium/magnesium/sodium absorption, He I and paired Balmer absorption.  **Follow-up.** - 123 spectra passed the spectral V-shape cut, and 54 passed a separate blackbody-like cut. - I pulled Legacy Surveys photometry and sizes for 393 looser candidates (373 answered). - I looked at about 40 spectra and 13 image cutouts by eye.  **Coverage of published objects.** At least two published objects from 2605.14233, at z=0.448 and z=0.432, are in DR20. Both failed my cuts because their DR20 spectra are too faint or not red enough. The search is therefore incomplete for faint objects, and this null result does not limit how common such objects are.
  - Problems: **Data I could not use** - DESI DR2 is not public (HTTP 401), and I did not go further. DESI DR1 was not re-searched because three papers already cover it. - Euclid DR1 is on IRSA, but I got no usable data from it. Table uploads were rejected as invalid or the connection was reset, and position queries timed out or had not returned when I stopped them. The Euclid part of the topic (sharp sizes, near-infrared turnover) is therefore untested, not negative. - SkyServer was unreachable. NOIRLab mostly refused connections, so I took Legacy Surveys photometry from the viewer's catalogue page instead.  **"Already listed" checks** - These are incomplete for the three near misses. VizieR returned an empty result for the one position that answered, which I treat as a failed check because even Gaia was missing. The NED query in the shared claims() tool fails: it asks for a column "pretype" that NED does not have. A second attempt at VizieR and NED returned nothing.  **Limits of the search** - Broad-line objects classed as galaxies and absent from the DR20 quasar catalogue were counted in the parent sample, but their spectra were not examined. - Slopes come from single-epoch spectra, with an approximate reddening correction. - The run took well over the 25-minute budget.  **Suggested next step** - Once IRSA answers, match DR20 broad-line objects at z<1 to the Euclid DR1 wide catalogue. Select on VIS point-likeness, a DECam u-band excess and a Y-J-H turnover, which avoids the spectrograph calibration problem.  Files: /tmp/claude-0/s/546954267046/scratchpad/wow/h/reddot/ (notes.md, meas2.csv, bb.csv, CM.csv, abs.csv, sp/). I deleted the large summary extract sp1.npy to stay under the disk limit, so sel.py, sel2.py and fetch.py need it rebuilt with st2.py plus the de-duplication step.
- LoTSS DR3 source catalogue (public ASTRON TAP, 88% of the northern sky). I pulled 563,358 sources with deconvolved major axis >20" and flux >4 mJy, of which 439,031 lie at |b|>15 deg. From these, 141,757 lobe-like sources (elongated, >30", >10 mJy) gave 3,183 pairs 5.5'-20' apart that point at each other within 15 deg and have similar flux and size. I measured 20" DR3 images for the 1,780 pairs aligned within 11 deg. I looked by eye at about 180 pairs ranked by inward lobe tails and 108 with an on-axis central source (these sets overlap). About 50 were checked for hosts against DESI DR1, SDSS, Legacy DR8/DR9 photo-z, AllWISE, FIRST, VLASS and NVSS. Published lists compared by position: Oei+2023, Andernach & Brueggen 2025 (142-143 giants >3 Mpc), and the LoTSS-DR3 giant list arXiv 2611.13185 (Nov 2026, 2,332 of 2,333 rows parsed, none above 2.90 Mpc). RACS was used only for spot checks. There was no blind VLASS or RACS search, and no separate search for odd shapes.
  - Problems: Neither lead is a secure >3 Mpc object: the first depends on which of two blended galaxies is the host, and the second is about 2.1 Mpc. The method is only about 10% complete for known >3 Mpc giants, because it needs each lobe fitted as one elongated source, so finding few new ones does not mean few exist. The alignment and central-source statistics barely beat their null tests; the final choice was by eye and not blind. Services that failed or were unavailable: NOIRLab TAP (DESI and Legacy tables, replaced with VizieR and the Legacy viewer), NED, SIMBAD, VLASS image cutouts, the Mostert+2024 table, the full TGSS candidate table, and the all-catalogue VizieR cone. SDSS spectroscopy failed for a few fields. The Gaia DR4 id was not looked up for either host. The run took well over the 25-minute target.
- Two searches on real Gaia DR4 data. (A) Compact quads and triples: all 944,247 grav_lens_component rows with n_components 3-8, flag 0 and n_obs>=8 (368,993 fields). 156,895 fields had >=3 clean components. 43,933 passed the latitude (|b|>12), magnitude and brightness cuts. 1,800 also had HESIOD>0.6 and three components within 5.2". 44 were free of proper-motion/parallax stars, with loose colour and brightness cuts: 10 are known lenses (8 quads, 1 double, 1 triple) and 34 are not in the GraL list. I made image cutouts for all 34 (about 11 had no usable image) and none looks like a new quad. (B) Wide groups beyond the 6" radius of the official DR4 lens search: 3,314,178 qso_candidates with quasar probability >0.5, of which 1,790,519 have zscore>0.8 and z>0.6. These give 190,048 close pairs (about <100"), of which 18,482 share a redshift to 0.02(1+z). I checked astrometry for all 162 high-latitude same-redshift groups of 3+, and for 2,745 strict pairs. 79 groups still had >=3 star-free members within 130". Substitute: XP spectra could not be downloaded (server error), so I used Gaia's own spectral comparison table and QSOC redshifts. Known-lens list: Ducourant+ 2026 (364 systems).
  - Problems: Shared-tool faults worth fixing: (a) gaia(..., big=True) silently cuts results at 50,000 rows because it sends no MAXREC; adding MAXREC to the request fixed it (checked against a server count of 944,247). (b) Anonymous Gaia jobs are aborted after 60 s, and the tool reports this as an empty 'rejected the query' message; big joins must be split. (c) The VizieR mirror sometimes answers HTTP 200 with 'Error=The database is not currently reachable', which vizier_cone() turns into an empty result, i.e. a false 'not listed'; other hunters' novelty checks may be affected. Limits: cut A needs HESIOD>0.6, |b|>12 and three components with n_obs>=10, so it misses quads with only two detected images; its image check was by eye on small cutouts, with about 11 of 34 having no usable image. Cut B depends on QSOC redshifts, which are often wrong for faint quasars. The selection cuts were tuned by looking at known quads, so the recovery count is not an independent completeness figure. I did not run a separate scramble test for cut A. The run went over the 25-minute target.
- LoTSS DR3 144 MHz 6-arcsec public sky images (ASTRON HiPS tiles, reprocessed to about 3.2 arcsec per pixel). I ran my own ring matched filter (radii 14-72 arcsec, 6 and then 12 azimuth sectors, hollow-centre and dark-outside tests) blind on 4,945 randomly ordered cells. That is about 4,150 deg2 at |b|>12 deg, roughly a quarter of DR3. The filter returned 4,775 raw detections at q>1.2 and 2,112 at q>1.8. I looked at 369 stamps after the striping and brightness cuts, then checked about 20 in FITS plus optical images. The search targets what the published LoTSS DR3 ring search (arXiv 2602.18294: catalogue size >40 arcsec, total/peak >10) says it can miss, namely rings split into pieces by the source finder and small rings. EMU images were not used: I found no open EMU HiPS service and did not try CASDA image downloads, so LoTSS DR3 is the substitute. RACS-low and RACS-mid served as second datasets.
  - Problems: 1) Completeness is low. On the fields of the 18 published LoTSS rings, the final filter setting recovered 2 clearly (J1458+4534, J1633+1441); an earlier looser setting also matched J1150+2449. Bright rings are lost because the preview tiles saturate at 1.2 mJy/beam, and rings near cell edges are cut off. A non-detection here means little, and no upper limit on ring numbers should be drawn. 2) The filter score does not separate real from flipped images, so selection rests on my visual inspection, which is subjective and was not done blind. 3) The filter thresholds were adjusted while looking at the known rings. 4) About three quarters of LoTSS DR3 was not scanned. 5) RACS fluxes assume beams of 25 and 11 arcsec; RACS-mid came out brighter than RACS-low, so treat RACS as detections, not calibrated fluxes. 6) The J1705 redshift is photometric, and membership of the arcs in that cluster is assumed. 7) SIMBAD, the VLASS and FIRST images, and part of the NED and VizieR checks failed. 8) The run took over an hour, longer than the 25-minute target.
- Legacy Surveys DR10 (south), Data Lab tables ls_dr10.tractor joined to ls_dr10.apflux. 95 random sky chunks, about 760 deg2 nominal (some of it outside the footprint). SQL cut: non-stellar cores with r=16.5-19.3 and g-r=0.6-2, whose g surface brightness rises again outward between the 2-7 arcsec apertures. This gave 10,774 objects. Python cut: core at least 0.2 mag redder in g-r than the ring, ring g-r<0.75, core g-r>0.7, fracflux_g<1, and |b|>25 after the first ~1,100 objects. FITS cutouts were fetched for about 3,100 objects (3,233 profiles on disk, including early low-latitude ones) and scored in 12 azimuth sectors. 75 objects with contrast >0.05 over at least half the azimuth were looked at by eye; one was outstanding. Known lists compared by position (10 arcsec): JHMW ring atlas (1,735 objects, Nov 2026) and Zhang+2025 (about 8,050). Also searched by name only: COUGS-DESI polar-structure atlas. Euclid DR1 was not searched: the IRSA query on the wide catalogue ran about 35 minutes without returning.
  - Problems: p_real=0.93 is my estimate that the ring structure is real; that it is truly Hoag-type rather than a wound spiral or outer-ring galaxy is nearer 50%. The lead rests on one imaging survey and a photometric redshift. Data Lab was overloaded and accepted only short synchronous queries, so about 760 deg2 nominal was sampled, not the whole survey. IRSA was too slow for the Euclid DR1 cut; I stopped that job without a result. Some DR10 cutouts lack a band and show false colours. The run took about 55 minutes against the 25-minute aim. In tools.py, claims() asks NED for a column 'pretype' that does not exist (the real one is 'prefphytype'), so its NED check always fails; vizier_cone() also looked unreliable. I changed neither.
- 1) AllWISE W4 (22 um) cutouts, plus W3 where W4 showed something, for 1,668 DR4 systems, scored with a crescent template that did not know the motion direction. Sample: 81 X-ray binaries (Neumann+2023, matched to DR4), all 126 rows of the Gaia black-hole table, 909 hot stars with DR4 orbits and LSR tangential speed >25 km/s, and 552 blue vari_compact_companion stars. 2) About 2,800 published bow-shock/runaway entries (Kobulnicky 2016/2022, Peri 2015, Jayasinghe 2019, Bodensteiner 2018, Chick 2020, Carretero-Castrillo 2025, 15 skydex objects) matched by position to 22,543 DR4 orbit rows of hot stars, 6,222 compact-companion rows and the 126 black-hole candidates. 3) A list of 99 nearby energetic pulsars with measured motions was made and queued for the same scan; I did not examine its results, so pulsars are NOT covered. NULL TEST: the blind image scan is mostly noise. Crescents pointing within 30 deg of the motion vs within 30 deg of the opposite direction: 78 vs 76 at score >0.7, 21 vs 15 at >1.5, 10 vs 5 at >3, 7 vs 1 at >5 (the last group includes the known Vela X-1 and 4U 1907+09). Only the strongest hits mean anything. Leads 1 and 2 come from the catalogue match, not from this scan. Prior work: a public GitHub entry (macrogrants/skydex PR 1430, merged 14 Dec 2026) already ran DR4 OB runaways against W4, so I did not repeat ordinary OB runaways.
  - Problems: - Pulsars were not covered: the 99-object scan was queued but its results were never read. No Spitzer images were used; WISE only. - The general DR4 hot-star query failed for G<8 and for G=11-12, and an ordinary runaway sample from it was not scanned. - Some samples were cut before scanning: compact-companion stars redder than BP-RP 1.2 or fainter than G=15, and hot binaries slower than 25 km/s, were left out, so slow 'walkaway' binaries are missed. - W3 was only fetched when W4 scored above 0.7. The template score is crude and is fooled by point sources and Galactic dust. - Only five scan hits plus NSVS 5759590 were inspected by eye. - The alignment null test uses opposite and sideways directions, not a scrambled-sky or control-star sample. - SIMBAD was offline and the VizieR cone search timed out for leads 2 and 3. HEASARC needed VOTable output instead of the shared tool's CSV. - For lead 1, the text search covered 13 recent black-hole/binary papers, not every December 2026 paper, so someone may have noted the link elsewhere. The peculiar speed is relative to a smooth Galactic rotation model, not to the local gas. - Table proper motions in arXiv 2604.11988 appear to be in Galactic coordinates (I converted them; they then match DR3).
- Gaia DR4 only: 92,662 metal-poor giants with radial velocities (XP [M/H]<-1, |b|>15, G 11-16.3, parallax<0.3; 82,174 after masking LMC/SMC, globular clusters and the Sgr core). For each star I integrated its orbit at 3 trial distances and counted other stars sharing sky track, proper motion, RV and distance. This blindly recovered GD-1, ATLAS, C-19, LMS-1, Orphan, Indus and Omega Cen debris. Follow-up of the best new feature used 13,714 RV stars with no metallicity cut, 73,720 proper-motion-selected stars at G 13-17.8, and 91,368 stars at G 15-20.3 along the predicted track. Compared against 217 galstreams tracks, the Hunt et al. DR4 cluster table (Zenodo 25562149) and arXiv papers up to 24 Dec 2026.
  - Problems: Ran well over the 25 minute target. Of four sky chunks that failed at first, three and most of the fourth were re-downloaded in smaller pieces, but the blind search was started before the last pieces (healpix chunk 29 and part of 28) arrived, so about a thousand stars there were not searched. The search needs XP [M/H]<-1 and an RV, so very faint, metal-richer or low-latitude (|b|<15) streams were not covered. The Omega Cen mask was too small and dominates both real and shuffled score lists, so the raw seed counts understate the contrast; the feature-specific null tests are the meaningful ones. The orbit fit's individual parameter errors are strongly correlated because the starting point can slide along the track. Colour cuts for the faint stars were chosen by me to follow an old metal-poor population, not fitted. Stream length beyond RA 25-88 rests on sparse stars and the four catalogue fragments.
- Targeted search for symmetric emission centred on hot stars, not a blind sky search. STARS: 588 hot white dwarfs (Gentile Fusillo 2021, H-model Teff > 45,000 K, G < 18.5, Dec > -25) and 882 hot subdwarfs / O-type pre-white dwarfs (Culpan 2022). IMAGES: Northern Sky Narrowband Survey DR0.2 calibrated [O III] and H-alpha maps. 505 of 588 and 830 of 882 stars had usable [O III] images. SCORE: 8-sector disc-minus-annulus step at 8 radii. The white dwarfs were scanned at two scales (0.5-8 arcmin and 3-47 arcmin), the subdwarfs only at the small scale. It recovered 10 of 12 test positions chosen in advance as expected (A39, A21, A31, A33, A7, Sh2-176, EGB 6, WDHS1 and others), with no detection at TK 1 or PG 1034+001. FOLLOW-UP: public fibre spectra of unrelated targets around the stars, about 0.6-1 deg fields. DESI DR1 for PG0108+101, Fr 2-18, WPS 54, PG 0046+078, 1104547326608944384, 1342294485364832512 and 1884281768566348928; SDSS DR17 (800 spectra) for KUV 03459+0037. NOT DONE: no systematic search in WISE or GALEX (only a few cutouts viewed); no VPHAS, IPHAS or SHS search, so the southern sky and most dusty-plane stars are uncovered. My own Gaia DR4 selection of hot stars failed in the archive, so the published lists were used instead.
  - Problems: - HASH, the main planetary nebula database, was unreachable. It is the most likely place for any of these to be already listed, so check it first. - SIMBAD offline. The all-catalogue VizieR cones hung or broke. The shared claims() check was not run. - All leads are most likely interstellar gas lit by the star; none shows a ring or shell, and no expansion was measured. - The score thresholds were chosen after seeing the first results, and the leads were picked by eye from the images. The DESI and SDSS checks came afterwards and use separate data. PG 0046+078 was one of seven fields checked in DESI; two others showed nothing. - Per-fibre fluxes use point-source calibration, so do not convert them directly to surface brightness. - The image null shifts positions by 0.4 or 2.2 deg, so it can land on the same real nebula (it did once). - WISE, GALEX, southern H-alpha, nova shells and hidden supernova remnants in the topic were not searched. - SDSS: I started a 500-spectrum download through the web viewer, which reset connections and then answered 403. I stopped it and took 800 spectra from SDSS's public file server instead. - Working files: /tmp/claude-0/s/546954267046/scratchpad/wow/h/nebula/ (notes.md is there; the image cutout cache was deleted to save space and can be re-fetched with the scripts).
- 1) JPL SBDB: all 651 asteroids that carry a fitted A1, A2 or A3, ranked by size relative to the Yarkovsky or radiation-pressure limit and compared with the published dark-comet lists. 2) SBDB near-Earth asteroids with T_J<3.3 and arc >2500 d (1785 objects). Of these, 1281 have no JPL non-gravitational term, 30-350 observations and H>16. I refitted 340 of the 1281, in order of increasing T_J, before stopping. I used my own ASSIST/REBOUND orbit fitter (DE440 plus 16 asteroids) on raw MPC astrometry; another 64 attempts failed (service, parsing or timeout errors). 3) CADC SSOIS archive search for 2016 TA56, 2002 GJ8 and 2010 HY22. I inspected CFHT images for 2016 TA56 and Pan-STARRS warps for 2002 GJ8. Not used: Gaia DR4 sso_observation residuals. None of the leads turned up in a name/number search of gaiadr4.sso_source, and MPC astrometry was the substitute. I did not run a separate search for hyperbolic or interstellar-origin orbits.
  - Problems: Coverage: only 340 of 1281 eligible asteroids were refitted before I stopped, starting from the most comet-like T_J, so the batch is worth finishing. The interstellar-origin part of the topic was not searched, and Gaia DR4 residuals were not used. Method limits: no star-catalogue debiasing, approximate station weights, and formal errors about 2 times too small when errors are correlated within a night; the sigma values quoted under null_test allow for this. Novelty is the weakest point: the Farnocchia et al. 2026 Nature Astronomy paper (doi 10.1038/s41550-026-02913-7) and the ESA NEOCC Yarkovsky list could not be read. Check both before calling 2016 TA56 or 2010 LU108 unreported. 2016 TA56 and 2010 LU108 were picked from JPL's own fitted values, so the push is JPL's measurement; what may be new is recognising them as dark-comet candidates. Only 2002 GJ8 came from my own fits. CFHT photometry of 2016 TA56 in 2007 was too rough (trailing, a blended star) to say whether it was unusually bright. Side effects: I pip-installed rebound and assist into the shared Python environment. My work folder is 199 MB.
- Euclid DR1 MER wide-survey catalogue, read column by column from the public S3 parquet copy (IRSA TAP was failing): 888,152,165 catalogue rows in all 768 partitions, so the whole wide survey.  Cuts: - Detected in VIS, NISP stack S/N > 4, ellipticity > 0.84, semi-major axis 0.9-6 arcsec, VIS mag 20-25.5: 306,635 objects, mostly diffraction spikes of bright stars. - Spike removal (parallel neighbours within 150 arcsec, plus the spike angles common within 0.6 deg): 9,507 left. - Narrow and faint: 5,275 objects, for which I cut out the 0.1 arcsec/pixel VIS mosaic; 5,219 could be measured for brightness profile, straightness, width and a source at the tip. - Flat profile (ends more than half as bright as the middle), bounded and narrow: 814.  I looked at about 400 of these by eye (the 240 flattest, 110 of the longest, all 29 with a bright source at the tip, all 32 blue ones). About 20 were checked in Y and H, a few in g, r, i and J as well.  Recall test on 40 synthetic streaks (8 arcsec long, uniform, about 0.12 arcsec sigma) put into real cutouts: 74% recovered at 2 sigma per pixel, all at 4 and 8 sigma. That tests only the image step, not the catalogue cuts or spike removal, which also loses real objects whose angle matches a spike.  RBH-1, the published runaway black hole candidate, is about 21 deg from the nearest selected source, so it could not be used as a check.
  - Problems: - About 400 of the 814 flat streaks were not looked at by eye; they are the less flat ones (roughly 0.50-0.58) without a bright source at the tip. - Spike removal discards real streaks whose angle matches the local spike angles. I did not measure that loss. - A streak split into several catalogue pieces, or merged with its host, would be missed. The lead itself was split in two. - Streaks fainter than NISP S/N 4 were dropped to get rid of asteroids, so very blue faint wakes are lost. - The lead's size in kpc depends on a rough photo-z; there is no spectroscopic redshift. - Legacy Surveys images were used only for the lead, through DES mosaics inside Euclid DR1 and one viewer cutout. I ran no separate Legacy Surveys search. - IRSA TAP, Data Lab and the VizieR all-catalogue cone were unreliable throughout, so the novelty check is incomplete. - The run took a little longer than the 25-minute target.
- The two systems announced on 21 Dec (arXiv 2612.35461) were checked first. Hercules II: Gaia DR4 score 3.6 at its published position; Legacy Surveys filter only +2.4 sigma within 2 arcmin (9 of 300 control apertures as high). Pegasus VIII: Gaia score 8.6; Legacy Surveys +3.3 sigma at the published distance modulus 18.8.  New search: RR Lyrae stars as seeds. That paper used XP red giants as seeds; I did not find a published DR4 search that starts from RR Lyrae. - Pulled 154,829 DR4 RR Lyrae with mean G > 17.2; 35,609 passed quality, latitude, extinction and Magellanic Cloud cuts. - 13,488 seeds were searched: distance modulus > 17.6 (beyond about 33 kpc) and more than about 0.35 deg from known systems in the Local Volume Database. - Around each seed, counted Gaia DR4 stars (G < 20.8) that share its proper motion and lie on an old metal-poor sequence at its distance, within 2, 4 and 8 arcmin, against a 9-15 arcmin ring. Score = -log10 of the Poisson probability, best of the three radii. - Also counted RR Lyrae pairs with matching distance and motion among 32,404 field stars. There was no overall excess at small separations.  Sensitivity: at the catalogued positions and motions of known Milky Way satellites, 24 of 36 scored above 5 (e.g. Bootes II 26, Hydra II 17, Segue 2 12). This was not a blind test. In the blind run Pegasus VIII came out as the top real hit (score 7.6) from its own RR Lyrae star, DR4 1887914447608390784. It was absent from the exclusion list, and Legacy Surveys gave +6.1 sigma within 2 arcmin there.  Null test (same seeds shifted 0.8 deg in declination), real vs null out of 13,488 each: score > 4: 36 vs 38; > 5: 7 vs 10; > 6: 3 vs 3; > 7: 1 vs 1. The real list is indistinguishable from chance apart from Pegasus VIII, so there are no leads.
  - Problems: - The Legacy Surveys check is incomplete. The Astro Data Lab service was slow and often refused connections. Of the 51 real seeds shortlisted by score, 21 (including Pegasus VIII) got a result, 5 had no usable Legacy Surveys data, and the rest were not finished. Those unfinished seeds are unchecked in imaging, but their Gaia scores are no higher than the null's. - DELVE and DES catalogues were not queried separately; Legacy Surveys DR10 was the only deep photometry used. - The search can only find systems that contain an RR Lyrae star in the DR4 table. It would miss ones like Hercules II, which has none. - Seeds within about 0.35 deg of known objects were excluded, so a new system next to a known one would be missed. - A few dozen seeds at most, in crowded fields, were lost to the Gaia archive's anonymous 50,000-row and 60-second limits. - Thresholds, the star-sequence shape and the Legacy Surveys filter are approximate, hand-set ridges, not fitted isochrones. - The three new candidates in arXiv 2612.17300 were not tested individually, and the CCATS cluster catalogue (arXiv 2612.39517, Zenodo) was read about but not cross-matched, because no lead needed it. - The run took well over the 25-minute target, mostly waiting on archives. - Working files: /tmp/claude-0/s/546954267046/scratchpad/wow/h/dwarfgal/ (notes.md, s.py, run.py, top.py, ls.py, rrl_clean.csv, pairs.csv, out/).
- MPCORB of 2026-12-24 (1,603,985 orbits). I kept 1,327,543 with 3+ oppositions, the common epoch, a = 1.6-5.5 au and e < 0.6. The cut was a 5-D near-identity search in a, e, i, node and longitude of perihelion, since pairs younger than 20 kyr should still have aligned angles. It gave 185 pairs with distance D < 0.5, of which 73 already appear in the lists I checked. After removing likely duplicate designations (same mean anomaly, similar H), I took JPL orbits for 37 pairs with D < 0.13 and integrated them back 30 kyr (DE440 and ASSIST to the common epoch, then WHFast with the Sun and planets; Mercury merged into the Sun, no massive asteroids or relativity in the long run). Thirteen pairs, 11 of them candidates and 2 controls, were rerun with JPL covariance clones and Yarkovsky drift, and 2 of the leads plus 1 near miss got a close-encounter run. The Gaia DR4 table list I looked at showed no proper-element table, so osculating MPC/JPL elements were used instead.
  - Problems: - Kyrylenko 2024 (A&A 689, A291) returned a bot check. I had sent a browser-like user agent on that request; after the block I did not try another route and relied on Johnston's list, which has 40 rows tagged to that paper, matching its stated 40 new pairs. - The Kuznetsov group paper (CAOSP 51, 226) failed to download, and Wang & Xu 2025 and the 2026 ApJ near-Earth pair paper were not read in full. A pair in a conference abstract, thesis or MPML post could have been missed. - claims() was not run on any lead, so VizieR was not checked. - The convergence test alone has a 1.4-2.7% luck rate per pair. The pairings are much firmer than the individual ages. - The < 0.05 m/s convergence cut and the choice of leads were made after seeing the nominal results. - The long integrations omit massive asteroids and relativity and merge Mercury into the Sun. Yarkovsky drift was a uniform guess scaled by size, with sizes from an assumed albedo of 0.2. - Pair 164489 - 2026 RA137 was skipped because JPL gives no covariance for the secondary. - The planet and asteroid ephemeris files were read from another agent's folder (darkcomet/eph) and not changed.
- (1) Main search: Euclid DR1 crossed with CatWISE2020. I queried CatWISE sources with W1-W2>1.9 (or no W1), 12<W2<17 and S/N>8 in 43 of 137 planned cones. That covers 7,953 of 10,925 Euclid tiles (73%) and gave 27,892 red sources. These were matched to 58,203 Euclid DR1 sources with methane-like colours (J-H about -0.5, Y-J about +0.4, very faint in VIS), requiring the Euclid position to be consistent with the CatWISE motion carried forward 9.6 yr. Motion itself was not required, so this goes fainter (W2 16.5-17) than the SPHEREx blind search (arXiv 2611.37777, W2<16.5, |b|>10). Result: 95 matches. It recovered known T5-T9 dwarfs and the known Y0 WISEA J0302-5817. (2) Galactic plane, |b|<12, 25 of 72 longitude slices of 5 deg: about 85,000 red CatWISE rows with formal motion. Only 78 clean outer-plane sources (l=120-170) were left; most sit in nebulous regions or have an optical star within a few arcsec. The inner plane (l<80) is dominated by blends. SPHEREx spectra were not extracted for any candidate. Euclid Y/J/H photometry was used instead.
  - Problems: - IRSA was slow and dropped connections. The Euclid-CatWISE search covers 73% of DR1 tiles. The plane search covers 25 of 72 slices, with l=80-120 and 170-360 not done. The Spitzer GLIMPSE360 comparison was started and abandoned. - The IRSA multi-position upload never returned, NOIRLab rejected queries with a database error, and full VizieR cone searches timed out, so literature checks relied on downloaded tables plus 7 named VizieR tables. - SIMBAD was not checked. - SPHEREx spectra, which would settle the brightest lead, were not extracted. - J-W2 uses the broad Euclid J band with an approximate AB-to-Vega shift (0.92 mag). It runs redder than the usual ground-based J-W2, so compare it only with the calibrators quoted here. - Temperatures and distances are rough inferences from colour, not measurements. - The colour and position cuts were tightened after seeing the first results, using known dwarfs as a guide. The shifted-position null used the final cuts. - The run took well over the 25-minute target. - The first lead's plain-language line should read simply "about 25-30 pc away".
- All 100,648 objects with a Gaia DR4 mean reflectance spectrum (gaiadr4.sso_reflectance_spectrum joined to sso_source), merged with JPL orbits, albedos and older spectral types, and with AstDyS proper elements (98% of the sample matched). Each spectrum was fitted to class templates built from DR4 itself (S, C, X, D, V, A, L, K, B, R and the very red Justitia type). I then looked for misfits near Earth (161 numbered near-Earth objects plus unnumbered ones), in the Hungarias and Mars-crossers, inner belt, Cybeles, Hildas and Trojans. Selected cases were compared with DR3 spectra. For the one lead I also used SDSS colours (Sergeyev+2021) for 664 asteroids. The corrected DR4 spectra of Mahlke+ (arXiv 2612.11155) are not public yet, so I used the published, slightly too red ones and compared asteroids only with each other.
  - Problems: The published DR4 spectra are known to be too red beyond 850 nm; I handled this only by comparing asteroids with each other, and did not apply the correction. The probability 0.7 is for the group being a genuine old family linked to Barbara or a common parent; that the colour concentration itself exists I would put at about 0.97. Near-Earth coverage is small: 161 numbered objects, many with fewer than 8 observations. Metal-rich asteroids cannot be told apart from other X-types with these spectra, so that part of the topic was not tested. SDSS thresholds were hand-picked: of four settings tried, the objects without DR4 spectra gave p=0.03 to 0.17, and the full sample p=2e-7 to 9e-4. I ran past the 25-minute budget. Large intermediate files were deleted to stay under the size limit, so an.py, sel.py, sel2.py and fam.py need the downloads repeated (dl.py, sb.py, pe.py and the AstDyS file all_tro.syn); tests.py still runs from m6.pkl, while vs.py and plot.py also need m4.pkl from sel2.py.
- Gaia DR4 qso_candidates joined to gaia_source for G<18.7: 71,894 objects from the first 12 of 48 sky slices (about a quarter of the sky). Later slices were rejected or timed out. - Jitter cut (excess noise >0.25 mas, RUWE >1.08, variability >0.06 mag, few double peaks, no significant motion or parallax): 965 quasars, of which 653 were not dominated by a low-redshift host. I ranked these and looked at Legacy Survey images of the top 112; roughly 15% had no usable image. - All 3,775 DR4 variability-induced movers (nss_vim_fl) crossed with quasar candidates gave 17 matches. All have stellar parallaxes, stellar motions or star-type variability classes. All 1,567 accelerating sources that are also quasar candidates left none with quasar class and near-zero parallax and motion. - Own test on DR4 epoch astrometry plus epoch photometry for 10 quasars, fitting the shift of the light centre against 1/flux. The planned run on hundreds was not possible because the archive took about 30-50 s per source per product. - Euclid images were not used.
  - Problems: - Only about a quarter of the sky was selected, because later Gaia archive slices were aborted or timed out. The selection script can be resumed. - The planned test (does the light centre move with brightness?) ran on only 10 sources because epoch downloads were very slow, so it says nothing about how common such objects are. The g_mag column in EPOCH_ASTROMETRY is constant, so EPOCH_PHOTOMETRY has to be fetched as well. - The lead was found by eye among 112 images, not by the jitter statistic; its own jitter was not tested against its flux. - The redshift of nucleus B is unresolved, and that decides whether this is a dual quasar or a chance pair. My p_real of 0.5 is for a true dual in one galaxy; I put about 0.93 on B being a real, separate AGN. - NOIRLab was down, and several other services dropped connections. I installed GaiaXPy 3.0 in a private environment in my work folder to calibrate the DR4 spectra. I added working and suggested DR4 product names (MEAN_SPECTRUM_XP works) to the shared epoch_names.txt; the others in that line are untested.
- Gaia DR4 sso_observation, the full public bulk table (80 files, about 60.5 million CCD rows). I collapsed it to 8.28 million transits; 7.15 million of these have G magnitudes, covering up to 434,238 asteroids. DR4's 314 comets served as a positive control where they had photometry.  THREE CUTS (A) Brightness outliers, corrected for distance and phase angle. I tested 647,983 apparitions (>=4 transits, >=6 elsewhere) and 1.75 million short visits. (B) Light spread beyond a point source, measured as BP+RP flux in the wide window against the G profile-fit flux. This used 1.80 million asteroid transits, grouped into 222,104 apparitions of >=3 transits. It works as a coma detector: known comets have a median excess of 0.85 mag (237P 1.43, 64P 1.71, 77P 2.13) against 0.00 for asteroids, and 53 of 74 comet groups pass. It is weak for faint activity: Gault, active in early 2019, showed only 0.0-0.27 mag per transit and would be missed. (C) A per-object comparison of near-perihelion and near-aphelion excess, for 29,363 asteroids.  INDEPENDENT CHECKS - Minor Planet Center photometry for 169 brightness candidates and 150 random controls, plus 20 short-visit outliers. - Pan-STARRS single exposures for the two best coma candidates.  NULL TESTS - (A) Bright apparitions (>0.5 mag after a phase-slope allowance) are no commoner near perihelion: 31 of 120,386 (2.6 per 10,000) against 45 of 92,946 near aphelion (4.8 per 10,000). Known comet-like brightening would do the opposite. - (A) In the Minor Planet Center data the candidates were indeed brighter at the Gaia epoch (median +0.13 mag, controls -0.01). Once I required the same brightness at the same place in the orbit, which is what a tilted, elongated body gives, the median leftover fell to -0.01 mag (controls -0.01). Only 3 of 185 candidates kept more than 0.3 mag, each resting on 1-2 nights. - (B) After removing time trends and bad 6-hour windows, strong excess groups number 24 near perihelion and 22 near aphelion. - (C) Four objects exceed z=5 near perihelion against one in the swapped (aphelion) version; the highest are 6.9 and 5.8.
  - Problems: - The DR4 phase_angle column is in radians, although the documentation says degrees. Other users of this table should know. - Archival images were barely tested. The NOIRLab archive reset every connection and its image search timed out on one query and returned nothing for another, so no DECam frames were examined. ZTF images at IRSA were not reachable (connection dropped) and I did not search Legacy Surveys images. Only Pan-STARRS was used, for two objects. - My Minor Planet Center comparison used simple unperturbed orbits. That is adequate for most main-belt objects but wrong for Jupiter-crossing or close-approach objects (2004 BT1, 2011 YA), so results for other objects on such orbits are less reliable. - The query for Gaia stars near every flagged transit was too slow and was stopped. Contamination by background stars was handled only through Galactic latitude and by eye, plus two direct checks. - Single-transit flares and activity adding less than about 0.3 mag would be missed. Gaia's faint limit (G about 20.7) also means faint asteroids are seen only when bright, which adds false outliers. - The 1,957 unidentified DR4 moving objects were not searched for activity. About 5,400 asteroids did not match the JPL orbit table and were left out of the perihelion tests. - Cuts B and C were devised after cut A failed, and thresholds were chosen while looking at the data. - Literature: I made four web searches, including one for recent active-asteroid papers. They found activity on (6993) 1995 BJ4 (arXiv 2610.31910) and a paper on P/2026 N2 (arXiv 2610.22354). I did not run the shared claims() check, because nothing survived to need it. - Working folder peaked at 1.1 GB, over the 300 MB limit, before I cleaned it to 123 MB. The intermediate transit tables were deleted; the scripts in /tmp/claude-0/s/546954267046/scratchpad/wow/h/activeast/ can rebuild them. Notes are in /tmp/claude-0/s/546954267046/scratchpad/wow/h/activeast/notes.md. The run also went over the 25-minute target.
- Gaia DR3 x AllWISE, joined inside the Gaia archive. DR3 was used because I used no DR4-AllWISE match table; the 13 best stars were then mapped to DR4. Cuts: parallax over error >20, MG>2.5, W1-W3>0.7, W3 error <0.12; for distance 100-400 pc also G<14.7 and |b|>6, and within 100 pc G<15.5. This gave 4,019 red matches. I did not count the parent sample of stars that were tested (my rough guess is a few million). Clean WISE flags, a main-sequence cut and removal of star-forming regions and the LMC left 104 stars. Of these, about 60 had NEOWISE light curves built and 75 had their W3 centroid measured. About 20 were searched for by Gaia id or WISE name in Zenodo (metadata and some downloaded files), GitHub (web search plus three cloned repositories) or the web; two were also checked in individual VizieR tables. The search recovered known extreme debris discs (TYC 4209-1322-1, TYC 5940-1510-1, TYC 8830-410-1, J1044-4516, J2043+1043), so the cut works.
  - Problems: Neither returned lead is shown to be old, so they only partly meet the topic; the clearly old cases I checked were already claimed or rejected. This topic is very crowded this month: most of the best stars were posted on Zenodo or GitHub in December 2026, so treat 'unreported' with caution. SIMBAD was offline, and NED did not answer for the one lead I tried. IRSA TAP timed out and Gator dropped connections; my planned count of background 12 um sources gave unusable output, so the null test rests on the W3 centroid spread instead. The CfA VizieR all-catalogue cone prints large catalogues whether or not they contain the star, so I checked rows in individual tables. Photospheres came from approximate K-dwarf and G-dwarf colours, not model fits, so dust temperatures and luminosities are rough. Dust variability was compared with 23 control stars only.
