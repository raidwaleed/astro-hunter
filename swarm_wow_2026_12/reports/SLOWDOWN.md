# The 244 s pulse of Gaia DR4 4223502720986764672 is slowing down (25 December 2026)

Unconfirmed. Measured from public data by AI agents; nobody outside has checked it. No earlier report of the pulse or its slowdown was found,
but SIMBAD was offline and one public GitHub project was not readable (see [PAPER_SEARCH.md](PAPER_SEARCH.md)).

## Result
ZTF g, r and i, 1,354 points, 2018 to 2025, barycentred. Fit: one constant per band, three orbital harmonics, the pulse with its second harmonic and orbital sidebands.

| Quantity | Value |
|---|---|
| Pulse period at MJD 59585.0 (TDB) | 244.2175 s |
| Frequency change | (-4.94 +- 0.13) x 10^-17 Hz/s from the fit; +- 0.28 in 200 injection tests, which is the error quoted |
| Period change | +2.9 x 10^-12 s/s |
| Period / period change | 2.6 million years |

For comparison: AR Sco -4.74 +- 0.08 and J1912-4410 -4.05 +- 0.08 (arXiv 2611.34642), in the same unit.

## Tests
| Test | Outcome |
|---|---|
| Improvement in chi-squared over a constant period | 284 with the pulse alone; 457 to 696 with harmonics and sidebands |
| 300 simulated steady pulses, same dates and noise | largest improvement 12 |
| g and r separately | -4.64 and -4.28 |
| Two independent ZTF light curves (different field and detector) | -4.64 both |
| Aliases (day, year, orbit) | all fit far worse |
| Known star ZTF J1539+5027 | +13.86 +- 0.12, published +13.79 |
| Known star AR Sco | -5.36 +- 0.18, published -4.74: 13% off, so allow 10 to 15% extra error |
| Gaia DR4 G, 56 points, mean date 2017.1, not used in the fit | pulse found near the predicted moment, 3.2 sigma |
| Gaia G and BP together | 1.6 sigma: BP and RP are too noisy to help |
| Pan-STARRS, 64 points, 2009 to 2014 | 1.5 sigma: does not decide |

## Added the same day: newer images, and a burst
**Out-of-sample test 1.** A slowing clock fitted to 2018-2022 only predicts the pulses of 2023-2025 to -0.028 cycle (own error 0.009, prediction error 0.053).
A constant clock fitted to the same years misses by +0.185 +- 0.018 cycle. The rate from 2018-2022 alone is (-4.9 +- 1.0) x 10^-17 Hz/s.

**Out-of-sample test 2: mixed, then clearer.** 377 usable public ZTF images from October 2025 to October 2026, not used before and measured here from the images (401 measured in all; two of 406 could not be measured and three could not be downloaded).
The prediction was written down before measuring (`scripts/slowdown/PREDICTION.txt`).
- *The test as written* (one 244 s sine, new images alone) does not confirm the slowdown: the main tone is weak (improvement 8) and brightest at phase 0.28 +- 0.06. The slowdown predicts 0.105, a constant period 0.65.
- *Why:* the pulse changed shape. The main tone fell from 0.22 to about 0.06 mag, but the half-period tone (122.1 s) kept two thirds of its strength (0.095 mag, improvement 22). It is the strongest period in the new images in a blind search from 108 s to 1.1 h.
- *Tests chosen afterwards:* the half-period tone arrives 0.05 +- 0.03 of its own cycle from the slowdown prediction and 0.14 +- 0.03 from the constant-period prediction. The full 2018-2025 pulse shape is present at 0.23 +- 0.07 on the slowdown clock
  and -0.00 +- 0.07 on the constant clock; about 1 in 1,500 unrelated clocks does as well.

Images with a blur above 4 arcsec and the night of the burst were left out; both rules were set after a first look at part of the data, and neither uses the pulse.

