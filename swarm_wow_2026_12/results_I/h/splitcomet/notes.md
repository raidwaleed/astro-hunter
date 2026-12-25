# splitcomet notes
- LP search: 1882 objects (1709 comets q>0.1 with P>30y or unbound + 173 asteroids TJ<2.2,P>25y), 1.77M pairs, metric D=sqrt(rot angle^2+dln q^2).
  D<0.1: 30 real pairs, 26 known (all controls recovered: Liller group, 1844/2019 Y4, 2002 A1/A2, Levy/S-H, 2002 Q2/Q3), 4 left vs null 4.3 (shuffle) / 6.5 (random node).
  C/2026 W1, C/2026 X2 (+B) with C/1739 K1 : real, already announced (Meyer; BAA; Wikipedia). C/1915 R1/C/2016 R3 known (MPEC, Meyer, Sekanina 2307.11326).
- Pre-planetary (barycentric original) orbits, 1176 comets since 1926: only non-known pair D<0.1 = C/1980 Y2 + C/1998 M5 (D .074, 3.9 deg, periods 46k vs 86k yr) vs null 1.5 (D<.1) -> chance.
- SOHO non-group q<0.15 (99 obj): known pairs only (2003 H6/H7, 2000 Y6/Y7, 2000 V4/2001 T5), null 0.01 at D<.1.
- Short-period: 1022 comets back 1000 yr (Mercurius) cc pairs: D<.02 10 real vs .8 null: 2002A1/A2,169P/2003T12,332P/412P all known. comet-asteroid 1022x4485 back 400yr: D<.02 4 real vs .2 null.
- LEADS: P/2024 OC2 + 2015 DA54 (D .0116 at -360yr); P/2013 W1 = 2026 VH42 ? ; P/2013 T2 = 2026 SK30 ?; P/2015 X3 = 2026 TT127 ? (likely recoveries, same object)
- cc local-density test (917 comets): n<1e-3: 7 real vs 0.9 expected; all 7 rows = known pairs + P/2024 OC2~169P (known: Q. Zhang on comets-ml).
- 2013 W1=2026 VH42, 2015 X3=2026 TT127 already recognised (Cambridge page; CBET 5782); 2013 T2 recovered as 2026 O2 (CBET 5749); 2026 SK30 looks like the same comet, MPC still lists it separately.
- MAIN LEAD: P/2024 OC2 + 2015 DA54. No mention found: arXiv API 0 hits, WebSearch none, Wikipedia fr/169P none, Cambridge comets 2024 none, eMetN note none. Clone run cap.py -> cap_ng.npz
- 2015 DA54 + P/2024 OC2: ALREADY SUGGESTED (S. Deen, via BAA/Cambridge perother.htm); EFN fireball paper (A&A 2022 aa44197) lists 2015 DA54 as alpha Cap match. Our clone test: 51x51 pairs min D 0.011, all <.02, stays ~.02 for 600 yr; random-node chance .013 for D<.0117 (4/300).
- 2026 SK30 = P/2013 T2: T2 propagated to JD2461200.5: q 1.7465 e .5001 i 9.447 node .776(.0009) w 345.579(.0018), T diff 0.95 d vs sd .38; SK30 q 1.7466 e .5001 i 9.448 node .778 w 345.575. Same comet; recovery known (CBET 5749), SK30 designation not linked at MPC/JPL.
- Clone results (Mercurius, 51 clones each, to 2800 yr; IAS15 13 clones to 3000 yr agree): OC2-DA54 100% of clone pairs min D<.02, median D .014-.05 throughout; both approach 169P/2003 T12 (D .03-.05 at ~2700-2960 yr). a-shifted OC2 clones (+-.004 au, stand-in for non-grav) same. 169P-2003T12 control min D .002. 2020 BX14 drifts away (D .3 at 1400-2400 yr).
- Failed checks: groups.io comets-ml thread (HTTP 402); CBET 5688 text not read.
- IAS15, 51 clones each, back 2000 yr: OC2-DA54 min D .0100 [.0081 .0114], 100% <.02, 100% of clones. FINAL: no unreported pair survived; best = OC2+DA54 (link already suggested, clone test appears new).
