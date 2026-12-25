# ydwarf notes
- SPHEREx paper 2611.37777 (27 Nov 2026) covers |b|>10 down to W2 limit, no motion. So: (1) |b|<12 CatWISE W1-W2>1.7 with PM (plane_raw.csv), (2) Euclid DR1 footprint CatWISE W1-W2>1.9, W2<17, any motion, + Euclid Y/J/H (euclid_raw.csv).
- em.py/sel.py: CatWISE red + Euclid (J-H~-0.5, VIS-J>3, offset = PM*9.6yr) recovers known T7-T9 cleanly, colours cluster tightly. Good so far (first 9 cones): J183251.18+663630.0 J-W2(Vega)=4.77, J053206.74-440019.3 4.59.
- eq.py: reverse search: Euclid methane colours over whole DR1, then CatWISE small cones.
- jn.py result (28 cones, ~55% of DR1): 67 real vs ~1 in 1-2' shifted nulls. Best unlisted (check): J052346.40-545314.3 (J_E-W2 5.07, PM .53), J024615.03-462648.5 (5.32), J030820.35-385201.2 (5.42), J094834.98+692622.4 (5.16), J031836.34-593947.6 (4.88, PM .55), J021621.35-494226.3 (4.18, W1-W2 3.39, PM .65)
- calibration knowns: T8 4.07-4.5, T8.5 4.35-4.39, T9 4.54-4.95 in J_E(AB)-0.92-W2
- J0246 in Schneider+2026 (BYW); J0523 in Meisner+2020 (CWISEP, ch1-ch2=2.37); J0216 in Kirkpatrick+2024 20-pc table; J0302 known Y0 (jw=6.02). Added checks: SPIFF table, UltracoolSheet, BYW Table1.mrt.
- Final (43 cones, 7953/10925 tiles): 95 real vs 0-3 (jw>4: 44 vs 0-3) shifted. Leads: J0308-3852 (5.42), J0948+6926 (5.16), J0318-5939 (4.88, pm .41). J1810+7223 5.00 but W2 centroid pulled to galaxy pair -> near miss. None securely <400K/<20pc.
- Plane: 25 slices of 5 deg; all survivors nebular/blends (J0125+6307 unresolved).
