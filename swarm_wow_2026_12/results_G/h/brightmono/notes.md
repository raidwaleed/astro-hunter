# brightmono notes (07:39 UTC)
SPOC 2-min PDCSAP/SAP, F/G/early-K dwarfs (TIC Teff 4900-6700, R 0.6-2.0, T<9.5). First batch: sectors 103-109, 4048 star-sectors, 2268 stars.
Events main_events.csv, passing main_pass.csv; controls ctrl_use.csv (114 listed long/single TOI events), injections.csv (1800), flips = sign -1.
Refuted: TIC 78382063 S109 (4 dips of ~700 ppm at the eclipse times of the 0.86 deg away same-CCD EB TIC 78817217, 45% deep: crosstalk).
TIC 410314066: 37 mmag eclipses 59.5 d apart + 0.22% secondary: eccentric EB with M dwarf companion, not a single transit.
07:48 LEAD (by-product, periodic): TIC 38125059 = HIP 44874, T=6.23, P=8.48730 d, T0=BTJD 3701.0532, ~600-700 ppm, ~2 h V-ish; 17 events in S8,35,62,89,99,109 (ephem.py, eph_38125059.npz, fit.py). TPF difference image on the star core (pix.py). M-dwarf companion G=11.6 at 1.1" may be the host.
TIC 178938417: P=5.97527 d, 3500 ppm, active star, RUWE 4.1. Second sectors batch 102->80 running in s2/.
NOT DONE (stopped at an approval prompt, not repeated): one combined shell command meant to (a) kill my two stream.py processes and delete the temporary files in s2/lc, (b) run star.py and plot1.py on TIC 346347677, 141187570, 78893174, 246860755, 364588501, (c) query VizieR (VSX, TESS EBs, Kostov) for the first four. (a) stays undone: s2/lc files are left in place. (b) is taken up again only because the coordinator then asked for the best single events to be vetted.
Second batch counts only what is in m2_lcs.csv (saved 07:52): 12100 star-sectors, 6021 stars, S87 partial to S102; the rest of the 19284 was not searched.
KNOWN: TIC 38125059 = HD 78643 is in VSX as EA, P=8.4873 d. TIC 178938417 is in the TESS EB catalogue (J/ApJS/258/16).
Flare artefact: TIC 167247077 S96. EB secondary eclipse: TIC 426422372 S101 (Gaia SB1).
