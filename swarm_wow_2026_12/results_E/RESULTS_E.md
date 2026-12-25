# Group E results (final report, 2026-12-25)

Every object below is an **unconfirmed candidate**. 18 topics were searched and 15 of them returned 30 leads. Skeptics' verdicts: 15 survive, 8 are weakened, 7 are already known. No lead was shown to be a false signal.

Score = P(real) x P(unreported) x remarkable (0-10). The probabilities are the skeptics' and are judgements, not computed values. The "remarkable" marks are the hunters', except three I lowered because the skeptic removed what made them special: DESI J257.9 (8 to 6), UGC 4879 (3 to 2) and Gaia 1900525884638089984 (4 to 2). Differences of less than about 1 point mean nothing. "Real" means the signal is real, not that the interpretation is right.

The top two leads were also rechecked from raw data by this session; see the last section.

## Best lead: NVSS J145824-373010, a radio source in a small nearby galaxy that faded about 80-100 times

- **Position:** RA 224.6014, Dec -37.5030. Host galaxy 6dF g1458243-373012, z = 0.0245, about 110 Mpc (360 million light years).
- **What was seen:** 77.8 +/- 2.4 mJy at 1.4 GHz in 1995 (NVSS). 19.1 +/- 1.5 mJy at 843 MHz in 2000-2002 (SUMSS). About 0.8 mJy at 1.37 GHz in 2021 (RACS-mid image, not in its catalogue). About 0.3-0.4 mJy at 3 GHz in 2018, 2020 and 2023 (VLASS), roughly 3 sigma each.
- **Why it is believed:** two different telescopes (VLA, then Molonglo) saw it bright, and modern ASKAP and VLA images show it nearly gone. The 1.4 GHz comparison (NVSS against RACS-mid) is at essentially the same frequency. It was compact, so a resolution effect does not explain it. The same search also recovered the published fading transient FIRST J1419+3940.
- **What it may be:** a fading flare or jet of a weak active nucleus is at least as likely as an old explosion seen from the side. The galaxy has steady X-rays (about 7e41 erg/s) and strong [O I]. Do not call it a GRB or tidal-disruption afterglow.
- **Weak points:** the SUMSS position is 7.5" off (about 2.5 sigma). No scrambled-sky test was completed. NED, SIMBAD, TNS and the ATCA/VLA archives were not checked.
- **Next:** archival ATCA/VLA data for the decay curve, then deep 1-9 GHz imaging and a good spectrum of the nucleus.

## Check of the top 3

I checked the files; I did not repeat the literature searches.

1. **NVSS J145824-373010: numbers agree.** The hunter's table has NVSS 77.8 +/- 2.4 mJy. The image peaks are 68 mJy (NVSS), 0.75-0.94 mJy (RACS-mid, noise 0.15-0.17) and 1.5-1.6 mJy (RACS-low, noise 0.32). The skeptic's log agrees and gives VLASS peaks of 0.32, 0.44 and 0.37 mJy. In the plots NVSS shows a clean, strong point source, RACS-mid shows nothing obvious, and RACS-low has at most a faint blob in stripy noise. The VLASS panels in the plots failed, so VLASS rests on the log. Distance, radio luminosity (1.1e30 erg/s/Hz) and X-ray luminosity are consistent with each other.
2. **2CXO J184508.9-030446: numbers agree.** No plot existed, so I re-extracted the event file and made one. ObsID 11232 has 92 counts (about 8 background), P = 8.9667 s, Z2_1 = 54.5 and Z2_2 = 58.0. The next independent peak is 22, and the background shows only 3.4 at this period. The signal is in both halves (19 and 38). The folded profile falls to zero counts at minimum. ObsID 11801, ten months later, has 6 counts with 6.8 expected from background. The hunter's Z2_1 of 58.5 is slightly higher than mine.
3. **IGR J19149+1036: numbers agree.** No plot existed, so I made one. ObsID 27060 has 4,740 counts, P = 64.65 s, Z2_1 = 71.1 and Z2_2 = 82.7, with the next peak at 16, and it appears in both halves (28 and 45). The profile has a narrow dip. ObsID 26525 gives 64.62 s with Z2_2 = 23.1, which is only supporting evidence. I did not repeat the skeptic's chip-edge test, which is the key check here.

I also looked at the plots for two others. In EPIC 251406241 the dip is clean and rounded in two reductions and visible in raw flux, but the difference image is noisy. For 5XMM J1523 the optical image is blank at the position.

My plot and script: h/judge_E/chandra.png and h/judge_E/c.py

## Survivors

