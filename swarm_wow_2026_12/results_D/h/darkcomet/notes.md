darkcomet notes: SBDB 651 asteroids w/ A1/A2/A3. Unlisted-in-Seligman large A2: 2016 TA56 (8.9s, T_J 2.69), 2010 LU108 (9.8s), 2006 VC (3.8s). Next: own fits w/ ASSIST + MPC obs.
fit.py = own ASSIST orbit fitter on MPC OBS80. 2016 TA56: A2=-3.46e-12+-0.18e-12, chi2 477 -> 117 (194 dof); survives dropping any of 2020/2022/2025/2026 or C51; NEEDS the 2007-09-14 precovery (CFHT T14 + 568): without it A2=-1.1+-2.3e-12.
2010 LU108: A2=6.1e-13+-0.35e-13, chi2 409 -> 111.
BATCH: 2010 HY22 A2=-3.87e-11+-0.45e-11 (8.6s) no JPL nongrav! a=3.655 e=.72 i=44 TJ=2.25 -> investigate. 1998 SH2 (Farnocchia+2026 NatAst) is a known comet w/ A2 5x smaller than 2016 TA56.
Holdout tests (cov.py): without 2007 A2=-2.1+-2.3e-12 and predicts 2007 within 1 sigma, cross-track 0.12+-0.07 arcsec; without 2025-26 A2=-3.58+-0.93e-12, predicts 2025-26 within 0.2as; gravity-only misses 5.1as (18 sig). CFHT 2007 D1 images in img/ (own check of precovery). H(2007)=17.3 vs ~18.1 elsewhere?
BATCH 2: 2002 GJ8 A2=-3.25e-12+-0.44e-12 (7.3s), chi2 169->116; no JPL nongrav
stamp.py: trailed TA56 image seen on predicted line in CFHT 942303/942307/942312 (own check)
GJ8 holdouts: drop 2007 -> A2=-3.05+-0.58e-12 & predicts 2007 to 0.3as (gravity-only misses 1.95as, 18 sig formal); drop 2012 -> -3.6+-0.6e-12 predicts 2012; drop 2023 -> -3.1+-1.4e-12
null: 142 batch objects, robust std of A2/sigma=1.04; >3: 3. GJ8 systematics test robust (2002 shifts 0.4as, x2 sigmas, no 291 -> 3.9sig)
GJ8 PS1 2012-10-30 z warps: no detection at either prediction (too shallow, inconclusive); 2012-11-11 g: off-camera
Control 2003 RM water g(r): A2=3.26e-12+-0.04 vs JPL 3.29e-12+-0.03 OK. 2002 GJ8 was named a possible inactive comet on orbital instability by Fernandez+2014 (1405.1448) but no nongrav reported. NEODyS: no nongrav for TA56, GJ8, HY22.
HY22 without NEOWISE: A2=-5.2+-2.5e-11 (2 sig) => near miss.
GJ8 WARNING: passed Jupiter at 0.052 au on 2015-06-01; ASSIST has no Jupiter J2/Galilean moons. Testing with quadrupole kick. Night-correlated null: GJ8 3.8 sig, TA56 8.6, LU108 8.2, HY22 3.8
GJ8 kick test: Jupiter quadrupole + equal random kicks leave A2 -3.1..-3.5e-12. FINAL leads: TA56, GJ8, LU108. Near miss HY22, 455185, 2019 PA
