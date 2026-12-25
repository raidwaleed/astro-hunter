accel hunter notes. Pulled nss_acceleration_astro(+supp) with |acc|/plx>1 AU/yr2 plx/err>5: 3527+8 (all.csv).
Estimator: P~2pi*|a|/|j|, M2/Mtot^(2/3)=a P^(4/3)/39.5
Channel used: accel solution + smooth Gaia RV drift (rv_abbe<0.3, amp>22 km/s, >10x err): 423 stars (s7.csv); 60 best (ids.txt) -> epoch RV+astrometry in ep/ ; joint orbit fit next.
Published ID lists parsed from 18 Dec-2026 arXiv papers (paper_*.txt).
VizieR: my bulk loop (55 stars, multi-catalogue -source list) got HTTP 403 "request has been discarted"; stopped. Survey RV crossmatch now via Gaia archive external.lamost_dr9_*, ravedr6. Do not loop VizieR.
Working: rv.py (RV-only), j3.py (epoch RV + catalogue acc/jerk), full.py (epoch RV + epoch astrometry MCMC). Ast fetch ea.py; 200 more RVs ext2.py -> ids2.txt.
6072744905116234368: P 7.3yr f 1.3 Msun giant MG -1.2: luminous companion possible; not lead yet.
fullS.py adds S = (photocentre orbit)/(RV-implied orbit): S~1 means dark companion. 4100566974428462592: M2~1.3 S>=.77, P~8.4yr (WD/K+K possible). LAMOST LRS matches in lamost_dr9_lrs.csv; RAVE rave.csv
ms.py = multistart joint fit (robust). Dark-companion-like (S~1): 5267765603155457408 (P~33yr f .64 S 1.0+-.06 RAVE 36.1 in 2007), 5229246244802032512 (P~26yr f .43 S1.04), 3992214707708016896 (P8.4 f .48 S .97). All M2 ~1.3-2: NS or tight pair of dwarfs. big.py: archive-wide accel x RAVE/LAMOST dRV.
dark.py: companion light test. Blind RAVE test: 5267765603155457408 predicted 35.9+-1 vs RAVE 36.1+-1.4 (2007); 5229246244802032512 predicted 50.5+-0.9 vs 50.3+-3.2 (2010). Best so far = 5229246244802032512 (G10 giant, P~26 yr, M2 1.3-2.1 dark <2% light) and 5267765603155457408 (M2 1.65-2.5). Awaiting ep2/ea3 batch of 48 high-acc giants.
final.py: 5229246244802032512 P 27(20-34.5)yr e .67 K 9.8 f .47(.42-.57) M2=1.52(1.42-1.67) at M1=1.2, single MS companion excluded, K-dwarf pair allowed. 5267765603155457408 P 35(23-57) f .69(.52-.94) M2 1.86(1.59-2.22) at M1 1.2. Null: 0/20 swapped RV sets reach rv chi2/n<1.3 (real .37,.78); looser total chi2<1.3dof: 4/20, 2/20.
No BH-mass companion in 27+ fitted systems. vizier_cone lists catalogues WITHOUT real matches (Hipparcos 'match' has 0 rows).
Final: 2 modest leads returned; no BH.
