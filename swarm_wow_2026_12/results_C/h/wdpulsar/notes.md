# wdpulsar notes
Known systems in DR4 vari_summary: AR Sco sfov .50 abbe_gccd .13 abbe_gfov 1.15 mabbe .25; J1912 .37/.14/1.26/.37; J2306 .33/.27/1.28; 
Cut: between MS & WD, std_dev G FoV high, mean per-FoV Abbe low, + X-ray + radio + W1W2 excess
Prior search: Pelisoli+2025 2505.04693 (56 cands), review Buckley 2609.27543
Gaia box query (gaia_source only; join with vari_summary times out at 60 s): c/*.csv, c2/*.csv (dense chunks, poe>7,G<19.5); sel.py -> sel.csv; xr.py cross-match through VizieR CfA lists
LoTSS DR3 match: 47 at 0 shift vs 9,10 shifted (3"). Many are AGN-like (pm~0, poe~4). Look at 136349818485565312, 1956566510538468224, 2130412016291859840
KEY STAT: abbe_mag_g_fov>0.95 & abbe_mag_gccd<0.3 & |skew| small recovers AR Sco,J1912,J2306. New look-alikes: 4223502720986764672 (302.8994,-2.2279, G18.5, bp_rp1.71, mabbe .46), 6265220669018428672 (235.674,-14.897, G17.8, 1.88). Next: epoch phot, periods, literature
17:50+ resumed after ~11 h pause. Sibling hunters (x_wdpulsar, x_wdpskeptic, x_wdpmain) already found P=244.2175 s in 4223502720986764672. Now: blind ZTF spin search over the wider look-alike list (zspin.py).
My own blind ZTF search (zspin.py, SNAD): 4223502720986764672 -> 244.2175 s, power .242, next .033 (its harmonic), permutation null .024. AR Sco itself not recovered with 362 ZTF points (method blind to some).
lead checks (mine): 244.2175 s top in g, r alone; halves 244.2174/244.2177. 4819246398975823360 = bright galaxy nucleus, rejected. 4323038622449845120 81 s = not repeated in halves, noise. 1956566510538468224 = Gaia18aya dwarf nova with LoTSS 0.91+-0.12 mJy 0.73" (chance ~0.2 expected in sample).
zspin: 110 stars scanned; blind recovery of J2306 (92.18 s) and lead 244.2175 s. New to check: 2151537856610343040 (965.70 s, .0102 vs null .0058), 1344210865410484992 (690.28 s, .0118 vs .0089)
2151537856610343040 (1590.0 s = 5th harmonic of 2.2083 h) and 1344210865410484992 (1358.9 s = 6th harmonic of 2.2648 h): orbital harmonics, rejected. FINAL: one lead, 4223502720986764672.
