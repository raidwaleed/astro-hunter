# xperiod notes
Data routes that work: HEASARC S3 (nasa-heasarc.s3.amazonaws.com) for xmm/ PPS SRCTSR light curves & event lists, chandra/ byobsid evt2; HEASARC TAP (votable) tables xmmssc=5XMM-DR15, csc=CSC2.2.
Plan: 5XMM |b|<6, ep_cts>150, hard/not-star -> SRCTSR FFT (pn ~1 s bins) ; background LC as null; then confirm with other camera / other obs / Chandra.
scan.py (v1) flawed: xmmssc in 5XMM is one row per unique source (one obs), instrument peaks masked real ones. scan2.py = every SRCTSR in every |b|<6 obs, masks instrument periods, stores 5 peaks + shuffle + background null. cxo.py = Chandra evt2 own detection + FFT.
LEAD A: IGR J19149+1036 (HMXB, 22.25 d orbit known) Chandra obs 27060 shows 64.65 s, power 30; check other obs 26525 27061 6586 4582
LEAD A results: 27060 (2024-09-17) Z2_2=81.5 at 64.64(1) s, envelope sims (300) max 31; 26525 (2024-09-06) best peak in 55-75 s = 25 at 64.61(2). Both halves, both energy bands, both chip halves. Lit: no spin period known (HMXB catalogues blank; Bozzo 2011 none).
