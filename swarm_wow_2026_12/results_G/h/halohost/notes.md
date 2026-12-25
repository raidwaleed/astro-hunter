# halohost notes (07:34 UTC)
- Halo/metal-poor selection Gaia DR4 G<13.2 (g_*.csv,h_*.csv chunks; some sky chunks still missing), targets.pkl; QLP search real.jsonl running (survey_h.py).
- All 11958 TOI/CTOI hosts matched to TIC pm/plx (hosts_tic.csv); vtan>100 -> Gaia DR3 kinematics (halo_toi.csv, h2.log)
- Best listed halo hosts to vet: TIC 174271723 (RAVEN CTOI, vtot 349), 4971302, 272575113, 185851426, 198053042, 233190203 (single)
- 07:44 TOP: TIC 219422823 (RAVEN CTOI .01, P=3.96944 d, 12 sigma in 8 TESS-SPOC sectors, 830 ppm) = halo star vtot~293, [M/H] -0.7..-1.7, DR4 shows bound companion 0.85" (G=15.8) + bound wide companion 12.8" (G=16.09). Triple. Transit host ambiguous.
- TIC 174271723 (RAVEN) only 3.5 sigma in my re-measure; 268751095 and 434307868 single events not real in QLP; 233190203 S15 single dip looks real, variable background.
- 07:54 TIC 233190203 (CTOI single, TSTPC; halo F star vtot 288, [M/H]~-1.3 GSP-Spec DR4): FOUR irregular dips: BTJD 1722.67 (S15 ~6000ppm), 2431.76 (S41 ~11000ppm, ~9h, asymmetric), 2605.62 (S47 ~3500ppm, 3h), 3380.49 (S76 ~3000ppm). Depth and duration differ. Centroid check in progress (pix4.py)
- blind QLP search: 713 halo stars, all periodic passes refuted as off-target (pix3) or variables; controls 18/21; TIC 219422823 nulls max 5.7 vs real 10.5
