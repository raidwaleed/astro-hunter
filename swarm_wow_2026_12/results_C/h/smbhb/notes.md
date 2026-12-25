smbhb started
Plan: vari_agn x vari_classifier_feature low-freq LS peaks (q2.py) -> sel.py (colour-confirmed, epoch phot) -> DRW dlnL rank (drw.py) -> ZTF independent test at Gaia ephemeris w/ scrambled-period control.
HIT: 303369384255462912 P~245d dl=45.7 Gaia+ZTF agree, but in M33 field (check star/LPV blend). see joint.csv
M33 hit = J013459.47+303701.9, known B[e] supergiant / Fe II star in M33 (Gaia calls it quasar). P=245 d in Gaia+ZTF; check if period published.
M33 star: P=244.7(+-0.8) d, dl=44; phase of max agrees in PS1 2010-14 (0.579+-.021), UIS V<2018 (0.62+-.03), Gaia (.561+-.02), ZTF g .577/r .534; amplitude ~0.1-0.2, larger in g. Hartman 2006 (id 210675) lists variable, no period. files m33.py m33.png uis.txt ps1.csv
M33 sims: obs dl 45.8 vs max 12.8 of 1500 DRW sims.
More hits (joint.csv): 369033971010728320 P=88.87 dl=75 in M31 (star), 1283422062971952768 QUASAR? P~590 dl=32.6 6.8 cycles (best true quasar), 
QSO SDSS J145007.23+315050.6 z=0.330 DR4 1283422062971952768 P=591(580-592) dl=32.9; sims 2500 max 14.9; PS1 2010-14 phase .858 vs Gaia .885, ZTF .92 -> coherent ~9.7 cycles 2010-2025. M31 88.9d object = known LAMOST J0041+3948 T2 Cepheid (2601.02960).
QSO: PTF 2009-13 phase .913+-.026 (pred .90); PS1 .858; NEOWISE W1 phase .08 (lag ~0.17 cyc ~100 d). See pre.py
leads: M33 sgB[e] 244.7 d; QSO J1450+3150 588 d. figs best.png
