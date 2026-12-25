# pulse2 notes
Bucket nasa-heasarc.s3 ; dl.py downloads into dat/. eROSITA-DE DR1 does not cover l=29.5 (l<180). NuSTAR/NICER/Suzaku: no pointing in HEASARC masters (15',6',21').
0656580101: XSA says with_science=false, PPS no events; ODF exists - checking.
Chandra FOV: only 3897(partly chip edge),7579,7580,7582(edge),7583 + HRC 1964 (+11232,11801) cover it. 8163 misses by 47" (no events). XMM 0046540201 PN only; 0602350101/201 MOS1+2 ok, PN in CCD7/8 gap. No XMM detection (cnt.py). Kes75 XMM pointings out of FOV.
Results printed by cnt.py, cx.py
Swift XRT PC 19 pointings 30.8 ks: 15 cts vs 12.5 -> UL 0.60e-3. ASCA 1993,1997,1999: no excess (asca.py). ODF 0656580101 raw MOS: no excess (odf2.py). Next: timing tim.py, flux conversion, raw position check.
0656580101: AX J1845-0258, bright in the next obs at M1 CCD1 raw(325,308), absent in ODF raw events -> filter closed/no sky exposure (XSA with_science=false). NOT usable.
Timing (tim.py): no signal XMM or ASCA. cnt.py exposures are GTI-filtered but events were not -> redo in cnt2.py with own flare cut.
FINAL: no second detection. April 2010 MOS (cnt3.py, 1-8 keV): 92 vs 98.5 bkg, UL .72e-3 on-axis-equiv MOS (~<1/4 of 2009). Chandra 2007 sum (cx2.py) 5 vs 6.0, 19.9 ks, UL .56e-3 (2009: 2.77e-3). XMM 2003 PN 14 vs 10.2.
Only marginal period number: 2003 PN 1-8 keV p=.018 at 8.9785 with 14 cts (10 bkg), one of ~26 tests -> nothing. Alias unresolved by new data.
NuSTAR/Suzaku/NICER/IXPE Kes 75 pointings all 17-20' away: outside FOV. Swift 19 PC, 30.8 ks 15 vs 12.5.
PN event lists deleted for space (xm_*.npz keep the 200 arcsec region); rerun dl.py to restore
