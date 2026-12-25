# precess notes (2026-12-25)
- 06:06 plan: (1) scan 55.7k cached QLP stars for single deep dips (ses.py); (2) per-sector box search, early (S<=39) vs late (S>=56), phase free (half.py);
  (3) flag stars whose eclipse area (not depth: 30-min smearing) differs between halves in det, sml AND lag; (4) TESScut difference images, neighbours; (5) catalogues.
- 06:21 ses.py: 55701 stars, 48851 with S<=39 and S>=56. fold.py on wave-6 periods (6644 stars SNR>12): 5502 both halves, 718 on target by aperture, 56 flagged vs 39 expected from shuffled sector labels -> mostly spots/systematics.
- Best so far TIC 464173469 (P 6.77 d, both eclipses 11% in S39 -> 23% S66/S93 -> 20% S104). TIC 154446889 long-period EB 3 single eclipses 32/37/48% (S38/65/103).
- half2.py running on the ~5-6k stars with dips but no wave-6 period.
- 06:25 TIC 464173469 REJECTED: eclipse FWHM identical in all sectors (2.19 h) while depth halves, S104 small aperture 3x shallower = dilution in a crowded bulge field.
- Key discriminator: eclipse WIDTH (dilution cannot change it). width.py on 1196 stars SNR>35; partial: flagged 9 vs 11 from shuffled labels (fast rotators); 'vanished' ones are single-event artefacts/blends (153788394, 243646588, 138983728).
- 06:31 width.py done: 474 eclipse-like, 17 flagged vs 16 shuffled. Raw-flux recheck (sapfit.py): 215398600, 177905504, 72992152 constant width = dilution. 255141931 = ordinary eccentric EB P=17.659 d (secondary seen only in S12), rejected.
- LEAD: TIC 328468855, P 1.870 d dips: absent S11, 7% S38, absent S64, 5-7% S99-S101 with changing width. Rotation modulation at same period -> maybe corotating dust, not precession.
- 06:35 half2.py done (6556 stars without a wave-6 period): 27 flagged vs 23 shuffled, all P~13 d single events, asteroid/background or blends (254341330 = 0.8-d moving-object-like dips).
- TIC 328468855 already Rebull+2022 'flux dip' (scallop hunter); TIC 433440773 (P 2.7235 d dips appear in S38, gone S64, back S99-101) already listed in a GitHub project (disint hunter). TIC 389526766 (P 8.409 d): eclipse 'shrinks' 11%x9.4h -> 4%x2.8h only in detrended flux; raw flux constant = QLP detrending artefact.
- sapw.py: widths in RAW flux for 1890 stars, highest S/N first.
- 06:43 265322768 REJECTED: own 3x3 TESScut photometry gives identical depths S39/S65 (0.104/0.226 vs 0.108/0.232); QLP S12/S39 depth is diluted. tc.py = independent pixel photometry check.
- 06:50 sapw.py done: 1890 stars, 480 with raw-flux eclipse width measured in both halves; 12 flagged vs 11.4 shuffled; every flagged one looked at: 0 precessing binaries. Injected width change of 15/20/30 % recovered in 63/79/95 % -> <~1% of these EBs.
- By-product (off topic): TIC 1051855431 deep irregular dipper (raw flux 0.3-1.4 in S38,S65,S102); TIC 328238004 irregular 4-18% dips S11-S101.
- 06:47 last flagged star TIC 1052918017 checked
- 06:49 FINAL: no lead. Correction to the 06:50 line: of the 12 width-flagged stars, 316096209 and 211832974 were judged from their numbers only (no plot), and of the 15 'vanished' ones 312621234 and 258453255 (P~0.9 d, <2 % dips) were not inspected. The ~40 weak (S/N<30) P<1 d flags of the area test were taken as spots without individual plots. Only 265322768 got a pixel check. TIC 1052918017 = irregular dipper, not an EB; catalogues not checked.
- 1051855431 = VSX ASASSN-V J142806.27-452348.6 (ROT 3.06 d), class II in Rebull+22; 328238004 in Capistrant+22 dipper list. VizieR refused (403) the bulk Kostov+25 / Prsa+22 EB tables.
