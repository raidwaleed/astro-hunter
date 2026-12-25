# hstvar notes
- HSC v4 (30 Jun 2026; data to Mar 2026) reachable: vo-tap mast_catalogs, hsc4.sum_aper_2/detailed_catalog. v3 HCV: vo-tap hsc. 100k row cap.
- hcv_amp.csv: all HCV filter rows amp>1.5 (17246). hcv_j.csv: those flagged variable.
- v4amp_<filter>.csv: whole v4, amp>2 in same filter.
- Cut A (v4b.csv/ampk.csv): same source, same filter, amp>1.8, F814W only so far (F606W gives 504).
- Cut B (cand4.csv, vet.csv): bright one-visit sources where neighbours have >=3 visits.
- cut.py: cutouts from public S3 bucket stpubdata by byte range, works. Controls recovered: NGC300-OT, SN2013dy, SN2003gd...
- Cut B false positives: ACS two-dither column cosmic rays/hot columns (2004 j8ph*, 2002 j8d6*), bleed trails, PM stars.
- LEAD B1: 170.04795 +12.96546 (M66 field) 2014-02-08 real PSF in 5 WFC3 filters 24.98/23.42/22.52/22.45/22.17 (275,336,438,555,814 AB); absent 2013-11-28 (>27.0 F555W) and 2009, 2019. On edge of a background spiral: nova in M66 or SN in background galaxy.
- NGC3621 169.56786-32.78397 = PM star (1.7" in 21 yr). M74 2021 = cosmic rays. GOODS 2002-03 hits = published GOODS SNe. M85 OT2006, SN2018ivc, SN2009hd, AT2019krl, SN2020jfo etc recovered (controls).
