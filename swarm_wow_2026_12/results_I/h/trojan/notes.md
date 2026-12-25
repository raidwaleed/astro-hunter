# trojan hunter notes
Selection from sbdb.parquet: prograde a 8.5-10.7,17.7-20.9,28.3-32.0; retrograde all a<80; sigma_a/a<1%. IAS15, Sun+4 giants, +-100 kyr nominal screen (screen.py), then clones.
07:35 prograde nominal +-100 kyr (268 objects, sigma_a/a<1%): controls 2011 QF99, 2014 YX49, all MPC Neptune Trojans recovered. NEW leads: (797068) 2010 XS58 Uranus horseshoe +-100 kyr; 2025 NE203 Neptune L5 +-100 kyr (not in MPC list of 2026-05-30). Next: clones, literature.
07:40 2025 NE203: 100/100 clones L5 +-100 kyr BUT already noted in arXiv:2611.16046 (Jongma, Fig 4 text, 7 clones). Known.
797068 (2010 XS58): 100/100 clones Uranus horseshoe now, 100% co-orbital back 100 kyr, 87% fwd 100 kyr. Literature so far: none (Pan & Gallardo 2024 table lacks it; MPEC 2025-E93 orbit update Mar 2025).
Retrograde: 148 obj q>1.8 +-50 kyr. scan ret_unw.csv; detune null (>=20 kyr): 4-10 vs 11 real => long runs mostly chance except 2000 DG8 J 3/-1 (+-50 kyr, R=.80). Interesting N 1/-1: 2017 UX51, 2012 TL139, C/2018 K1.
07:41 2000 DG8 J 3/-1 (=1/-3): 60 clones, 45% stay +-50 kyr, 5th pct 79 kyr. Need Li 2019 table (A&A blocks bots: 403).
2017 UX51 N 1/-1: weak (R=.14), drop. 2014 JB80 (U), 2022 OU15 (N) partial co-orbitals; clones running.
XS58: IAS15 agrees with WHFast; horseshoe phi 17-342 deg, min Uranus distance ~5.6 AU; null: random orbits in the band 14% co-orbital +-100kyr.
07:43 ALL PROGRADE LEADS KNOWN: zenodo 24554629 (Hirosh, 2026-11-26) confirms 2010 XS58 (first noted by A. Coffinet, MPML Mar 2025), 2014 JB80 (Ding+2023 L5), 2022 OU15, 2021 DB17, 2003 QD112. 2000 DG8 J1/-3 known (Li+2019). That note excluded i>=90. Remaining: retrograde candidates; clones running (cl5).
2017 UX51, 2021 XZ3, 2012 TL139: clones done, weak/short.
07:45 retro libration-cycle scan (cyc.py; >=4 kyr, >=4 turns, R>.35): 15 objects real vs 6,4,16,4 in 4 detuned nulls. Real-looking by many turns: 2000 DG8 (known), 2006 BZ8 (known), 2005 TJ50 J7/-3, A/2019 G3 J6/-1, 2021 XZ3 J9/-2 (60/60 clones 12.5-13.5 kyr), C/2016 S1 J2/-1, C/2024 XK14 J6/-1. (ratio = T/Tjup). Clones cl5.log/cl6.log.
07:47 clones (uc2.py): A/2019 G3 J1/-6 (T/Tj 6/-1,k=0): 60/60 librate now, >=10 kyr each side, median 58 cycles. 2021 XZ3 J2/-9: 60/60, -3.8..+9 kyr, 13.5 cycles. 2005 TJ50 J3/-7 97%. Null: Jupiter resonances with >=20 turns in 6 detuned runs = 0 vs 8 real. Checks to do: IAS15, random-orbit null, Li 2019 table.
07:46 IAS15 check (ias_ret.py): A/2019 G3 8/8 clones librate +-4 kyr (9.5 cycles, half-span 75-79 deg); 2021 XZ3 8/8 clones -3.75..+4 kyr (8.5 cycles, 82 deg).
FAILED CHECK: Li+2019 (A&A 630 A60) full table: A&A site 403 (html, tables, epub), ResearchGate 403. Only WebSearch excerpts seen (2000 DG8 1/-3J, 2016 LS 1/-4J, SO218, BZ8). A/2019 G3 (first obs 2018-07) could be in it; 2021 XZ3 and C/2024 XK14 are later than the survey.
07:48 FINAL. Leads: (1) 2021 XZ3 Jupiter 2/-9; (2) A/2019 G3 Jupiter 1/-6; (3) C/2016 S1 Jupiter 1/-2 (comet, gravity only; 60/60 WHFast clones, 8/8 IAS15 +-4 kyr). C/2024 XK14 1/-6 weak (R .18), dropped.
Random-orbit null (a +-3%, same e,i): librating >=1 kyr each side & >=5 cycles: XZ3-like 3%, G3-like 24%, S1-like 45%; >=10 kyr each side & >=20 cycles 1%, 9%, 23%.
Not run: retrograde q<1.8 AU; sigma_a/a>1%; prograde comets without separate covariance epoch (P/2015 B1).
arXiv queries that failed at least once are listed in the return.
