# x_wdpulsar notes (started 08:10). Reusing wdpulsar/sel.csv (16471), adding vari_summary by id chunks -> v/*.csv
- base: 743,075 box sources (MS-WD gap, Gaia); cut poe>4,ruwe<1.8,mp<20,unblended,amp>.18,RP scatter>.08 -> s.csv 9619; vari_summary -> fast metric fx (m.py). CCD epochs via EPOCH_PHOTOMETRY_CCD (ccd.py), per-transit trend test (an.py): fraction of FoV transits with trend chi2 gain>16: AR Sco 1.00, J1912 .72, J2306 .44: all three recovered.
- MISTAKE: 08:12-08:20 runs lacked WOW_WORK, so ~10 cache files + lock use went to s/692694774942/scratchpad/wow (nothing changed or deleted there); exported since.
- 08:26 fov.py: 1983 sources with bulk FoV epochs; fx16 (fraction of transits with intra-transit scatter >1.7x noise) >.3: 241 (known: 1.0/.67/.35); sel_A.csv, crossmatch x2.py
