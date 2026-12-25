# L9P: prior-claims check, J1700+4224, J1608+0745, J1142+2201

**1 VERDICT: survives (as unreported), with one weakening.** I found no paper or list that singles out any of the three as a double degenerate, overluminous or massive binary. However, the gravity-parallax mismatch the lead rests on has sat in published tables since 2018-2019, and Tremblay+2019 says many such outliers could be unresolved pairs, without naming stars.

**2 Published gravities** (spectroscopic, unless marked phot/joint)

| Source | J1700 | J1608 | J1142 |
|---|---|---|---|
| Kepler+2019 (hunter's input) | 24660 K, 8.480+-0.012 | 23216, 8.499+-0.013 | 17087, 8.385+-0.010 |
| Tremblay+2019 | 25292, 8.439+-0.019 | 23921, 8.478+-0.029; 24226, 8.455+-0.022 | 17560, 8.403+-0.015 |
| Anguiano+2017 | 25595, 8.42 | 23613, 8.43 | 17505, 8.29 |
| Kleinman+2013 | - | 23162, 8.50 | - |
| **DESI DR1, Swan+2026** | **25400, 8.51+-0.05** | **23357, 8.57+-0.04** | not in catalogue |
| DESI phot | 8.00 | 8.06 | - |
| DESI joint (adopted there) | 8.06 (0.67 Msun) | 8.13 (0.70) | - |
| Gentile Fusillo+2021 phot | 7.94 (0.60) | 8.00 (0.63) | 7.69 (0.46) |

DESI is a different instrument, reduction and fit: independent support for the high gravities of J1700 and J1608. The SDSS rows largely share spectra.

Excess light from Tremblay's spectroscopic parallaxes against Gaia DR3: J1700 0.64+-0.05 mag, J1608 0.63+-0.07 and 0.52+-0.06 (two spectra), J1142 0.81+-0.05 (formal errors). Hunter: about 0.75 for all; equal twins give 0.753.

**3 Control**
DESI DR1 DAs, S/N>20, parallax S/N>20, 14-45 kK (n=1859): spectroscopic minus photometric log g has median +0.04, scatter 0.08. Of 172 with spectroscopic log g >8.35, 156 agree within 0.2 and 10 exceed +0.4. J1700 and J1608 are among those 10. Rare, not unique. Several others also disagree in temperature; J1700 and J1608 agree within about 600 K, which favours the hunter's reading.
The boring explanation, shared model error in log g, is not supported by this control. I did not test magnetism or fit two-star models.

**4 Prior claims**
- [Tremblay+2019](https://arxiv.org/abs/1811.03084), VizieR J/MNRAS/482/5222: all three **listed, not singled out**, with both parallaxes side by side. Text: many outliers "could be" unresolved pairs; "likely" is said only of the cool overluminous sequence.
- [Genest-Beaulieu & Bergeron 2019](https://arxiv.org/abs/1901.01857): same method on 2236 SDSS DAs. The few candidates it names are not ours. No per-star DA table found, so membership is unknown.
- [DESI DR1 catalogue](https://arxiv.org/abs/2609.04314), [tables](https://cygnus.astro.warwick.ac.uk/phsdaj/WhiteDwarfs/Tables/): J1700, J1608 **listed** as plain DA, one exposure each, no variability test. Paper says no two-star fits were tried.
- Listed as ordinary DA: Kepler+2019, Kleinman+2013 (J1608), Anguiano+2017, Gentile Fusillo+2015/2019/2021, Vincent+2024, Gaia synthetic photometry, Montreal database (J1608 = WD 1606+078).
- **No hit** in paper text/source: DBL I and II, the 49 pc super-Chandrasekhar paper, Jiang+2025 (DESI EDR), SDSS-V DR19 binaries, DB search 2611.35579, ELM VIII and IX, Gemini snapshot survey, 2611.08736, Gaia DR4 papers 2612.36286, 2612.22381, 2612.39784, 2612.30798, 2612.15890. Many print only part of their target lists.
- **No hit**: CloseDWDbinaries (18 Dec 2026, all rows), shared Zenodo/GitHub files (unzipped text only), Zenodo search by id.
- Gaia DR4: none in any nss_*, candidate or specific variability table. J1700 is only in the general variability tables, class "WD" (0.998): a generic label, not a binary claim.

**5 Failed or not done**
- VizieR gave no rows for SPY (J/A+A/638/A131) or J/MNRAS/468/2910; I did not verify either id, so SPY and Breedt are **unchecked**. Badenes/Maoz/Hallakoun target lists, VSX, SIMBAD, NED, ExoFOP not checked.
- J1700 vari_summary details: query timed out.
- DBL full observed/target lists: only what the papers print.
- No spectra re-measured; total masses not re-derived.

**6 Probability**
(a) real as described (pair, total >1.4 Msun): J1700 0.6, J1608 0.6, J1142 0.45 (no DESI check); judgement. (b) not singled out before: 0.9 each. Truly absent from published tables: 0.

**7 Hunter's text**
- "Exactly equal-twin" is too strong: Tremblay's fits give 0.5-0.8 mag.
- P(>1.4)>0.999 depends on the log g scale and on assuming a pair; do not quote it as confidence in the binary.
- Say "not singled out", never "not listed".
- J1608 RV: the DESI catalogue gives 69+-18 km/s, hunter 53.7+-6.5; consistent. J1700: DESI 111+-23 against SDSS 47+-5 (Kepler), about 2.7 sigma. Hunter does not mention it. Worth re-measuring; not evidence of motion yet.
