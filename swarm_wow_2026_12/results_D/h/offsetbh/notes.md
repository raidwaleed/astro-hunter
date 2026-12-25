# offsetbh notes
Idea: DR4 epoch astrometry + epoch photometry: regress along-scan residuals on (1/F) x scan direction -> separation vector between varying nucleus and constant light (host centre or 2nd nucleus). Null = shuffle flux among transits.
2612.07042 (Liao+) did ICRF3 3113 AGN, smooth accelerations only, no flux regression.
sel.py -> qso.csv (qso_candidates G<18.7 join gaia_source)
KEY: gaiadr4.nss_vim_fl (3775 variability-induced movers) = DPAC flux/photocentre regression. x qso_candidates = 17 (vim.csv). acc x qso = 1567 (acc.csv).
Epoch datalink ~50 s/source right now: only dozens feasible.
VIM x qso: all 17 are stars (plx). acc x qso: 0 with zero parallax.
g_mag in EPOCH_ASTROMETRY is constant -> need EPOCH_PHOTOMETRY. pick.csv 965 jitter quasars (12+ of 48 sky slices), p2.csv 653. m1.png montage: many are host galaxies. #17 230.102+21.199 (z1.5) elongated double; #21 127.981+11.446 point-like jitter.
fit.py works on ep/+ph/ (epoch astrometry+photometry). First 8: flux-photocentre vector signals in 1311567877011972608 (S=40), 793599631477620992 (S=32), 862085393272651904 (S=36,p.02). Low-z hosts => dust/host asymmetry is the boring cause.
LEAD CAND A: 1311567877011972608 = SDSS J164819.0+302211 z=0.1022 broadline; tidal tail to S; K=(+2.8±1.7,-14.9±2.4) mas flux-correlated, excess noise 2.9 mas.
LEAD CAND B: 1214124621072141952 J1520+2111 z=1.504 resolved blue double in LS.