**Two tones, one rate** (x 10^-17 Hz/s, errors from 16 resamplings each):

| Tone fitted alone | 2018-2025 | 2018-2026 |
|---|---|---|
| Main, 244 s | -4.75 +- 0.31 | -5.75 +- 0.55 |
| Half-period, 122 s | -4.75 +- 0.30 | -4.75 +- 0.25 |

**Could brightness mimic the slowdown?** The pulse arrives latest in the years when the star is faintest (2018 and 2025), so a steady clock whose pulse shifts with brightness was tested. It explains over 90% of the signal:
improvement 620 to 628 over a plain constant clock, against 665 to 670 for a slowdown with the same number of free parameters (brightness smoothed over 90 or 200 days). The slowdown is better by 37 to 50. In 24 simulations of a
brightness-driven clock it was always worse, by 13 to 63. A curved brightness law still loses by 24 to 51. With both effects allowed, the slowdown stays (0.97 to 1.22 of its value). So the slowdown is preferred, but a slow drift
of the pulse for some other reason, as seen in some intermediate polars, cannot be excluded with eight years of data.

**The pulse changes strength.** Relative to its average it was 0.8 in 2018, 1.15 from 2020 to 2023, 0.9 in 2024, 0.7 in 2025 and 0.23 in 2026. It was strongest when the star was brightest:
the star was about 0.07 mag brighter than average in 2021-2023 and about 0.1 mag fainter in 2018 and 2025.

**A burst on 17 August 2026.** Three images in 90 minutes (05:43 g, 06:35 i, 07:12 r, UTC) are 1.4 to 1.55 mag above the usual level at that point of the orbit: about four times brighter,
in all three filters alike. ZTF's own alerts (ZTF18absvfac) agree. The star was normal 23 hours before and back near normal 23 hours later. It is the only such burst found in the ZTF data since 2018. (One red image on 4 April 2026 also looks bright, but it is badly blurred, at 6.4 arcsec, and is not trusted.)
Bursts of this length and brightness are known from accreting magnetic white dwarfs ("magnetic gating", arXiv 2402.00553). J1912-4410 has also shown a possible accretion flare (arXiv 2611.34642).

**What this does to the interpretation.** The measured drift is firmer for 2018-2025; that it is a lasting spin-down is not proven. The white dwarf pulsar reading is weaker: the burst, the wide lines and the changing pulse all suggest that gas reaches the white dwarf at least
sometimes. An intermediate polar is now at least as likely as a white dwarf pulsar.

## Added later the same day: SkyMapper 2015, radio images and an archive sweep
**SkyMapper sees the pulse in 2015.** 213 public SkyMapper DR4 images of 45 s or longer were measured here; 172 from 37 nights between 13 May and 13 August 2015 pass the cuts (blur under 5 arcsec, good calibration).
The 244 s tone is there at full strength: half-range 0.21 mag, improvement 44, and none of 1,500 unrelated periods does as well. It is strong in u, v, g and r and weak in i and z.

**Its timing is close to the prediction, but not equal.** The prediction was written down first (`scripts/slowdown/PREDICTION_SKYMAPPER.txt`). On the clock fitted to 2018-2025 the slowdown predicts phase 0.105 +- 0.031 and a constant period 0.197 +- 0.073.
Measured: 0.980 +- 0.024. So the pulse is 0.125 +- 0.039 cycle (30 +- 10 s) earlier than the steady slowdown predicts, a 3-sigma miss. The two predictions are almost one whole cycle apart (1.09 cycles),
so this phase alone cannot separate slowdown from constant period.

**All timing fitted together, 2015 to 2025:**

| Clock | chi-squared | Rate (x 10^-17 Hz/s) |
|---|---|---|
| Constant period | 2120 | 0 |
| Steady slowdown | 1385 | -4.6 |
| Slowdown whose rate changes | 1374 | -4.9 in 2022 |

