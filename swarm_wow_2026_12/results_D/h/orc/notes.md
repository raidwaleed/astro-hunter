# orc hunter
Data: LoTSS DR3 6" HiPS JPEG tiles (order 7), ring matched filter (scan2.py), |b|>12. Known list: arXiv 2602.18294 (known.py). Its cut: size>40", tot/peak>10, |b|>20, rms<0.1.
Outputs c2_*.csv (cands) n2_*.csv (negated-image null, 1/6 of cells) d2_*.txt (cells done)
EMU images need CASDA login; not used.
Leads so far (visual): 256.43+17.36 broken ring 3 arcs ~100in diam (best); 332.98+32.85 horseshoe; 343.54+23.17 cluster; 252.45+28.15 arc
Lead 1 256.432+17.363: three arcs R~55", 144MHz ~35 mJy, E+S arcs also in RACS-low/mid. LS DR10 photo-z: overdensity of galaxies z~0.55-0.58; brightest at 256.4480+17.3671 z=0.555+-0.015 on E arc. => cluster at 0.56 w/ relic-like arcs? check cluster catalogues.
Lead A 135.52+45.57: clean ring R~30in, not in 2602.18294 list. Wen24 cluster J170550.0+172030 z=.604 118in from lead 1
ring 135.52+45.57: galaxy z=.395 WISEA J090207.37+453344.4 on SE edge, GMBCG cluster z .378
135.52+45.57 ALREADY REPORTED: github Belzedar94/lofar-dr3-j0902-4534-orc 2026-12-14, skydex PR1532
J1705+1721: circle fit R=58.6", centre E-3 N+8 of 256.432+17.363; blobs 144MHz 9.0,11.8,2.4,2.3 mJy total 25.6+-1.6; galaxies z .5-.62: 7 vs 1.3 exp (<1.3'). Not in: de Gasperin18, chingchang 132 rows, Zenodo 20022649 clusters, skydex, Peyton III. Nearest cluster Wen24 J170550.0+172030 (z .604, 118")
New: 224.88+73.89 perfect small ring R19
J1132+3108 (173.02+31.147) R19 loop, 23.5 mJy, host z=.4955 on bright arc -> looped tail. J2211+3250 R37 horseshoe 8.9 mJy
