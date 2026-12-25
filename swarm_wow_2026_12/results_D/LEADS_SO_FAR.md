# Group D: leads so far (interim)

8 of 18 hunters finished, 0 leads checked by a skeptic. Every object is an **unconfirmed candidate**; probabilities are the hunters' own guesses. RESULTS_D.md will replace this.

## WISEA J003015.70-222423.0 (LS DR10 ls_id 10995330203000033)
RA 7.565438, Dec -22.406419

A small, round, red galaxy sits in the middle of a faint, bluer, complete ring about 50-55 kpc across, separated from it by a dark gap, with a faint plume of light trailing off to the south-east; it resembles Hoag's Object but is fainter and more distant.

**Skeptic:** not checked yet

**Numbers:** Core r=19.28, g=20.58, z=18.49, Sersic n=6 (at the fit limit), shape_r=0.62 arcsec, inner g-r=1.45. DR10 photo-z 0.216 +/- 0.010 (95% range 0.196-0.233); no spectroscopic redshift. Ring peaks at radius 7-8 arcsec, about 27 kpc at 3.6 kpc/arcsec. Ring surface brightness in g: 25.74 mag/arcsec2 at 7-8 arcsec against 26.74 in the gap at 4-5 arcsec, so 1.0 mag brighter; in r 25.14-25.28 against 25.69. Ring g-r = 0.5-0.7. Formal S/N per 1-arcsec annulus is about 24-28 in g and 29-30 in r (pixel noise only; correlated noise and sky-level errors not included). All 12 of 12 azimuth sectors are detected in g from 5 to 9 arcsec. Fainter light continues to about 14-15 arcsec (about 50 kpc), mostly the SE plume. Possible companion 18.2 arcsec to the NE (about 65 kpc projected): r=19.86, photo-z 0.210 (0.175-0.250).

**Evidence:** (1) Ring and gap are visible by eye in the g and r images separately and measured in g, r and i. (2) It was the only one of 3,233 scored profiles with contrast >0.12 and full azimuth coverage (>=95%). (3) The core is extended, so this is not a star with a halo: 37% of its 3-arcsec flux falls within 0.6 arcsec against 61% for a nearby star, and Gaia DR4 gives G=21.28, about 2 mag fainter than the total r. (4) AllWISE W1-W2 is about 0.2, normal for a galaxy without a strong AGN. (5) GALEX has a marginal NUV source (21.27 +/- 0.42, artifact flag set) about 4 arcsec south, possibly young stars in the ring; weak evidence only.

**Null test:** Scrambled-sector test: 20,000 fake objects, each built from 12 azimuth sectors taken from different real cutouts. At contrast >0.12 and azimuth coverage >=0.95: 1 real of 3,233 (this object) against 0 of 20,000 scrambled. At the looser coverage >=0.5 the cut is not clean: 72 of 3,233 real (2.2%) against 476 of 20,000 scrambled (2.4%), and by eye nearly all of those are neighbouring stars or galaxies. The significance rests on the complete ring plus the image, not on the loose cut. These thresholds were tabulated after the object had been found.

**Boring explanation:** Most likely alternative: a giant low-surface-brightness spiral or an outer-ring (R)SA0 galaxy whose tightly wound arm looks like a closed ring; the brighter western edge and the SE plume could be one arm. That would be less rare but still unusual at this size. Against it: no bar or inner disc is seen and the gap goes nearly all the way round. Other options are a tidally accreted or collision ring linked to the NE companion, or a wrong photo-z, which would change the physical size. A lensed ring is unlikely: it is broad, diffuse and 7-8 arcsec in radius around a single modest galaxy.

**Already listed:** Listed only as an anonymous source: AllWISE/NED (WISEA J003015.70-222423.0, no type, no redshift), Legacy Surveys DR10, Gaia DR4 source table. Not within 10 arcsec of any entry in the JHMW atlas or Zhang+2025 (whose sample is r<17.5). No matching name found in the COUGS-DESI atlas text. Not among the names I read in the Yang & Li 2026 table of 30 Hoag-type galaxies, but I read only part of that table. Abraham+2025 used SDSS images; I assumed this position is outside SDSS and did not check. An arXiv listing of the 40 newest ring-galaxy abstracts (to 2026-12-18) and two web searches by name showed nothing on it.

