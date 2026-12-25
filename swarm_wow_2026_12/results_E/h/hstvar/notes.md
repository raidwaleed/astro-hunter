# hstvar notes
- HSC v4 (30 Jun 2026; data to Mar 2026) reachable: vo-tap mast_catalogs, hsc4.sum_aper_2/detailed_catalog. v3 HCV: vo-tap hsc. 100k row cap.
- hcv_amp.csv: all HCV filter rows amp>1.5 (17246). hcv_j.csv: those flagged variable.
- v4amp_<filter>.csv: whole v4, amp>2 in same filter.
- Cut A (v4b.csv/ampk.csv): same source, same filter, amp>1.8, F814W only so far (F606W gives 504).
- Cut B (cand4.csv, vet.csv): bright one-visit sources where neighbours have >=3 visits.
- cut.py: cutouts from public S3 bucket stpubdata by byte range, works. Controls recovered: NGC300-OT, SN2013dy, SN2003gd...
