# lensedsn notes (start 07:22 UTC)
Plan: lens lists (lenscat 32,838 + VizieR + repo) x ALeRCE TAP (ZTF+LSST objects), BTS, Gaia DR4 alerts, 5"; null = +1'.
Failed so far: SLED 403; J/ApJS/274/16 (Storfer), J/PASJ/70/S29, J/ApJ/744/41 BELLS not in the VizieR mirror. TNS not tried by script (blocks robots).
07:35: 33,467 unique lenses/lens cands/clusters (lenscat 1.1.3 incl. Storfer, MLD(Moustakas), Talbot + VizieR + repo). ALeRCE TAP 5" match: 1,781 objects (1364 ZTF, 417 LSST); null +1': 833 rows. >=4 nights: 286 real / 24 null. Transient-like cut (cls.py): 62 real / 2 null.
Controls: SN 2025wny recovered by lens match (ZTF25abnjznp 3.6"). SN Zwicky recovered by BTS overluminosity (M=-22.8) not lens match (lens not in list). iPTF16geu is pre-ZTF: not recoverable here.
BTS: 11,948 objects x lenses: 6 match, null 0,0; all 6 normal/faint at host z. SN2026bhr (BTS z=0.6, M=-24.5): light curve has i-band 2nd peak ~30 d and unstretched Ia width -> z typo for ~0.06, dropped.
Gaia DR4 alerts: 5,900 with gaia_source match; 3 lens matches, null 0.
07:39 Best lens-match object: ZTF24abdiwiy (33.83208 -22.61510), peak g 18.08 Aug 2024, 2.6-2.9" from DESI-033.8313-22.6154 (Huang+21 grade C, zph 0.39). SN-like (g-r 0.05 -> 0.6 in 25 d). But 1.9" from a blue dwarf galaxy (g 20.96, g-r 0.28) = likely host at z~0.07. SALT2 fits (fit.py): z 0.1 chi2 59/15, z .35 49/15, z>=0.4 needs c<-0.28 (unphysical). Control SN Zwicky fit OK. LSST matches at cores: reliability 0.2-0.35 = subtraction residuals.