| # | Candidate (RA, Dec) | What it is | Main doubt | Verdict | Real | Unrep. | Rem. | Score |
|---|---|---|---|---|---|---|---|---|
| 1 | NVSS J145824-373010 (224.6014, -37.5030) | Radio source in a small galaxy, faded about 80-100 times since 1995 | May be a flaring active nucleus | survives | 0.98 | 0.75 | 9 | 6.6 |
| 2 | 2CXO J184508.9-030446 (281.2871, -3.0797) | X-ray source pulsing every 8.967 s in 2009, gone ten months later: transient magnetar or accreting neutron star | One observation, 92 counts | survives | 0.93 | 0.80 | 8 | 6.0 |
| 3 | IGR J19149+1036 (288.7367, 10.6108) | Known X-ray binary; 64.6 s pulse, probably its unmeasured spin | One strong detection, at a chip edge | survives | 0.98 | 0.80 | 7 | 5.5 |
| 4 | EPIC 251406241 (134.9513, 25.1465) | One 0.26%, 14 h dip on a bright star: Jupiter-size body, period over 68.8 d | Single event; a brown dwarf of 15-30 Jupiter masses is possible | survives | 0.90 | 0.80 | 7 | 5.0 |
| 5 | 5XMM J152304.6-443741 (230.7693, -44.6280) | One-hour X-ray burst on 2022-08-17 with no visible counterpart: possible extragalactic fast transient | No host or redshift; a faint Galactic binary is possible | survives | 0.80 | 0.75 | 8 | 4.8 |
| 6 | Gaia DR4 3076790673933684608 (128.4194, 0.2926) | K dwarf in an 18.6 h orbit with an unseen companion of at least about 0.85-0.96 Msun, probably a hot, heavy white dwarf | Known class; H-alpha unexplained; minimum 0.75 Msun if the star is light | survives | 0.96 | 0.80 | 6 | 4.6 |
| 7 | RX J0136.9-3510 (24.2269, -35.1646) | Known extreme Seyfert galaxy, now over 40 times brighter in radio than in the 1990s | Radio switch-ons are a published class | survives | 0.99 | 0.65 | 7 | 4.5 |
| 8 | XMMU J195613.5+284155 (299.0562, 28.6988) | X-ray source pulsing every 383 s in three cameras, probably an accreting magnetic white dwarf | Ordinary class; counterpart unsettled; observing team probably has it | survives | 0.99 | 0.80 | 5 | 4.0 |
| 9 | DESI J165.2768-08.2744 | Quasar cut up by outflowing gas (FeLoBAL), z about 2.50, filed as a galaxy | Redshift by eye; known class | survives | 0.97 | 0.65 | 6 | 3.8 |
| 10 | NEXUS NX10347 (268.5201, 65.1649) | Known black-hole galaxy at z = 5.755 with very strong N IV] in 4 visits; EW about 58 A by the skeptic's fit, not 70 | Dense gas can do this without extra nitrogen; the survey team may have it | survives | 0.98 | 0.60 | 6 | 3.5 |
| 11 | WISEA J091635.69-385820.6 (139.1489, -38.9724) | Galaxy that turned on in radio, over 25 times brighter since the 1990s | Distance uncertain by about 50%; probably an active nucleus | survives | 0.98 | 0.70 | 5 | 3.4 |
| 12 | 4FGL J2347.9-5106 (356.9985, -51.1139) | Unidentified gamma-ray source that looks like two blended blazars | Ordinary objects; half the answer was in 3FGL; simplified fit | survives | 0.88 | 0.78 | 5 | 3.4 |
| 13 | M66 field transient, 2014-02-08 (170.0480, 12.9655) | One-visit Hubble transient in five filters | Ordinary nova or background supernova | survives | 0.99 | 0.75 | 4 | 3.0 |
| 14 | DESI J164.1308-02.9973 | Broad-absorption quasar at z about 3.94, filed as a galaxy | Known class; one exposure | survives | 0.98 | 0.60 | 5 | 2.9 |
| 15 | DESI J257.9451+10.3956 | Very strange quasar-like spectrum, seen in two tiles | Redshift unknown; "iron-dominated" not shown; already in the DESI quasar catalogue | weakened | 0.97 | 0.50 | 6 | 2.9 |
| 16 | NEXUS NX8409 (268.3532, 65.1523) | Fainter relative of #10 at z = 6.03 | Rests mostly on one spectrum | weakened | 0.85 | 0.65 | 4 | 2.2 |
| 17 | 5XMM J150343.9-025205 (225.9328, -2.8680) | Possible 4.9 h X-ray rhythm in a galaxy nucleus | Red noise gives a peak this strong in up to 19% of trials; Chandra does not confirm | weakened | 0.30 | 0.88 | 7 | 1.8 |
| 18 | FRB 20211116C + FRB 20211129A (330.122, 22.253) | Two radio bursts 13 days apart, possibly one repeater | 14% chance of a pair this good; quoted position is a poor target | weakened | 0.55 | 0.80 | 4 | 1.8 |
| 19 | NGC 1566 transient, 2017-08-02 (64.9754, -54.9322) | One-visit Hubble transient | Almost certainly an ordinary nova | survives | 0.98 | 0.75 | 2 | 1.5 |
| 20 | 4FGL J0059.4-5654 (14.8643, -56.9089) | Gamma-ray source that may be PKS 0056-572 plus a second emitter | Second emitter unidentified, position chosen from the same photons | weakened | 0.65 | 0.55 | 4 | 1.4 |
| 21 | UGC 4879 red star (139.0037, 52.8433) | Red giant 2.1-2.4 mag fainter in 2019 than in 2010 | Normal for a Mira variable; two epochs | weakened | 0.97 | 0.70 | 2 | 1.4 |
| 22 | Gaia DR4 1900525884638089984 (337.5163, 30.2231) | M dwarf + white dwarf, 9.8 h orbit | Ultraviolet light removes the need for a neutron star; period already in a ZTF catalogue | weakened | 0.97 | 0.45 | 2 | 0.9 |
| 23 | 4FGL J1419.5+2527 (214.8142, 25.4072) | Proposed quasar identification | Position disfavoured at about 97-99.5% once a bright neighbour is modelled | weakened | 0.30 | 0.70 | 2 | 0.4 |