**Failed checks:** VizieR all-catalogue cone gave unreliable output (empty at 6 arcsec although AllWISE and GALEX rows exist), so treat as not done. SIMBAD offline. Pan-STARRS cutout failed, so there is no second imaging survey confirming the ring. COUGS table not on the CfA mirror (atlas names only). Galaxy Zoo and strong-lens candidate lists not checked. Gaia DR4 result tables and parallax error not checked. Euclid DR1 coverage of this position not checked.

P(real) 0.93, P(unreported) 0.8

## J1705+1721 broken radio ring (three arcs)
RA 256.431, Dec 17.365

Three glowing radio arcs lie on one circle about 2 arcminutes across with nothing detected inside, apparently in a distant galaxy cluster; if they belong to it, the circle is about 2.5 million light-years wide.

**Skeptic:** not checked yet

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

**Skeptic:** not checked yet

**Numbers:** Followed from about RA 25, Dec -74 to RA 88, Dec -70.5; the track is still visible to the edge of my data, and four catalogue fragments on the same orbit span RA 0-93. The single orbit fitted to 8 RV stars gives chi2 = 23 for 26 degrees of freedom. Reference star (G=12.9): RA 63.060, Dec -73.964, pm (7.14, 1.02) mas/yr, RV 125.2+-0.5 km/s. RV rises from 111 km/s (RA 42) to 165 km/s (RA 88). Fitted distance 10.3+-0.8 kpc. Rms width of the RV stars 0.22 deg (about 40 pc). Pericentre 9.7 kpc, apocentre 13.3 kpc in a static Milky Way potential without the LMC. Angular momentum (kpc km/s) = (-1696, 1647, -578) with star-to-star scatter (23, 21, 42), against (-1530, 2368, -987) with scatter (137, 157, 73) for Indus stars in the same region. XP [M/H] of the 8 stars is -0.7 to -1.4; RVS [M/H] of the two brightest is -1.45 (-1.75 to -1.13) and -0.81 (-1.07 to -0.35). RV stars, DR4 ids: 4640317408590535424, 4641036008159041920, 4629358193944150144, 4653355932868798592, 4652627162819320832, 4651313413932750592, 4657085304569528192, 4657308367947707264.

**Evidence:** (1) Nine DR4 RV stars share proper motion and velocity in a region offset from Indus; 8 of them lie within about 0.45 deg of one orbit over roughly 14 deg, while 14 Indus stars in the same region miss that orbit by 5-12 deg. (2) The orbit was fixed from RV giants with G<16.1, then tested on fainter stars with no RV. Counts within 0.5 deg of the predicted track, against the count expected from offset proper motions: 118 vs about 6.5 at G 19-20.2, 17 vs about 3 at G 18-19, 11 vs about 0.7 at G 16-18. (3) The excess runs along the whole track and its colour-magnitude diagram shows a subgiant branch and main-sequence turnoff at the fitted distance. (4) An independent DR4 clustering catalogue has four low-significance groups on this orbit with matching proper motions.

**Null test:** Whole pipeline on a catalogue with velocities shuffled among neighbours in position: 128 seeds with score >3, against 236 in the real data; most of the shuffled finds are leftover Omega Cen stars, plus at least one Sgr group (I listed the top 12 of 19 groups). For this feature: 124 windows displaced in proper motion and/or RV, same sky area, gave a mean of 0.10 and a maximum of 2 stars, against 9 observed. For the faint stars: 157 candidates within 0.5 deg of the track against 20-34 per equal-area strip at 1.5-3.5 deg, so roughly 130 excess stars.

