# wdpulsar notes
Known systems in DR4 vari_summary: AR Sco sfov .50 abbe_gccd .13 abbe_gfov 1.15 mabbe .25; J1912 .37/.14/1.26/.37; J2306 .33/.27/1.28; 
Cut: between MS & WD, std_dev G FoV high, mean per-FoV Abbe low, + X-ray + radio + W1W2 excess
Prior search: Pelisoli+2025 2505.04693 (56 cands), review Buckley 2609.27543
Gaia box query (gaia_source only; join with vari_summary times out at 60 s): c/*.csv, c2/*.csv (dense chunks, poe>7,G<19.5); sel.py -> sel.csv; xr.py cross-match through VizieR CfA lists
