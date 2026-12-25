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
- 244 s may be the spin or the beat between spin and orbit.
- No deep radio or X-ray data and no polarimetry. Two XMM-Newton pointings at WASP-80, 17 arcmin away, miss the star.

## The fading star GALEX J20530+0410, checked again on the same day
ZTF, 2018 to 2025, minus 11 nearby stars of similar brightness: fading by 3.0 +- 0.3 mmag a year in g and 3.4 +- 0.5 in r. None of the 11 fades as fast
(at most 1.7 in g and 1.4 in r). So three independent data sets now show the fade: Harvard plates, Gaia and ZTF. ASAS-3 (2001 to 2009) is too noisy to test it.
Gaia saw a stronger fade in blue; ZTF does not, so the colour evidence is mixed.

Code: `scripts/slowdown/`. The paths point to a temporary work folder.