**Boring explanation:** It is a piece of the known Indus stream: the published Indus spur, or debris stripped from the same dwarf galaxy. This is quite possible as an origin. Against it being just the edge of Indus: the angular momentum differs clearly, the track is much narrower, and few stars lie between the two. Distances for the angular-momentum comparison came from a smooth assumed distance trend for Indus, so that offset needs a proper joint fit. LMC contamination is not a good explanation, because LMC stars differ by about 5 mas/yr in proper motion and roughly 100 km/s in RV.

**Already listed:** Partly. Yang et al. (arXiv 2603.09305, MNRAS 547 stag488) mark a small overdensity below Indus with five STREAMFINDER stars, call it a possible spur, give no RVs for it, and mask the LMC where this track continues; my track passes through the same area of their residual map. Hunt et al. (arXiv 2612.39517) list CCATS_3234 (87.4, -70.6), CCATS_3209 (92.6, -69.6), CCATS_3686 (18.7, -74.4) and CCATS_3827 (0.1, -70.4) as separate low-significance groups flagged as LMC/SMC and not as Galactic. None of the 217 galstreams tracks matches within 2 deg with similar proper motion. I found no paper presenting it as one stream, nor any with its velocities or orbit. Beas, Wayfinding, Achelous and Sita do not match its position and motion.

**Failed checks:** VizieR (CfA mirror) timed out or returned errors, so the STREAMFINDER 2024 member table could not be read and I could not check whether its five spur stars are the same stars. SIMBAD offline. Via Machinae 2026 candidates have no coordinates in the page text I read, so not compared. The Euclid DR1 stream positions were not compared. No non-Gaia photometry or spectroscopy was checked. LMC gravity was not included in the orbit.

P(real) 0.98, P(unreported) 0.55

## J0114+0825 (radio core ILT J011446.9+082517)
RA 18.69544, Dec 8.42146

A distant galaxy firing two opposite jets that end in bright radio clouds spanning roughly 3 million parsecs (about 10 million light years), which would put it among the largest known galaxy-powered structures.

**Skeptic:** not checked yet

**Numbers:** Outer 3-sigma extent 417" (6.95'); peak-to-peak lobe separation 372"; arms 176" and 196"; bend 3.4 deg. 144 MHz flux (LoTSS DR3): lobes 212.3+/-3.0 and 148.0+/-2.2 mJy (a further 78 mJy component is fitted in the east lobe), core 6.25+/-0.39 mJy. NVSS 1.4 GHz lobes 17.9+/-1.1 and 13.3+/-1.0 mJy. Host redshift is not settled: photo-z 0.76+/-0.10 (LS DR9) or 0.66+/-0.11 (DR8, flagged unclean) for the galaxy 0.3" from the radio core; DESI DR1 z=1.0214 (ZWARN=0 but delta-chi2 only 11.4) for a blended neighbour 1.7" away. Projected size from the outer extent: 2.98 Mpc (z=0.655), 3.16 Mpc (z=0.755), 3.45 Mpc (z=1.021). From lobe peaks only: 2.8 Mpc at z=0.755 and 3.08 Mpc at z=1.021. Planck18 cosmology.

**Evidence:** Classic edge-brightened double: both lobes have tails pointing back to a compact radio source near the midpoint, which coincides with a red galaxy (AllWISE J011446.92+082516.8, W1=16.24). Both lobes are detected independently in NVSS, TGSS and RACS-low.

**Null test:** Shuffling the position angles gave 2906, 2981 and 2939 aligned pairs against 3183 real ones, so alignment alone proves little. Requiring tails on both lobes: 65 pairs with strong inward tails against 38 with outward tails. This object scores 6.1 on a cut of 1.0 and was one of a few dozen that looked like obvious doubles by eye. I ran no blind by-eye null. The same search recovered 10 of the 100 known >3 Mpc giants north of the equator, so it is only about 10% complete.

