# wdtess notes (white dwarfs with dips)
- plan: DR4 WD cut -> epoch flux stats (skew, min, pc05) -> epoch photometry -> ZTF/TESS confirm -> claims
- Gaia TAP anon: 60 s execution cap, 50k rows. So WD list = Gentile Fusillo 2021 (J/MNRAS/508/3877) Pwd>0.75 G<20: 211,779; DR4 stats joined by id.
- Known competitor lists: github YourKey/gaia-dr4-anomalies, guillochon/gaia-dr4-deep-dimming, ChristianJair27/white-dwarf-planet-search (TESS BLS, 100 pc G<17), van Roestel 2609.08923, Bhattacharjee 2502.05502
- FAILED CHECK: GitHub API refused repo access for the 3 competitor repos (session not enabled; add_repo is a connector, not allowed). Only their README pages were read (before the refusal); their data CSVs (wd_cands.csv, RULED_OUT.csv, corroborated_survivors.csv, dr4 tables) were NOT checked.
- KEY: all_source_photometry per-CCD stats are 5-sigma CLIPPED (neg dev never >5.2). Isolated deep eclipses are in phot_g_n_outlier, not in min/skew. Median outlier fraction 0.6%, 99% = 1.9%. Selection = excess n_outlier or neg skew -> epoch photometry.
- 56k WDs with DR4 stats so far (south Dec<-25 G<19.3 + all-sky G<17.2 + some north), 2778 flagged; VSX bulk match done (cvsx.pkl). Method recovers WD J0013-7518 (YourKey github event) at rank 45. Epoch photometry datalink slow (~3-4 min/request): dl4.py ids.txt running.
