# xperiod notes
Data routes that work: HEASARC S3 (nasa-heasarc.s3.amazonaws.com) for xmm/ PPS SRCTSR light curves & event lists, chandra/ byobsid evt2; HEASARC TAP (votable) tables xmmssc=5XMM-DR15, csc=CSC2.2.
Plan: 5XMM |b|<6, ep_cts>150, hard/not-star -> SRCTSR FFT (pn ~1 s bins) ; background LC as null; then confirm with other camera / other obs / Chandra.
scan.py (v1) flawed: xmmssc in 5XMM is one row per unique source (one obs), instrument peaks masked real ones. scan2.py = every SRCTSR in every |b|<6 obs, masks instrument periods, stores 5 peaks + shuffle + background null. cxo.py = Chandra evt2 own detection + FFT.
LEAD A: IGR J19149+1036 (HMXB, 22.25 d orbit known) Chandra obs 27060 shows 64.65 s, power 30; check other obs 26525 27061 6586 4582
LEAD A results: 27060 (2024-09-17) Z2_2=81.5 at 64.64(1) s, envelope sims (300) max 31; 26525 (2024-09-06) best peak in 55-75 s = 25 at 64.61(2). Both halves, both energy bands, both chip halves. Lit: no spin period known (HMXB catalogues blank; Bozzo 2011 none).
LEAD B: Chandra obs 11232 src 281.287 -3.080 (l=29.474 b=-0.006) P=8.967 s, n=95, power 25.4 (m=-7.2). To check. Also 407.7s @274.850-17.102 and 626.6s @267.333-27.195 need ID (likely known).
Controls recovered: 1E1547.., CXOU1647, XTEJ1810, Swift1834, 1E1841, IGRJ22534 46.7s, IGR J19294 12.44, Swift J1626 15.3, SGR0418 9.08 etc.
LEAD B solid: 2009-08-11 obs 11232, 92 cts (bg 7.5), Z2_1=58.5 at 8.9668(2) s, ~100% pulsed, both bands; absent in 11801 (2010-06-17, 4 cts, bg 5.5) => transient. alias 5.076 s excluded by amplitude. Position 18:45:08.9 -03:04:48.
LEAD B more: listed as 2CXO J184508.9-030446 in CSC2.1/2.2, not singled out. XMM Apr 2010 (0602350101/201) & 2003 no signal/no source excess. Nearest IR: UKIDSS K~16.4 at 0.6", no bright star => not nearby HMXB. CATS@BAR used obs 11232 but lists only J184441.7-030549 there.
LEAD C: 267.333 -27.195 = 5XMM J174919.8-271138 / G1.9+0.3 field: P=626.56 s in 6 Chandra obs 2011 & 2015 (power up to 62), hard 4.5 keV. Need literature check. NOT in CATS@BAR list of 41.
LEAD C lit: not in CATS@BAR 41, nor Mondal+24 XMM periodic list; note different 626-s source 4XMM J174016.0-290337 (Farrell 2010) is 2.7 deg away. 2007 obs 6708 also shows it (Z 23.9).
scan2 partial (758 obs): null max ~12; new unknowns to ID: 135.14 s @103.8019 -1.4814 (0935630101); 383.5 s @299.0562 +28.6988 (0923400301). C: 2011 joint P=626.416, Z 448.
LEAD D: 299.0562 +28.6988 XMM 0923400301 (LHAASO J1956+2845 field, 2024-04-08): 383.10(6) s, Z2=377 combined, >130 in each of PN,M1,M2 separately, hard. Two G=18.1/18.6 stars at 3-4.5 arcsec. No lit found yet.
D quiet part: 4582 cts Z=529 at 382.98, bg nil at 383. scan2 stopped at 812 obs. Final answer: B, A, D ; C near miss
