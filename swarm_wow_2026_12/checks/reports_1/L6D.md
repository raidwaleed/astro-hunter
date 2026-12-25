# L6D: data check of TIC 311388751 / DR4 264095786684872448

**1 VERDICT: survives.** Freshly fetched Gaia, ZTF light curves and ZTF pixels all show real, repeated, blue-deeper dimming in 2019 to early 2020, absent in field stars. Dust is inferred, not proven. Unconfirmed candidate.

**2 Numbers (mine | hunter)**
- Gaia dip, MJD 58533.80 and 58533.87, against 58434-58437: A_G 0.167(1), A_BP 0.248(2), A_RP 0.111(2) | 0.169, 0.260, 0.115. BP/RP 2.25(3), internal error only | 2.27(12).
- ZTF pixels, my aperture photometry, ~41 field stars, relative to 58522 (itself ~0.025 low): g 0.270 at 58534.16, r 0.147 at 58534.20, g 0.158 at 58538.17 | alert g 0.264, r 12%.
- ZTF light curves, field-corrected, relative to the post-59000 level: 58505 g 0.12-0.13 in two fields; r 0.07 next day; ~0.025 by 58513.
- Best-sampled event, underplayed by hunter: MJD ~58755-58771, smooth, two fields, both bands, g ~0.09, r ~0.043. Then 58886-58890, g ~0.05-0.075.
- g/r over 17 same-night pairs: 1.79(9). My rough extinction-curve values: g/r ~1.4, BP/RP ~1.7 for R_V 3.1; ~1.6 and ~2.0 for R_V 2. Steeper than normal dust, suggesting small grains.
- Teff 5610-5640 K, logg 4.28-4.39, 1.06 Rsun, parallax 2.781(15) mas: a dwarf. Reddening is uncertain (Gaia A_G 1.02; TIC E(B-V) 0.22).

**3 Tests**
- *Null:* same cuts on 41 field stars. Target 18 dip nights, 5 episodes, 0 brightenings; controls at most 3 dip nights each.
- *Gaia flags:* bit 7 is set on most CCDs in both dip transits. DR4 documentation: rejected as outlier from the MEAN photometry, not bad data. No multi-peak, blend or saturation flag. Of 8 Gaia controls, 7 moved <=3 mmag in G that night; the other's 47 mmag G drop carries a rejected-calibration flag. One had an isolated 16 mmag RP offset.
- *Saturation:* ZTF dip images peak at 7,000-26,000 counts, limit ~50,000. Clean by eye.
- *Close pair / scan angle:* astrometric residuals in the dip +0.07 and -0.03 mas (scatter 0.11), so no light-centre shift; a resolved neighbour is not the cause. The three multi-peak transits (scan angle about -133 deg) are outside the dip. RUWE 1.605 and asymmetry 0.733 are confirmed and unexplained; an unresolved companion is possible.
- *Eclipsing binary:* disfavoured by colour and multi-day irregular shapes. No period search run.
- *Infrared:* K-W1 0.04, K-W2 0.02, K-W3 0.25(9). NEOWISE W1 at MJD 58539.2, during the fade, is flat to ~0.005 mag, against a grey occulter. No sign of an inner disc.
- *TESS:* S19 and S59 show no eclipses at ~1%; crude background removal; a ~0.8% sag at MJD 58820.5 is unresolved.
- *Velocity:* 39 epochs, mean -25.5 km/s, chi2 71.5 for 38, partly outliers. No orbit claimed.

**Coordinator's question: MJD 59269.32 and 60306.27 are NOT real dips.** Both exposures carry quality flags and are shallow (limits 18.9, 18.1), consistent with cloud. In my pixel photometry against 42 field stars the star is 0.035 and 0.011 mag BRIGHTER than at 58513 (control scatter 0.017), i.e. normal; the alerts implied ~0.17-0.18 fainter. No post-59000 point in the ZTF light curves passes my 0.045 mag cut. A weak g sag of 0.03-0.036 mag at MJD 59166-59203 (r 0.04 once) may be real. Say "no deep dips seen since early 2020", not "quiet".

**4 Prior claims:** not searched (P checker). ZTF alerts are public; Gaia class is ECL.

**5 Failed / not done:** IRSA light curves (reset; SNAD copy used), AllWISE/CatWISE queries (TIC values used), vari_summary (timeout). ASAS-SN, ATLAS, spectra, youth tests not attempted.

**6 Probability:** (a) real, repeated, chromatic dimming 0.96; dust as cause ~0.85. (b) unreported: not tested, no estimate.

**7 Corrections to the hunter's text**
- "Steady, then dimmed" misses a slow fade: from before MJD 57900 to 58100-58500, BP fell 18 mmag, RP 7.5, G 5 (controls <=4), recovering gradually after 2020.
- The 58207 g dip (-8%) is not confirmed: 0.02-0.03 mag after field correction, within the control spread.
- The deep g point at 58534.16 is from a flagged exposure absent from the ZTF light curves; my pixels confirm it.
- "Old" is unproven; lack of W1/W2 excess does not exclude youth.
