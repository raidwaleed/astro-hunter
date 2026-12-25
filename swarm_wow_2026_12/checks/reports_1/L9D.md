# L9D: data check of J1700+4224, J1608+0745, J1142+2201
**1 VERDICT: survives.** My own line fits, and DESI's independent ones for two of the three, give the high gravity. Parallax plus photometry needs about twice the light of one such star. No orbit is shown, so these remain unconfirmed candidates.

**2 Numbers** (Koester DA grid from SVO, Montreal cooling tables; realistic logg error ~0.04)

| | J1700 | J1608 | J1142 |
|---|---|---|---|
| Kepler+19 Teff / logg (hunter's input) | 24660 / 8.480 | 23216 / 8.499 | 17087 / 8.385 |
| Mine, SDSS | 25110 / 8.456 | 23810 / 8.472; 22865 / 8.543; 23610 / 8.468 (3 spectra) | 17340 / 8.370 |
| Mine, DESI | 25660 / 8.47 | 23860 / 8.53 | no DESI DR1 spectrum |
| DESI team, spectrum only | 25400 / 8.514+-0.045 | 23357 / 8.573+-0.044 | - |
| Photometric logg | 8.00 (DESI team); 7.94 (GF21) | 8.02; 8.00 | 7.69 (GF21); 7.84 (Vincent) |
| Mass if single: spectrum vs brightness | 0.91 vs 0.64 | 0.92 vs 0.67 | 0.85 vs 0.54 |
| Overbrightness (mag; equal pair = 0.753) | 0.73 | 0.67 | 0.83 |
| Pair total mass, mine (95%) | 1.82 (1.75-1.91) | 1.90 (1.80-1.97) | 1.61 (1.54-1.72) |
| Hunter | 1.78 (1.64-1.91) | 1.85 (1.70-1.98) | 1.70 (1.52-1.86) |

My pair grid is coarse: prefer the hunter's errors.

**3 Tests**
- Cool Teff solutions: rejected by chi2 +425 to +2600 (SDSS).
- Fitter control: 47 SDSS DAs, mine minus Kepler logg -0.004, scatter 0.033. Of 41 usable with logg>8.25, only J1608 and J1012+1427 are >0.5 mag too bright; none is too faint.
- Chance, SDSS: 878 DAs (S/N>=30, 14-45 kK): 21 brighter than predicted by >0.6 mag, 0 fainter.
- Chance, DESI: 3590 DAs. With spectral logg 8.35-8.75 (171 stars), 7 have spectral minus photometric logg >+0.4, 0 have <-0.4. Random error probably explains under one of the three; repeat spectra agree.
- One low-gravity star: logg 8.0 is worse by chi2 186 (J1700 DESI), 363 (J1608 DESI), 698 (J1142 SDSS).
- Magnetic: 0.2 MG worsens H-alpha by chi2 11-48; fields above ~0.2 MG disfavoured.
- Helium: no He I 5876 (EW 0+-0.2 A).
- Line splitting: under ~250 km/s (J1700, J1608), under ~200 km/s (J1142).
- Pair with total <1.4 Msun: none fits J1700 or J1608 in my grid; J1142 worse by chi2 46 even after inflating line errors 5x.

**Velocity question, J1700** (same method, km/s)
- SDSS coadd 48+-6 (Kepler: 47+-5). DESI 88+-12 (DESI team: 111+-23).
- 19 control DAs: DESI minus SDSS = +11, scatter 13. J1700's +40 is a +29 excess, about 2 sigma: **not a significant disagreement**.
- Nine SDSS exposures over 2.2 h: 80, 90, 71, 51, 32, 55, 26, 15, 35 (each +-15-20). Constant: chi2 16.4/8 (p~0.04). Slope -29+-8 km/s/h (3.5 sigma formal). J1608 is flat; 15 control DAs show at most 2.4 sigma.
- A cruder template-free test gave a similar slope for a galaxy on the same plate, so instrument drift is not excluded. **A hint, not a detection.**
- J1608: SDSS 46+-7, 41+-7, 22+-10; DESI 57+-11: consistent with constant.

**4 Prior claims**
- DESI DR1 white dwarf catalogue (arXiv 2609.04314; tables at cygnus.astro.warwick.ac.uk/phsdaj/WhiteDwarfs): J1700 and J1608 **listed, not singled out**. Its full-fit table prints both conflicting gravities. No two-star models were fitted.
- Kepler+19, Gentile Fusillo 19/21: all three listed as single DAs. DR7 (J1608, logg 8.50), DR12 (J1142, 8.375), Vincent 24 (J1608, J1142): same.

**5 Failed or not done**
- SkyServer, SPARCL: connection failures. VizieR gave no rows for Kepler 21 or Genest-Beaulieu 19 (catalogue id guessed): unchecked, not absent.
- Amorim (DESI) gravities not obtained. 3D/NLTE effects untested. Only 47 of 205 planned control spectra downloaded.

**6 Probability** (a) real, over-massive unresolved pair: J1700 0.88, J1608 0.88, J1142 0.82. Close enough to merge: unknown. (b) unreported as pairs: ~0.75.

**7 Corrections to the hunter**
- J1700 also has a DESI spectrum (not noted).
- Twins are not required: unequal pairs fit equally well. Period unknown: no merger claim.
- J1012+1427 (3888062923305972352; logg 8.72, 0.6 mag too bright) may be a fourth case; S/N 33, not vetted.
