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
CAND B dropped: companion 1.18in has pm (-2.1,-6.2) => star. A: K only 15 mas=28 pc, tidal/dust asymmetry likely.
LEAD CAND C: J0823+4353 double nucleus: 916413362312824064 G17.1 z=.1824 QSO + 916413362313609472 G18.42 at 3.43" (10.5 kpc), DR4 quasar class, pm 0; tidal host. check if known dual.
#25 747374169779853568 companion = star (pm -4.9).
C image: two nuclei in a common tidal host (LS dr9 residual). XP_SAMPLED datalink gives HTTP 500.
C: DR4 epoch photometry: BOTH nuclei vary (G 16.89-17.41, 18.18-18.65) with different patterns => two AGN. Need z of B: MEAN_SPECTRUM_XP (name from astroquery source).
xp.png = calibrated XP of both (gaiaxpy 3.0 in ./v).
C XP: A broad Ha at z=.182; B shows weaker (x0.2) broad bump at same wavelength 775nm on blue continuum -> same z AGN, or A light leaking into XP window (3.4in sep). Host common tidal.
C: Gaia: in-visit scatter .015 mag; chi2 A 5203/33, B 5717/33 dof; Spearman(A,B)=-0.33 -> independent variability, no scan-angle dependence (std .142->.127 after harmonics). Milliquas lists only A. Star excluded. Open: B at z=.182 or background z=.533 (QSOC)?
J1648+3022 (1311567877011972608) DROPPED: sign of Ky flips with number of scan harmonics and between halves => scan-angle artefact of extended host.
C z-fit of XP inconclusive: z=.182 vs .55 (chi2 431 vs 336/252, A itself 421-464). GravLens lists pair as 2-component system (not singled out). 8 papers full text: 0 hits.
