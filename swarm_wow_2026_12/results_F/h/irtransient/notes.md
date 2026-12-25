# irtransient notes (started 07:21 UTC)
Plan: HECATE (<200 Mpc) galaxies x VarWISE ext (IRSA varwiseext) + direct neowiser_p1bs_psd for IR-luminous subset; per-visit binning.
- 07:36: IRSA TAP very slow (TAP upload ~0.1-0.25 src/s, many resets). VarWISE.tbl fully streamed (1,918,082 rows), 1306 within 30" of a HECATE galaxy (v.csv). run_tap.py = TAP LCs for candidates; run_s3.py = NEOWISE parquet on S3 (all 11 yr) for pixels rich in IR-luminous (logLTIR>43.8 erg/s) HECATE galaxies.
- Comparison lists: Wang+2026 (2601.22309, 99 flares CLU), Masterson 2024 (18), Majumdar 2026 (2612.10806), Jiang 2021, Upadhyayula 2609.01421, unTimely Variable Sources (Zenodo 19428654)
- 07:41: search.py cut: >=3 consecutive 6-mo visits >2.5 sigma in both W1,W2; dW1>.08,dW2>.12; >=3 quiet visits before; decay longer than rise. Controls recovered: WTP17aamoxe, WTP15acbuuv (TAP), VT J1548+2208 (via VarWISE). WTP14adbjsh cannot pass (peak 2015, <3 NEOWISE visits before): limit of cut. Null shuffled 0/0/0, inverted 0 so far (~1200 obj).
- P3388425 (248.016+39.609) = Gaia19aiw / ZTF18acwyvet optical transient -> not a lead.
- 07:47 leads under check (flare fading since before 2014): V0935 PGC252935 176.949-73.924; V0247 PGC2455498 260.022+53.951; V0630 PGC31715 159.929-0.708 (Sy2). V0921 = AGN turn-on optical variable, rejected
- 07:51 P55000 = AT2019aalc (known repeating flare) blind recovery. Leads: V0168 PGC1464292 226.8369+14.6788 (flare 2021.5-2024, no ZTF alert), V0247 PGC2455498 260.0220+53.9510 (dW 1.25/1.76, rose 2011-2013; AllWISE 2010 visits quiet 13.54/13.33), V0630 PGC31715 159.9288-0.7079 Sy2 (rose after 2011-01). V0935 2010 already elevated -> AGN-like.
- Null tests: main cut shuffled 0-2, inverted 0-3; early tier inverted 6, reversed 7 of 6760.
- 07:58 V0168 centroid moves ~1.05in NE during flare -> off-nuclear/passing source? testing. New: P84696 239.431+27.465, P2447040 196.574+53.652, P84444 227.485+7.882 (final LC set 9700 S3 + 153 TAP)
## FINAL (08:01)
Searched: 9700 HECATE/VarWISE/Wang26 positions via S3 (91 of 12288 pixels) + 153 VarWISE-preselected via TAP (of 413 planned). VarWISE full 1.92M x HECATE 205k -> 1306 pairs.
Main cut real/shuffled/inverted/reversed: S3 4/0/0/11; TAP 10/0/3/10. Early tier 19 vs 1/7/7. (reversed count mostly = real flares, not a clean null)
Blind recoveries: AT2019aalc, Gaia19aiw, P84696 = SDSSJ1557+2727 (MIRONG/Flaires), WTP17aamoxe, WTP15acbuuv, VT J1548.
WTP14adbjsh not recoverable by main cut; Arp299-B not checked. AT list from TNS not checked (blocked). WTP full list unpublished.
Leads: 1) P2447040 2) V0247 3) V0630. V0168: centroid moves ~1.05" NE while brightening -> blended other source, unresolved.