**Boring explanation:** It is an ordinary giant slightly under 3 Mpc: at the photo-z of 0.66, or measuring between lobe peaks, it falls below 3 Mpc. A second compact radio source (FIRST 1.21 mJy, VLASS 0.83+/-0.23 mJy, at 18.71246 +8.40798, near the east lobe) could be the true core instead. The central source is not in FIRST or VLASS, so it has a steep spectrum, which is unusual for a core. The alternative has no catalogued optical counterpart within about 5"; its redshift, and so the size, would then be unknown, and the arms would be lopsided (about 100" and 273").

**Already listed:** Not in Oei+2023, Andernach & Brueggen 2025, the LoTSS-DR3 giant list (2611.13185), or the VizieR versions of Proctor 2016, Kuzmicz 2018 and 2021, SAGAN I and SAGAN III. A web search on the name found nothing. The lobes are separate rows in NVSS, TGSS and LoTSS DR3. The position has no LoTSS DR2 sources, so DR2-based lists should not cover it. Andernach's private compilation (over 12,000 giants) may include it.

**Failed checks:** NED did not answer. SIMBAD is offline. The all-catalogue VizieR cone returned nothing even though DESI and other catalogues do have entries there, so I count it as failed. The full table of the TGSS giant-candidate paper (arXiv 2608.08410, 5,595 candidates) was not accessible, and that is the most likely place for it to be listed. The VLASS image cutout failed, so only the VLASS catalogue was used. Zenodo was not checked.

P(real) 0.92, P(unreported) 0.65

## EUCL J031846.8-324940 (blue giant arc near a z~1.13 cluster)
RA 49.69486, Dec -32.82783

A long, thin blue streak curves around a massive red galaxy seen about 8 billion years in the past, most likely a much more distant galaxy stretched by gravity.

**Skeptic:** not checked yet

**Numbers:** Main arc piece 6.9 arcsec long, with a fainter knot continuing it to the east. Circle fit: radius 5.4+-0.3 arcsec, centre (-0.7+-0.2, -0.8+-0.3) arcsec from the red galaxy in image x,y. Main arc piece VIS 22.10, H 21.52, VIS-H 0.58 (my photometry); red galaxy VIS-H about 2.6. Red galaxy Euclid photo-z 1.17 (70% range 1.02-1.19). Main arc piece photo-z 3.61 (3.47-3.72), but the eastern piece gets 0.43 (0.33-0.52). Rough isothermal velocity dispersion about 580 km/s if z_lens=1.15 and z_source=3.6 (hand estimate, not a lens model).

**Evidence:** The arc bends around the red galaxy, its fitted centre lies about 1 arcsec from that galaxy, and it is about 2 mag bluer in VIS-H. The WH24 catalogue has a cluster at photo-z 1.126 (richness 46) whose centre is 55 arcsec away, close to the galaxy's own photo-z. The ground-based Legacy Surveys image shows the red galaxy and a faint smudge at the arc position. ECLIPSE network ensemble score 0.999, volunteer score 2e-4, never shown to experts.

**Null test:** Blind grading failed as a general test: I gave an A to 31/140 candidates, 11/40 ECLIPSE non-lens (X) controls and 6/20 true grade-A controls, so my grade alone proves nothing. Separate geometry test: with 6 similar red galaxies in the 36 arcsec field, a random arc centre falls within 1.1 arcsec of one 1.8% of the time. That number was worked out after choosing the object, so it is only indicative.

**Boring explanation:** A disturbed or tidally stretched blue galaxy, or two blue galaxies in line, near the cluster. The streak has a kink at its east end and two bright knots, and the two pieces have conflicting photo-z values. The smooth curve centred on the red galaxy and the matching blue colour favour lensing.

**Already listed:** Not in ECLIPSE (nearest entry 826 arcsec), the Q1 list, lenscat, Zhang+2026 cluster lenses, or the Ma+ 23 Dec 2026 DR1 cluster-lens list (2612.39596). Ma+ did screen this cluster field, scored it 56 and marked it 'below_threshold', so it was looked at but not reported. Its scores are rows in the ECLIPSE cutout table: listed, not singled out.

