# L6P: prior claims, TIC 311388751 (Gaia DR3 = DR4 264095786684872448)

**1 VERDICT: survives (as unreported), with a correction.** I found no source that describes these dips or singles the star out. But the hunter's "not found anywhere" is wrong: the star is a row in one public December 2026 GitHub sample of Gaia DR4 stars with dips.

**2 Numbers** (cross-check only; light curves were not re-reduced)
- ALeRCE corrected alert magnitudes: g 14.002 (MJD 58505.21), 14.185 (58534.16), 14.085 (58538.17). The hunter has 14.185 on 58534.16: agrees.
- Gaia dip in the GitHub table: 0.173 mag. Hunter: A_G 0.169. RUWE 1.605 against 1.61.
- Later alerts: r = 13.161 and 13.144 (59269.32), 13.169 (60306.27), against r about 12.95-13.05 in other alerts, so roughly 10-20% low.

**3 Tests**
- Searched every id (Gaia, TIC, two ZTF names, 2MASS/WISE forms) inside the shared Zenodo/GitHub downloads (281 zips plus loose files) and 9 further GitHub projects. Also searched by position. PDFs in the shared folder, images and most parquet files were not searched.
- Controls: VSX and ASAS-SN II/366 return KIC 8462852 correctly; both return no row here within 10".
- Boring explanations: no prior claim makes the star an eclipsing binary, young star or known variable. The alerts themselves are weak evidence: many have low real/bogus scores (0.09-0.74; the deepest, 58534.16, has 0.50), and in 2025-26 a third object, ZTF22aajhhsk, has brightening alerts offset 0.8-2.8", which look like subtraction residuals.

**4 Prior claims**
- **Listed, not singled out:** [YourKey/gaia-dr4-anomalies](https://github.com/YourKey/gaia-dr4-anomalies), `data/allsky2_meta.csv` (5,229 stars with a Gaia dip >0.15 mag and >8 sigma) and `data/ir_steps2_meta.csv` (dip 0.17267609). It was an input to a NEOWISE brightening search; score -0.92, rank 3,321 of 3,843, so no infrared signal. The README does not name the star, its colour, the ZTF dips or their repetition.
- **Automatic broker records, not singled out:** [ALeRCE](https://alerce.online/object/ZTF19aadwkbi) stamp classifier "variable star" (0.66-0.70); [Lasair](https://lasair-ztf.lsst.ac.uk/objects/ZTF19aadwkbi/) "Variable Star" by catalogue match, and "probably not reported to TNS"; ANTARES ANT2019zgwkg with only generic tags, not "dimmers"; Fink "Unknown".
- **None:**
  - Papers: Tzanidakis+2025 ([2508.03964](https://arxiv.org/abs/2508.03964)): all 81 positions, from the copy in the YourKey project; nearest is 3.5 deg away. Text of ASAS-SN big dippers (2507.19594), broker technosignature search (2506.14744), Schmidt second list (2111.01208), TESS dippers (2209.03379), 2507.03080.
  - Zenodo: 25384688 v1 and 25581101 v2 (tables and zips), 25104247, 23848518, 25142129, 24943347, 25390771; name searches gave 0.
  - GitHub: Frostbyrne (Boyajian analogues, fading stars), Ryze-ai, wintermute422 (Sun-like stars within 100 pc, so this star is out of range), guillochon/gaia-dr4-deep-dimming, rpinho (two), slopdealer (two), two ronak14p projects.
  - Catalogues: VSX (18 Oct 2026), ASAS-SN II/366, ATLAS (Heinze+2018), Chen+2020 ZTF, ExoFOP (no TOI/CTOI), Gaia alerts CSV (its newest rows appear to be from January 2025).
  - Gaia DR4 tables, asked one by one, all 0: eclipsing binary, YSO, short timescale, planetary transit, rotation modulation, two-body orbit, astrometric acceleration, science alerts.

**5 Failed or not done**
- TNS (403), VSX website (bot page), SIMBAD (offline), NED (connection reset).
- All-catalogue VizieR cone did not answer in time.
- preprints.org 202611.3056 blocked; its contents are unknown.
- Journal version of the Tzanidakis table not opened. First Schmidt list (2019, ApJL 880 L7) not checked: not in the VizieR mirror and the paper was not read.
- Remaining Gaia DR4 result tables not queried. Complete repository lists of ronak14p, Ryze-ai, guillochon and rpinho not obtained.
- No ADS full-text search. Private broker watchlists cannot be seen.

**6 Probability**
(a) Real as described: 0.7 (hunter 0.8; I did not test the light curves).
(b) Unreported as a dipper: 0.85. Absent from every public list: 0, given the GitHub row.

**7 Wrong or loose in the hunter's text**
- "Already listed" omits the YourKey project.
- "Unclassified by ALeRCE": there is no light-curve class, but the stamp classifier says variable star.
- "Quiet since" early 2020 is not settled: the r alerts at 59269.32 and 60306.27 are low by a similar amount, 1037 days apart. The hunter flags both but leaves the second unchecked. The data checker should resolve them.
- A third alert object at this position, ZTF22aajhhsk, is not mentioned.