## Already known

| Lead | Why it is out |
|---|---|
| RACS-LOW2 J094131.0-393356 = PSR J0941-39 | The identification is right, but the arcsecond position is already in public 2010 Parkes data (project P739). What is left: the RACS source is still labelled "unclassified". |
| PSR J1951+4724 | arXiv 2501.12143 (Figure 5) already singles it out as too high above the plane for its age. The distance is also uncertain. |
| CoRoT-28 b | The larger radius (1.33 Jupiter radii) was published in 2018 (arXiv 1808.04533). The archive default is stale. |
| K2-239 b, c, d | The smaller radii are rows in arXiv 2301.11338. The archive default is stale. |
| FRB 20200814C + FRB 20210829A | Pair already listed in a public GitHub finding (macrogrants/skydex, 12 December 2026). The official position maps also overlap poorly. |
| FRB 20200919A + FRB 20210111A | Pair already listed in the same finding. Physically the best of the three burst pairs. |
| G288.2+3.4 X-ray patch | Fukui et al. 1999 reported it about 0.3 deg away, with the same explanation (old supernova remnants). |

## What each topic searched

- **xrayburst:** 5XMM; 617 variable sources without a Gaia star, 470 light curves searched, 89 passing the burst cut. 1 lead.
- **ulx:** 3,281 XMM source-galaxy pairs, plus Chandra, Swift, XMM Slew and eROSITA catalogues. No leads.
- **qpe:** 1,163 XMM detections; 334 light curves of 223 non-stellar sources after cuts. 1 weakened lead.
- **xperiod:** 35,876 Chandra light curves and 12,023 XMM light curves near the Galactic plane. 3 leads, all survive.
- **fermitrans:** 95 variable, unidentified high-latitude Fermi sources; photon fits for 4. 1 survives, 2 weakened.
- **pulsarodd:** 4,503 catalogued pulsars, eight kinds of oddity. 1 lead, already known.
- **radiotrans:** 263,189 RACS-mid and 299,770 NVSS compact sources compared about 25 years apart. 3 leads, all survive.
- **circpol:** all 221 rows of one ASKAP circular-polarisation catalogue. 1 lead, already known.
- **hstvar:** Hubble Source Catalog v4; about 11 million bright point sources, 547 candidates measured on images. 2 survive (ordinary), 1 weakened.
- **jwstodd:** 99,478 public JWST spectra by automatic measurements, few viewed. 1 survives, 1 weakened.
- **desistars:** about 10 million DESI velocities; 158 strongly variable stars, only a handful studied. 1 survives, 1 weakened.
- **desigal:** about 2,700 badly fitted DESI spectra from 60% of the table, roughly 165 viewed. 2 survive, 1 weakened.
- **keplersingle:** 13,633 Kepler stars and 107,943 K2 light curves (Campaigns 15-18). 1 lead, survives.
- **ttvodd:** 112,615 TESS mid-times plus literature, 354 ExoClock planets and 31,017 ephemerides. No leads; HAT-P-7 b, WASP-12 b and WASP-4 b recovered.
- **planetarch:** 6,488 planets in the NASA archive tested for contradictions. 2 leads, both already known.
- **gwcounter:** about 6,077 gravitational-wave entries against gamma-ray, neutrino and radio-burst lists. No leads; no excess over chance.
- **frbhost:** 4,539 CHIME bursts; pairs, pulsars, nearby galaxies, periodicity. 1 weakened, 2 already known.
- **snrlost:** 196,225 eROSITA sources and maps of the southern half of the plane. 1 lead, already known.