**Failed checks:** The catalogue of 2612.10219 (4,432 further DR1 lens candidates) needs a login, so it was NOT checked; this is the main novelty risk. The full VizieR cone search timed out (two named catalogues worked). SIMBAD offline. The 'dark-source' DR1 search cited by Ma+ was not found. Two GitHub collections (euclid-oddities, euclid-dr1-cosmic-telescopes) were cut off at 30 MB and only partly searched.

P(real) 0.8, P(unreported) 0.5

## J1812+4409 (ILT J181213.89+440821.2, extended)
RA 273.00409, Dec 44.15224

A quasar whose old radio clouds stretch about 2 million parsecs, while its centre is bright at high radio frequencies, as if the engine recently switched back on; an earlier catalogue recorded only half of it.

**Skeptic:** not checked yet

**Numbers:** DESI DR1 z=0.33168+/-0.00007, type QSO, ZWARN=0, delta-chi2=105. Outer extent 428" (7.14') = 2.11 Mpc; peak-to-peak 403" = 1.98 Mpc; arms 199" and 204"; bend 0.9 deg. 144 MHz: SE lobe 56.2+/-0.8, NW lobe 23.8+/-1.8, core 9.5+/-0.3 mJy. Core at higher frequency: NVSS 17.2+/-0.6 mJy (1.4 GHz), VLASS 32.6+/-0.4 mJy (3 GHz, quick-look calibration), so flux rises with frequency. WISE W1-W2=1.21.

**Evidence:** The VLASS core lies about 0.3" from the quasar. The quasar sits almost exactly midway on the line joining the lobes. The SE lobe is brightest at its outer end with a tail towards the core. The NW lobe is diffuse, shows no obvious host galaxy in the Legacy image, and was not seen in a quick look at the NVSS image, suggesting a steep spectrum and old plasma.

**Null test:** Same search as above: 3183 aligned pairs against about 2940 with shuffled angles; 65 inward-tail pairs against 38 outward. This pair's tail score is 0.9, just below the strong cut of 1.0. An on-axis central source is common by chance (253 pairs above 15 sigma against 234 off-axis), so the case rests on symmetry and on the core being a quasar. A rough estimate of an unrelated diffuse source landing this symmetrically is about 1 in 1000 per object, before allowing for the 1,780 pairs examined.

**Boring explanation:** The NW patch is an unrelated faint relic or cluster source, leaving a one-sided source of 216" (about 1.1 Mpc). I doubt this because of the matched arm lengths and the 0.9 deg bend. The rising core spectrum may be variability, since the surveys were taken decades apart. A wrong DESI redshift is possible: the Legacy photo-z values are higher (0.44 to 0.79) but very uncertain.

