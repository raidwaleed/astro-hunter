# L2P: TIC 401319657, prior claims

**1 VERDICT: survives.** I found nobody who has reported the 2023 TESS transit or the 2017 Gaia dip as a transit. One of the two 2017 points is in an official DR4 table, but only as an unexplained outlier.

**2 Numbers re-derived** (DR4 epoch photometry fetched afresh; percent from median, 81 transits; hunter's value in brackets)
- BTJD 914.931: G -1.70+-0.19 (-1.70+-0.19), RP -1.93, BP -2.75.
- BTJD 915.107: G -1.90+-0.11 (-1.90+-0.11), RP -1.68, BP -0.03.
- BTJD 915.181: G -0.23+-0.13 (-0.23+-0.13), RP -0.31, BP -0.74.
- I did not re-fit the TESS transit (outside this check).

**3 Tests, control, boring explanations**
- Star is not a TOI or CTOI; the nearest entry in the full ExoFOP TOI (8,198) and CTOI (5,139) files is over 1 degree away.
- No VSX variable within 150 arcsec. Control: the same query returns RR Lyr at its own position. A catalogued eclipsing neighbour is therefore not the explanation.
- NED has only the WISE source, no notes.
- **Weakens the Gaia part:** three other visits are nearly as low in G: BTJD 21.19 (-1.54), 48.68 (-1.30) and 48.75 (-1.26), with RP -1.0 to -1.3; 72.4-72.5 is at -0.8. This looks like slow variability in 2014-15. The 2017 pair still differs, because it recovers 1.7% within 1.8 h and the visits 15 d earlier are at -0.3%. Low points alone are not rare in this star.

**4 Prior claims**
- [Gaia DR4](https://gea.esac.esa.int/archive/) `vari_rotation_modulation`: **listed, not singled out.** Its `outliers_time` includes 2717.6073 (BJD-2455197.5), which is BTJD 915.107, the second dip point. It is one of six outliers; the other five are not dips (G -0.4 to +0.2). The first point (914.931) is not flagged. The star is in none of the other 20 DR4 result tables checked, including `gaia_exoplanet_candidates`, `vari_planetary_transit` and `vari_eclipsing_binary`.
- [Green+2023](https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/MNRAS/522/29) ellipsoidal search (J/MNRAS/522/29/table2): **listed, not singled out**; an all-targets row with score 0.
- [ExoFOP](https://exofop.ipac.caltech.edu/tess/target.php?id=401319657): page exists, no TOI, CTOI, files, spectra or imaging.
- **None** (TIC and Gaia id searched):
  - [Salinas+2026](https://arxiv.org/abs/2610.24882) single-transit tables. They cover sectors 27-60 only, so sector 64 was never searched.
  - [EXOVEIL](https://arxiv.org/abs/2606.02778), [2612.03385](https://arxiv.org/abs/2612.03385), [2612.15775](https://arxiv.org/abs/2612.15775) text. The DR4 transit search covered G<15, so this star was within its magnitude limit but is not listed.
  - Gaia DR4 dip catalogue [v1.0.1](https://zenodo.org/records/25384688) (46,337 stars) and [v2.0](https://zenodo.org/records/25581101).
  - [Zenodo 24436260](https://zenodo.org/records/24436260): its target and candidate tables (517 single/duotransits); rest of the 583 MB package not opened.
  - About 50 other Zenodo records, opened and searched inside, including single-transit and DR4 + TESS lists. Zenodo search on the identifiers: zero hits.
  - GitHub archives present in `zen_shared`: eumemic/exoplanets, macrogrants/skydex, gaia-orbit-transits, saliou33/tess-longperiod-transits, monohunter and others. One string hit in eumemic was digits inside an unrelated number.
  - Seven web searches and nine arXiv title/abstract searches.

**5 Failed or not done**
- Planet Hunters TESS Talk: my query returned 404. Volunteers may have flagged the dip there; this is the main gap.
- GitHub pages and code search refused (403). Not checked: guillochon/gaia-dr4-deep-dimming, YourKey/gaia-dr4-anomalies, Frostbyrne/gaia-dr4-boyajian-analogues, wintermute422, slopdealer. The first is directly relevant.
- Zenodo 25619780 (707 MB), a 313 MB artefact table of the dip catalogue, and its v2 star cards/reports: not opened.
- SIMBAD and TNS not checked. No complete QLP single-event list was found to search. ADS full text not searched; the hunter's exclusion of TEQUILA and TESS Ten Thousand was not repeated.
- Private team target lists cannot be checked.

**6 Probability**
(a) real as described: 0.8 for the TESS event (hunter's evidence, not re-tested here); 0.6 that the 2017 dip is the same object.
(b) unreported: 0.85 in public lists and papers.

**7 Wrong or overstated in the hunter's text**
- "Only the claimed points are transit-like" needs the caveat above: another consecutive pair (48.68/48.75) is low by 1.3% in G and 1.0% in RP.
- "Ordinary spot rotation" is too strong: DR4 gives no best period (NaN), and the segment periods disagree (39.1, 9.9, 0.97, 5.9, 6.2, 2.7 d).
- "Only in vari_rotation_modulation" is right, but the table's outlier flag on the 2017 point was missed.
