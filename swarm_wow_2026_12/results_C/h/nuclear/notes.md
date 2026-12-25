nuclear notes: gal.csv=23850 galaxy_candidates with skew/abbe/range cut; c1=1198 w epochs in ep/; flare.py score; 492 clean single flares. Prior art: 2612.10806 (319 IR-selected nuclei, 21 flares, NOT blind). Gaia alerts csv works. TNS blocked.
Pipeline (feat.py/run2.py/show.py): 6.6k epochs -> 948 clean single flares, x.csv = 141 long/blue (124 with no Gaia alert). Recovers AT2018hco, Gaia18dpo TDE, ASASSN-19bt, ASASSN-15lh, 1ES1927+654, Gaia16aax, 1eRASS J0758+0755.
NEOWISE in nw/. TNS file needs a person's full name in the marker -> NOT done.
NULL: same criteria real 176/6629 (39 late-blue); faders inverted 25/497 (8 late-blue).
TOP: 5697851469133867264 (122.4562 -24.5694, b=4.7, 2015, G 17.0, textbook decay 5 yr); 2404159556559006592 (340.9287 -16.9857, Apr 2018, G 20->17.07, W1 13.53->12.21 echo); 727442566588796544 (157.3953 25.4433, May 2015, echo W1 .9 mag); 382617097143857152 (5.9598 43.3652, 2017); 4436986372537571456 (244.8664 4.8783, 2017); 2898319213529039872; 85364953204844416 repeats? run NEOWISE with nw1.py (serial; threads OOM)
2404159556559006592 & 727442566588796544 already in Flaires (2407.01039)/MIRONG.
!! 382617097143857152 (002350.34 +432154.8): flare 2017.4, W1 15.1->13.27, W2 14.7->12.4 echo peaking ~500 d later. 3465417658680534144 (115021.04 -334344.8) flare Jul 2017 W1 15.6->13.65 W2 15.0->12.83. Neither in the papers parsed (P*.txt). 5697851469133867264 (080949.48 -243409.7) textbook decay, no echo.
382617097143857152 IS in Flaires (VJ_A+A_695_A228.txt), 3465417658680534144 is not (south of PS1). fx.py matches. lead: 3465417658680534144, 5697851469133867264
!! 6614149722016494976 (336.6470 -30.6610): Apr 2019 flare G19.85->18.3, W2 14.25->11.83 still bright 2022-24. Unlisted in Flaires/TDECat/WTP/DR4 paper
LEADS: 6614149722016494976 (B2226-3039), 5697851469133867264 (C0809-2434), 3465417658680534144 (A1150-3344). Epoch-astrometry flare-host offset (off.py): B 1.5+-1.5,1.5+-1.2 mas; A -1.4+-1.5,2.5+-2.6; C 0.8+-1.0,1.6+-1.7. SkyMapper: A brighter in 2018 (first epoch 58229) but no pre-flare epoch.
NED: B z=0.06025 (spec, 2017A&A...599A..81M WINGS). C z_phot=0.097 (2014ApJS..210....9B). A no z.