**Already listed:** Partly. Hardcastle+2023 (LoTSS DR2) lists the same optical host with only the SE lobe and core (LAS 216", 69.8 mJy) and no redshift. Not in Oei+2023, Andernach & Brueggen 2025, the LoTSS-DR3 giant list, the giant-quasar lists of Kuzmicz 2021 and SAGAN III, Proctor 2016 or SAGAN I. The quasar is a row in DESI DR1. The 2.1 Mpc size and the NW lobe were not singled out in anything I could read.

**Failed checks:** The Mostert+2024 LoTSS DR2 giant table (over 11,000 objects, covering this area) was not available on the VizieR mirror, and that is the most likely place for it to be listed. The full TGSS candidate table (arXiv 2608.08410), NED, SIMBAD, Zenodo and the all-catalogue VizieR cone were not checked. There is no RACS coverage. No web search was made on this name.

P(real) 0.85, P(unreported) 0.6

## J2037-6022 (candidate compact triple quasar at z~2.8)
RA 309.358545, Dec -60.378978

Three quasar-like points of light sit within 13 arcseconds of each other, and Gaia puts all three at about the same distance (light from roughly 11 billion years ago); they could be three quasars close together in space, or less likely one quasar seen several times.

**Skeptic:** not checked yet

**Numbers:** A = 6455030834492098304: G 19.10, BP-RP 0.76, z_QSOC 2.772 (2.766-2.777), zscore 1.000, flags 0. B = 6455030834495551872: G 20.63, BP-RP 0.76, z 2.811 (2.786-2.837), zscore 0.946, flags 2076, alternative z 1.575. C = 6455030834492262656: G 20.57, BP-RP 0.99, z 2.795 (2.777-2.813), zscore 0.938, flags 28, alternative z 0.488. Separations: A-B 3.8", B-C 10.1", A-C 12.7" (about 30, 80 and 100 kpc at z 2.8). Redshift differences: A-C 0.023+-0.019, A-B 0.040+-0.026. Proper motion significance: A 1.6, B 2.9, C 1.3 sigma. Parallax significance: 0.7, 1.7, 1.3 sigma. Legacy Surveys DR10 g-r: A 0.32, B 0.48, C 0.39. AB z-W1: A 0.09, B 1.0, C 0.44 (W1 for A and B is blended).

**Evidence:** (1) Independent Gaia redshift estimates agree within about 1.5 sigma for all three. (2) Gaia's spectral comparison of A and B is good: reduced chi2 1.19, gof 1.4, Wasserstein distance 0.024. The unrelated red star beside A gives 2.0-3.0 and 0.14 against the same sources. (3) Legacy Surveys photometry is a separate dataset: all three are point sources with nearly the same optical colours and an infrared excess that ordinary stars of that colour lack. (4) G-band epoch photometry shows A (reduced chi2 23.5) and C (6.0) varying as quasars do. (5) All three are in the Gaia CRF4 quasar-candidate list with zero-like astrometry. The image shows no lens galaxy or cluster between them (nothing non-stellar brighter than about z=22 in the Tractor list), so a physical triple or a partly chance grouping is favoured over lensing.

**Null test:** Shuffling redshifts among the same sky positions gives 451-491 loose same-redshift groups of 3+ (about <100" links) against 802 real, so loose groups are mostly chance. For groups as compact as this one (<=12.7"), a uniform-sky estimate from the measured density (53 per square degree, 4.8% redshift match) expects 0.003 chance triples over the whole search; I found 3, and the other two are J1931-1653 and the known quad GraLJ1651-0417. This null does not cover wrong QSOC redshifts, stars given the same false redshift, or real quasar clustering.

**Boring explanation:** B, the weakest member, may be a star or a quasar at another redshift: it hardly varies (reduced chi2 1.8), has a poor redshift flag, a 2.9 sigma proper motion and a slightly redder optical colour. That would leave only a wide quasar pair A-C, which is much less rare. C's redshift is also flagged. I doubt the star reading because B's Gaia spectrum matches A's and it seems to have an infrared excess, but its W1 flux is blended with A and the red star.

**Already listed:** Listed individually, not singled out as a triple as far as I found. All three are in gaiadr4.qso_candidates and in the Gaia CRF4 external cross-match (A as J203726.08-602244.5, C as J203724.59-602249.5). A and C are separate targets in the DR4 lens tables; B is a component of A's field, and C is outside the 6" radius. Not in the GraL compilation, not in the 63-candidate table of arXiv:2612.05683, and not found in three web searches or in the text of five recent lensed/dual-quasar papers.

**Failed checks:** SIMBAD offline. NED gave no usable answer for this object. VizieR worked on one try but its listing covered only astrometric and Gaia catalogues, so quasar-pair and lens-candidate lists were not checked there. IRSA/CatWISE timed out. XP spectra download failed (HTTP 500). The CURLING-III wide-separation lens paper (A&A 2026) returned 403. GitHub repository skydex could not be opened from this session, so its entries were only checked through web search.

P(real) 0.45, P(unreported) 0.7

## J1132+3108 closed radio loop
RA 173.0195, Dec 31.1485

A small, nearly closed radio loop with a massive elliptical galaxy on its brightest side, most likely a jet tail that has curled round into a ring about 800,000 light-years across.

**Skeptic:** not checked yet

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

**Skeptic:** not checked yet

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

**Skeptic:** not checked yet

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
