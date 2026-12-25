# ydwarf notes
- SPHEREx paper 2611.37777 (27 Nov 2026) covers |b|>10 down to W2 limit, no motion. So: (1) |b|<12 CatWISE W1-W2>1.7 with PM (plane_raw.csv), (2) Euclid DR1 footprint CatWISE W1-W2>1.9, W2<17, any motion, + Euclid Y/J/H (euclid_raw.csv).
- em.py/sel.py: CatWISE red + Euclid (J-H~-0.5, VIS-J>3, offset = PM*9.6yr) recovers known T7-T9 cleanly, colours cluster tightly. Good so far (first 9 cones): J183251.18+663630.0 J-W2(Vega)=4.77, J053206.74-440019.3 4.59.
- eq.py: reverse search: Euclid methane colours over whole DR1, then CatWISE small cones.