A steady slowdown remains far better than a constant period. A changing rate is better still by 11, for one extra parameter. Wandering of that kind is known in intermediate polars.

**SkyMapper's clock is right.** AR Sco's pulses (43 SkyMapper images, against a ZTF-based model with the published slowdown) give a shift of -5 s (-9 to +1 s), and -13 s (-15 to -3 s) in 2015 alone. That does not explain 30 s: correcting for it makes the miss slightly larger.

**No radio signal.** VLASS at 3 GHz: 0.02, 0.04 and 0.20 mJy at the position in 2017, 2020 and 2023, with noise of 0.14 to 0.16 mJy each; combined, below about 0.35 mJy (3 sigma). RACS at 0.9 GHz: nothing, noise 0.43 mJy.

**Archives searched on 25 December 2026.**
- Used: ZTF, Gaia DR4, Pan-STARRS, SkyMapper DR4, X-shooter (ESO), VLASS, RACS.
- Has images, not useful for timing: CFHT and Subaru (a few exposures), TESS (sectors 54 and 81; the star is too faint and the exposures too long), NEOSSat, LCO.
- Searched, nothing on the star: Chandra, XMM-Newton (17 arcmin off), Swift (17 arcmin off), NuSTAR, NICER, Suzaku, ROSAT pointings, Gemini, SDSS, LAMOST, PTF, Rubin alerts (Fink and ALeRCE).
- Could not be searched: SIMBAD (offline), ATLAS (needs a free account), NOIRLab, DESI, Keck and NEOWISE (connections failed), CRTS (server error), TNS (refused), unpublished data.

## An earlier listing, found after report 4 was made
The public GitHub project slopdealer/space-dealer-dr4-vst-harmonics-and-wd-pulsars (study AS-015, 6 December 2026, doi:10.5281/zenodo.25081522) lists this star as a possible white dwarf pulsar, without a pulse period. The session on the owner's computer read it and found no 244 s pulse or slowdown there. So the pulsar idea is theirs first; the pulse and the slowdown were still not found reported.

The data, code and one-page note are archived: https://doi.org/10.5281/zenodo.25633656.

## What kind of star
For a white dwarf pulsar:
- The slowdown rate, and a power loss of about 10^33 erg/s (white dwarf of 0.6 to 1 solar mass), about 50 times the light in the Gaia band.
- X-shooter spectra (programme 115.28GM, 16 exposures): the hydrogen lines move by about 70 km/s with the orbit, and are strongest when the heated side of the red dwarf faces us.
- He II 4686 is about 2% of H-beta.
- Not in the ROSAT catalogues, whose nearby entries reach 0.019 counts/s. That puts the soft X-rays below about 10^31 erg/s at 437 pc (rough conversion, no correction for absorption).

Against, or open:
- The hydrogen lines are about 500 km/s wide (Ca II 8542: 250), against under 70 km/s in J2306+2440, so gas may still be flowing.
- Some intermediate polars also slow down for years at a time (arXiv 2001.07288).
- A distant third star could imitate part of the curve.
- The burst of August 2026 and the changing pulse strength (above).
- 244 s may be the spin or the beat between spin and orbit.
- No deep radio or X-ray data and no polarimetry. Two XMM-Newton pointings at WASP-80, 17 arcmin away, miss the star.

## The fading star GALEX J20530+0410, checked again on the same day
ZTF, 2018 to 2025, minus 11 nearby stars of similar brightness: fading by 3.0 +- 0.3 mmag a year in g and 3.4 +- 0.5 in r. None of the 11 fades as fast
(at most 1.7 in g and 1.4 in r). So three independent data sets now show the fade: Harvard plates, Gaia and ZTF. ASAS-3 (2001 to 2009) is too noisy to test it.
Gaia saw a stronger fade in blue; ZTF does not, so the colour evidence is mixed.

Code: `scripts/slowdown/`. The paths point to a temporary work folder.
