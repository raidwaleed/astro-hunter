# x_lens skeptic notes
- Hunter position 80.3655027,36.6764612@2015.405 = CatWISE2020 (via Kirkpatrick+2021 table). With K19 PM it gives 2030.75, ~70 mas.
- K19 UKIRT astrometry 80.364579,36.678113@2012.65 pm 569,-1511 plx122.2 -> closest ~2032.0, ~0.47". CatWISE is ~2.1" off, towards the bright star (W1=5.6). UKIDSS 2007.82 and GLIMPSE360 agree with K19, not CatWISE.
- Star DR4 184058800544039552 is an M-giant LPV with NSS orbit (parallax 0.377), Teff 3700.
## Result (fit.py): REFUTED as stated
- Fit UKIDSS 2007.82 (Gaia-calibrated, 160 stars) + PS1 y 2010.11, 2012.75 x2, 2014.21 + K19: chi2 17.7/10 dof.
  Closest 2031.94 +-0.04, sep 0.52 +-0.07"; shift 0.038/0.057/0.096 mas for 0.02/0.03/0.05 Msun. P(<0.1")=0/20000, P(<0.3")=0.0006 (K19 only 0.017; no K19 PM 0.006/0.033).
- CatWISE2020 is +1.13,-1.84" off the fit, along direction to the bright star. Using it reproduces the hunter (2030.76, 58 mas).
- GLIMPSE360 agrees with the fit to 0.08" (assumed epoch 2009.8, not used in fit).
- Prior claims: none found in 2210.14414, 1811.03421, 1806.10003, 1805.10630, 1805.11638, 2310.20176, 2609.10705, 2612.04044 sources, exact-name Zenodo.
- Failed: WSA (UKIDSS DR11 2nd epoch), DR4 neighbour query, VizieR cone (timeout), SIMBAD; no 2MASS/NEOWISE detection usable.
- Star: M giant LPV, DR4 SB1 orbit P=748 d.
