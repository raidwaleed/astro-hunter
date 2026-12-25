# qpe notes (started)
- Catalogue: 5XMM-DR15 per detection via XSA TAP (xsa.v_epic_source_cat), 6247 detections chi2prob<1e-3 at |b|>12; soft, non-stellar, non-nearby-galaxy cut -> 1163 detections of 947 sources (cand.pkl).
- Light curves: XSA AIO SRCTSR per source (dl.py) -> lc/*.npz 250 s bins, soft 0.2-2 / hard 2-12.
- Peak-finder (an.py/scan.py) recovers GSN069, RXJ1301, eRO-QPE1,2,3,4, J1231 QPO as controls. Gaia via IRSA upload removes stars (708/947).
- Not leads: J1255-0432/J1250-0354 = Jupiter field moving target (July 2017); J122939 = RZ2109 in NGC4472; J1242+3232 = NGC4631 SSS (known).