## Topics that failed in part or deserve a second look

No topic failed outright. In order of value:

1. **xperiod:** the most productive topic, and unfinished. About two thirds of the XMM plane observations and the last few hundred Chandra ones were not analysed. The 626.4 s source 5XMM J174919.8-271138 was left out only by the three-lead limit; it needs a literature check.
2. **radiotrans:** neither list has a scrambled-sky test. VLASS covered 28 of 41 switched-on sources. Four more in nearby galaxies (J0640+2803, J1943+4124, J1953-0452, J1809+1252) and the pulsar-like J0139-1756 were not followed up.
3. **desigal:** 40% of the table was not queried and most of the list was not viewed. Before claiming any of the three quasars, compare their IDs with skydex pull request 1168 (five misclassified DESI quasars), which these agents could not open.
4. **desistars:** nearly all of the 158 stars lack light curves. 2509786614982022016 (533 km/s change) and 3956885891574234240 (443 km/s) come first.
5. **keplersingle:** 33,151 Kepler stars and K2 Campaigns 0-14 and 19 remain. The older campaigns have been searched by others, so expect less.
6. **circpol:** effectively one catalogue. V-LoTSS, VLASS and the brown-dwarf match were not done, so this is not a null result.
7. **jwstodd:** only 16 of 97 cold brown dwarf candidates were viewed; most odd line ratios and 22 redshift conflicts were not followed up.
8. **xrayburst:** 89 bursts passed the cut and only a handful were studied. Chandra and eROSITA were not searched.
9. **fermitrans:** about a third of the counterpart lookups were not done. A proper Fermi likelihood analysis is needed before more hunting.
10. **snrlost:** about ten of 54 unmatched X-ray peaks were viewed. The northern plane was not searched.
11. **qpe:** NICER was not searched. The lead needs a proper noise-versus-period comparison before anyone asks for telescope time.
12. **hstvar:** two of five sky strips hit a row limit, and the 23.8 mag limit rules out most lensed stars.

Low priority: ulx, ttvodd, gwcounter, planetarch, pulsarodd and frbhost. Their searches gave clean nulls or mostly rediscovered published results.

**Limit on all "unreported" claims:** SIMBAD was offline, NED mostly failed and TNS was never checked. arXiv searches covered mostly titles and abstracts. For the top leads, repeat these checks before telling anyone they are new.

---

# Rechecks by this session

## Rechecks by this session (own code, raw archive data, 25 December 2026)

### 2CXO J184508.9-030446: the 8.97 s pulse and the disappearance both hold
RA 281.2871, Dec -3.0797. Unconfirmed candidate slow X-ray pulsar, possibly a magnetar that was briefly active.

- **Detection:** Chandra ObsID 11232 (August 2009, 29.5 ks) has 86 photons within 7 arcsec, with 6.6 expected from background.
- **Pulse:** a blind search of every period between 6.5 and 2000 s peaks at **8.9669 s**, with power (Z2, one harmonic) 54.1. The next independent peak is 20.3.
- **Null tests:** 60 sets of random frame times reach at most 25.5. Sixty sets of real background photons reach at most 27.9. The surrounding background has power 2.8 at this period.
- **Consistency:** the pulse is in both halves of the observation (18.5 and 36.0) and in both energy bands (33.5 below 2.5 keV, 23.9 above). The 86 photons fall on 85 different pixels, so it is not a bad pixel.
- **Gone later:** ObsID 11801 (June 2010, 29.7 ks) has 5 photons, with 5.1 expected.
- **Chance:** about 3e-8 for this one source over the 17,789 frequencies tried (oversampled about 4 times). It must still be multiplied by the number of sources searched; the hunter's overall estimate is 1e-4.
- **Weak points:** one observation only. Times are not barycentred. The camera reads out every 3.24 s, so 5.076 s is a formal alias. A distant accreting pulsar fits as well as a magnetar. The hunter found it only as a row in the Chandra Source Catalog. One web search found no 8.97 s source here; AX J1845-0258 (6.97 s) is a different object, about 9 arcmin away. SIMBAD, ATNF and the McGill magnetar list were not checked by me.

