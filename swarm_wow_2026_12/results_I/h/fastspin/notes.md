# fastspin notes
- Gaia DR4 sso_source.spin_period: pipeline discards P<2.4 h by construction (arXiv 2612.05482, 2612.40184). So P<2.4 h is unsearched in DR4. We search gaiadr4.sso_observation (per transit).
- Sample (sample.csv): 9242 asteroids with DR4 spin_period NULL, no LCDB (Oct 2023) or JPL rot_per period; H>=15 with n_obs>=330 or H>16 with 230<=n_obs<330.
- Method: ps2.py: single sinusoid at 2f_rot with phase corrected for PAB longitude, both senses; nuisance const, phase slope, cos/sin 2*lambda_PAB; P 0.48 h..4800 h.
- Controls (ctl2.py): LCDB P<2.3 objects; many LCDB U=2 fast periods turn out to be half periods (1.42->2.84).
- Second dataset: MPC get-obs magnitudes (ATLAS, PS1/2, ZTF, CSS), mpc.py. Confirms 60716, 2565, 35834, 102605.
- Failed checks: Fink ZTF API (connection reset).
- Ordinary controls (ord.py): 128 LCDB U=3/3- asteroids H>13.8, P 2.3-30 h: 76 recovered (62/77 with A>0.3); with peak gap>3 dex, 57/59 correct, 0 false fast.
- Two-stage test (st2.py): top 15 Gaia peaks at P 0.48-2.34 h checked in +-0.003 c/d windows on MPC magnitudes. Controls 16635 (A 0.20), 13920 (0.17), 102605 recovered with log10 p_MPC -66,-97,-84; nulls -7 to -9.6 total.
- Stage-1 alone hits at P 0.27,0.44,0.71,1.2,4.0 h are window aliases (106.5 min / 6 h) of slow rotation; rejected.
- lead being checked: 161553 P~2.187 h (Gaia+MPC). 334684 rejected (slow rotator alias).
- 161553 (2004 XV102) H16.85: P=2.18747 h, Gaia lp -13.5, MPC lp -21 (blind 18-26 c/d best), PS1/2 alone and all other stations alone both peak there. Not in LCDB, JPL, DAMIT, Durech&Hanus 2026 Zenodo table.
- 189252 H15.17: P=2.29137 h, Gaia -13.7 (unique by 2.6 dex), MPC -33. Same checks. At/above the barrier.
- 69235: P=1.8542 h, MPC -46 (st2b) - being checked.
- 69235 (1978 VS3) H16.14: P=1.85419 h. MPC blind 22-30 c/d best -45.9 (next -10.8 = 1/day alias); PS1/2 alone -23.1, others alone -30.7 at same f (diff 2e-5 c/d); Gaia -8.9 (2nd Gaia peak). amp 0.27 mag, pure 2-maxima sine. Not in LCDB/JPL/DAMIT/D&H2026. LEAD 1.
- 230476 (2002 TA3) H17.11: P=2.0523 h; MPC blind 1-50 c/d best -30.6 (next non-day-alias -9.9). LEAD 2.
- 16755 Cayley H15.01: P=2.32665 h MPC -38 (above barrier).
- 203046, 267428: rejected (not the best MPC peak).
## Final (08:00 UTC)
- Stage 1: 9242 downloaded, 2262 passed scatter cut (rms>0.08 mag and >1.8 x error) and were searched; 383 have a unique period (gap>3 dex), 1 of those < 2.3 h (98518, 0.698 h: window alias, no MPC support). Null: 4 of 604 scrambled objects pass lp<-9.
- Stage 2: 501 of those tested against MPC (not all). Passed lp_MPC<-12: 69235, 16755, 189252, 230476 (+161553 from first run). Everything else > -8 except 57059 (-11, not the best MPC peak, rejected). Scrambled-Gaia null: 110 objects, best total -12.2, vs leads -44 to -54.
- Independent code (astropy LombScargle, per-apparition power summed, no PAB term) gives the same best period for 69235, 230476, 161553.
- Lead checks: none in LCDB Oct 2023, JPL rot_per, DAMIT list, Durech&Hanus 2026 Zenodo (their search range 2-10000 h), Rubin DP2 66-list, Rubin 21-list, SsODNet spins. Failed/not done: Fink ZTF, VizieR for Durech&Hanus 2023, ALCDEF search, full DP2 9417-object table, ZTF/ATLAS SFR lists newer than LCDB Oct 2023.
- P assumes two maxima per rotation; no signal at half frequency.
- Tumblers not searched.
Scripts: dlc.py dls.py ps2.py/ps2.c run.py st2.py st2b.py mpc.py look.py dbl.py wide.py ord.py ctl2.py
