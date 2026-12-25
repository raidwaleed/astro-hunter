# Hunt group E: interim result (08:10 UTC, 25 December 2026)

Extra batch asked for by the owner. Fifteen of 18 hunters and 2 of 6 skeptics have finished. Every object below is an **unconfirmed candidate**.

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
- **Weak points:** the modern residual is only about 5 sigma. I did not extract the observing dates, so the order of NVSS and SUMSS is not settled. A flaring ordinary black hole at the galaxy's centre could also do this. One web search found no report of this source, but similar faders are published (FIRST J141918.9+394036, FIRST J153350.8+272729). NED and SIMBAD did not answer, so earlier claims are not ruled out.

## Leads that skeptics have tested
"Real" is the skeptic's own estimate that the claim, as worded, is right.

| Lead | Verdict | Real | In short |
|---|---|---|---|
| 2CXO J184508.9-030446 | survives | 0.93 | The 8.97 s pulse, reproduced a third time |
| IGR J19149+1036 | survives | 0.98 | Known X-ray binary; a spin period of 64.64 s that two catalogues leave blank |
| XMMU J195613.5+284155 | survives | 0.99 | 383 s pulse, probably a magnetic white dwarf. The team that took the data probably has it |
| 5XMM J152304.6-443741 | survives | 0.80 | X-ray flash of August 2022 with no visible counterpart |
| 4FGL J2347.9-5106 | survives | 0.88 | One gamma-ray source that is really two black-hole jets |
| 4FGL J0059.4-5654 | weakened | 0.65 | Two sources likely, but their history is overstated |
| 5XMM J150343.9-025205 | weakened | 0.30 | The X-rays do vary; that they repeat every 4.9 hours is not shown |
| 4FGL J1419.5+2527 | weakened | 0.30 | The proposed quasar lies outside the error circle |
| PSR J1951+4724 | already known | 0.55 | Singled out for the same reason in arXiv 2501.12143 |

## Leads not yet tested by a skeptic
- **Fading radio source** NVSS J145824-373010 (rechecked by this session, above). Radio sources that switched on: RX J0136.9-3510 and WISEA J091635.69-385820.6.
- **RACS-LOW2 J094131.0-393356:** possible first precise position of the pulsar J0941-39.
- **Heavy unseen companions:** J083340.66+001733.4 (18.6 hours) and J223003.91+301323.1 (9.8 hours).
- **Odd quasars and galaxies:** DESI J257.9451+10.3956, J165.2768-08.2744 and J164.1308-02.9973; NEXUS NX10347 and NX8409.
- **Possible repeating fast radio bursts:** FRB 20200814C + 20210829A, 20200919A + 20210111A, 20211116C + 20211129A.
- **Planets with doubtful published values:** CoRoT-28 b, and K2-239 b, c and d.

No lead: `ulx`, `gwcounter`, `ttvodd`. Still running: `hstvar`, `keplersingle`, `snrlost`.