#### Follow-up on 2CXO J184508.9-030446
- **Second analysis:** the owner's main session re-derived the pulse from the same Chandra files with separate code and got the same result (power 54.0; at most 26.3 in 60 scrambled sets). This is a check of the analysis, not a second observation.
- **Period corrected to the Solar System's centre:** 8.96636 +- 0.00018 s, at MJD 55055.0 (TDB).
- **Pulse strength:** first-harmonic amplitude 1.12 +- 0.11, or 1.5 after removing background and frame smearing. The limit for any pulse shape is 2, so the pulse must be narrow and nearly 100% deep.
- **The 5.076 s alias:** it would need an amplitude of 2.7, above that limit by about 2.5 sigma. Disfavoured, not excluded.
- **Pile-up:** negligible (0.009 photons per frame).
- **Infrared:** several faint UKIDSS stars lie within the X-ray position error (0.95 x 0.81 arcsec, 95%) or close to it, the nearest with K = 16.4, and one faint GLIMPSE source lies 1.2 arcsec away ([3.6] = 14.2). Nothing within 5 arcsec is brighter than K = 15.3, and there is no 2MASS source. For comparison, a B0 star at 10 kpc behind 2 magnitudes of K-band dust would have K of about 13.7. A massive companion is therefore disfavoured unless it is farther or more reddened.
- **Pulsar list:** the full ATNF catalogue (4,503 pulsars) has nothing near 8.97 s within 25 arcmin. Its J1844-03 (6.97 s) is AX J1845-0258, already ruled out as the same object.
- **Why the CATS@BAR survey missed it:** not explained. That survey searched sources with more than 50 photons, and this one has about 80. The hunter's guess is that the peak fell just under their detection threshold.
- **Other X-ray observations (separate agent, not rechecked by me): no second detection of the source or the period.** The 2009 Chandra observation is still the only one.
  - Chandra, April to November 2007 (19.9 ks in four pointings): 5 photons, 6.0 expected; at least about 4 times fainter than in 2009.
  - XMM-Newton MOS, 14-16 April 2010: 92 counts, 98.5 expected; at least about 4 times fainter, assuming similar sensitivity to Chandra.
  - ASCA 1993-1999, Chandra 2002-2003, XMM 2003 and Swift 2006-2019: no detection, but these are too shallow or uncertain to say more.
  - No observation had enough source photons for a fair period search, so the 5.076 s alias is not settled by independent data. XMM 0656580101 has no usable data and Chandra 8163 misses the position.
  - So the source was faint in 2007, bright in August 2009 and faint again by April 2010. Settling its nature needs a new observation during another bright spell, with timing well under 1 s.

### NVSS J145824-373010: the large radio fade holds in the images
RA 224.6014, Dec -37.5030, at the centre of a small galaxy at redshift 0.0245 (redshift from the hunter, not rechecked). Unconfirmed candidate for a slowly fading explosion or jet, such as a star torn apart by a black hole.

| Survey | Frequency | Brightness here (mJy per beam, my measurement) | Image noise |
|---|---|---|---|
| NVSS (1990s) | 1.4 GHz | 68 (hunter's catalogue value: 77.8 +- 2.4) | 0.5 |
| SUMSS | 843 MHz | 20-22 | 1.8 |
| RACS-low | about 0.9 GHz | 1.6 | 0.33 |
| RACS-mid | 1.37 GHz | 0.9 | 0.16 |

- **Fade:** a factor of about 70 to 80 between NVSS and RACS-mid at nearly the same frequency.
- **Not a flux-scale error:** the two neighbours in the same images barely change (7.0 to 6.0 and 4.7 to 3.5 mJy). None of the other sources drops like this.
- **Not an artefact:** it is compact at the galaxy position in NVSS, and a different telescope (SUMSS) sees it too, 8 arcsec south, within SUMSS's 45 x 74 arcsec beam.
- **Weak points:** the modern residual is only about 5 sigma. The hunter dates NVSS to 1995 and SUMSS to 2000-2002; I did not check those dates myself. A flaring ordinary black hole at the galaxy's centre could also do this. One web search found no report of this source, but similar faders are published (FIRST J141918.9+394036, FIRST J153350.8+272729). NED and SIMBAD did not answer, so earlier claims are not ruled out.
