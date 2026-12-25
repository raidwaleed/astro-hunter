# irtransient notes (started 07:21 UTC)
Plan: HECATE (<200 Mpc) galaxies x VarWISE ext (IRSA varwiseext) + direct neowiser_p1bs_psd for IR-luminous subset; per-visit binning.
- 07:36: IRSA TAP very slow (TAP upload ~0.1-0.25 src/s, many resets). VarWISE.tbl fully streamed (1,918,082 rows), 1306 within 30" of a HECATE galaxy (v.csv). run_tap.py = TAP LCs for candidates; run_s3.py = NEOWISE parquet on S3 (all 11 yr) for pixels rich in IR-luminous (logLTIR>43.8 erg/s) HECATE galaxies.
- Comparison lists: Wang+2026 (2601.22309, 99 flares CLU), Masterson 2024 (18), Majumdar 2026 (2612.10806), Jiang 2021, Upadhyayula 2609.01421, unTimely Variable Sources (Zenodo 19428654)
- 07:41: search.py cut: >=3 consecutive 6-mo visits >2.5 sigma in both W1,W2; dW1>.08,dW2>.12; >=3 quiet visits before; decay longer than rise. Controls recovered: WTP17aamoxe, WTP15acbuuv (TAP), VT J1548+2208 (via VarWISE). WTP14adbjsh cannot pass (peak 2015, <3 NEOWISE visits before): limit of cut. Null shuffled 0/0/0, inverted 0 so far (~1200 obj).
- P3388425 (248.016+39.609) = Gaia19aiw / ZTF18acwyvet optical transient -> not a lead.
- 07:47 leads under check (flare fading since before 2014): V0935 PGC252935 176.949-73.924; V0247 PGC2455498 260.022+53.951; V0630 PGC31715 159.929-0.708 (Sy2). V0921 = AGN turn-on optical variable, rejected
- 07:51 P55000 = AT2019aalc (known repeating flare) blind recovery. Leads: V0168 PGC1464292 226.8369+14.6788 (flare 2021.5-2024, no ZTF alert), V0247 PGC2455498 260.0220+53.9510 (dW 1.25/1.76, rose 2011-2013; AllWISE 2010 visits quiet 13.54/13.33), V0630 PGC31715 159.9288-0.7079 Sy2 (rose after 2011-01). V0935 2010 already elevated -> AGN-like.
- Null tests: main cut shuffled 0-2, inverted 0-3; early tier inverted 6, reversed 7 of 6760.
