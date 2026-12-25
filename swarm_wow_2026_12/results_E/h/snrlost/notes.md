snrlost notes: plan A) CCO search = eRASS1 pt sources near SNR centres w/o OIR counterpart; B) shell matched filter on eRASS1 HiPS (via CDS hips2fits; MPE host unreachable directly)+RACS
first tile set was centred wrongly (hips2fits takes ICRS centre) - refetched
CCO search: 740 SNR/cand (l>175), 46 colour-selected eRASS1 pts vs null 35.7 (30-43); recovers Vela Jr CCO, RCW103. No-bright-counterpart ones: G182.4 src= AGN(W1-W2=.8,hard 4XMM), G315.1 src= blue star G19.5 pm14 (CV?), G288.8 = G20.7 likely AGN, G283.9 src = 4XMM J101732.9-582502 = GDS_J1017329-582502 variable r15->19 (CV-like). No CCO.
ext search: 28 soft ext at |b|<8 inspected; interesting: 1eRASS J110437.0-562707 (288.527+3.402) soft diffuse 1-2' no opt
shell matched filter rerun on correct tiles: z>8 pos 92 (38 known SNR), neg 7; z>10 61/26/neg3. Unknown list in cat3.py output; to look: 288.21+3.36 R40, 225.94+.47, 322.49+6.30, 311.87-0.14, 240.64-4.61
LEAD: G288.2+3.4 ~70' soft (0.5-1 keV) diffuse blob, no RACS shell. check lit, ROSAT, dust, Halpha
G288.2+3.4: eRASS1 0.5-1keV 2.02x ring (19 sigma vs 12' cell scatter; max ring cell 2.06e-6 < in 2.53e-6), 1-2 keV 6 sig, none at 0.2-0.5 or 2.3-5; ROSAT hard band 6.6 sig (indep). E(B-V) .43 inside vs .64 -> dust window, but same-EBV sky outside is 2x fainter. Inside Carina Flare supershell GSH 287+04-17 -> check X-ray mention in Dawson+08, Fukui+99
G311.87-0.14: faint soft arc 30' - too weak/confused. G225.94+.47 etc = hard, ZoA clusters. DONE
