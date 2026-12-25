# qpe notes (started)
- Catalogue: 5XMM-DR15 per detection via XSA TAP (xsa.v_epic_source_cat), 6247 detections chi2prob<1e-3 at |b|>12; soft, non-stellar, non-nearby-galaxy cut -> 1163 detections of 947 sources (cand.pkl).
- Light curves: XSA AIO SRCTSR per source (dl.py) -> lc/*.npz 250 s bins, soft 0.2-2 / hard 2-12.
- Peak-finder (an.py/scan.py) recovers GSN069, RXJ1301, eRO-QPE1,2,3,4, J1231 QPO as controls. Gaia via IRSA upload removes stars (708/947).
- Not leads: J1255-0432/J1250-0354 = Jupiter field moving target (July 2017); J122939 = RZ2109 in NGC4472; J1242+3232 = NGC4631 SSS (known).
- LEAD A: 5XMM J150343.9-025205 (225.93301,-2.86814; QSO class, G none, W1 16.65) in field RXC J1504.1-0248. LS peak 17.4 ks in obs 0840580101 (2019-08-15) and 18.1 ks in 0840580201 (2020-02-09); sim p 0.013 and 0.03 each alone, same period. j15.py. J2309-0650 = Mars, not lead.
- LEAD A strong: P~17.65 ks in both long obs (indep. LS maxima 17.4/18.1 ks), amp ~40%, 0/600 red-noise joint sims, PN+M1+M2 in phase in obs1, other 30 field sources don't show it. fold.png. Remaining: literature, z, population null.
- J1503: joint sims 1/6000 (sum), 0/6000 (min). Population of 17 non-stellar sources with 2+ long obs: ranks 3rd after J1231 QPO, GSN069; above RXJ1301, eRO-QPE2. Host SDSS J150343.86-025204.7 galaxy z_phot 0.30-0.40. Chandra 5 obs exist: checking (ch.py).
