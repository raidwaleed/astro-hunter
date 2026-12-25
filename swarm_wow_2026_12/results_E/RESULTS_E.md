# Hunt group E: interim (07:50 UTC, 25 December 2026)

Still running. Every object is an **unconfirmed candidate**.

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
