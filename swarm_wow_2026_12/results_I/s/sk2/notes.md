# sk2 notes (skeptic: coorbital A,B; splitcomet C), 2026-12-25
INCIDENT: my `pip install reboundx` at 07:51:43 UTC upgraded the shared rebound 4.6.0 -> 5.2.5 and broke `import assist` (needs rebound<5).
Restored to 4.6.0 and reboundx removed at ~07:52:48. HUNTER.md says 5.2.5 is installed; it was 4.6.0. Runs that loaded 5.2.5 in the window:
s/sk1 `integ.py A2019G3 60 12000 ias15 4 2 0.03` (started 07:51:56), h/farobject `integ2.py` (07:52:27). Any assist import 07:51:43-07:52:48 failed.
My own reboundx 4.6.2 is in s/sk2/venv only.

## A 2025 ON9: physics confirmed, ALREADY KNOWN
Own runs, JPL sol.10 covariance: WHFast 3 d + GR, 101/101 pure horseshoe over +-7000 yr, dlambda 18-342, period ~1750/1731 yr, >=8 L3 crossings each way.
GR vs none: no change. Massless Mars 0/51. Yarkovsky 0,+-1,3,5,10e-3 au/Myr 27/27 (drift rate verified). IAS15+Moon+GR 13/13 over +-1800 yr (50-clone Moon run stopped).
Horizons 1600-2500: agrees to 0.13 deg (forward run, 47 dates); turn ~1790 and L3 passage ~2220 visible in Horizons itself.
Census (342 objects with sigma_a<2e-4, epoch 2461200.5, of 1001 in a 1.506-1.541; nominal orbits, +-4000 yr): 7 pure horseshoes: 2007 UR2, 2017 QW35, 2019 KF1, 2022 OG2, 2025 ON9, 2014 SA224, 2015 CW12.
Prior: github.com/rlindskog/coorbital-companions (commit dated 2026-11-10; clones, Horizons, ESA, Yarkovsky; "a sixth horseshoe"); github.com/smirik/resonances benchmark/candidates.csv c0552 (commit 2026-11-16, "Mars HS ... 20 kyr HS 100%").
## B 2024 WA14: weakened + ALREADY NAMED
Skydex findings/2012-yy6-mars-quasi-satellite.md: "2024 WA14 and 2024 TY11 look like long-lived Mars quasi-satellites in their clones ... not claimed here".
Own: |dlambda|<90 both directions: 67/101 (+-1500 yr), 55/101 (+-3000), 5/101 (+-5000). Massless Mars 2/51, 0/51, 0/51. IAS15+Moon +1500 yr 17/21.
## C P/2024 OC2 + 2015 DA54
IAS15, 21x21 clones, 3000 yr: D_SH 0.044 now, nominal min 0.0085 (1800 yr), max 0.054; clone-pair minima 0.003-0.011.
Controls: 335 catalogue objects, 52975 pairs: 0 reach D<.012. 300 synthetic orbits at the same D now: 0/300 reach real min in 2000 yr, 11/300 (3.7%) get <.02, 1/300 stays as close.
CBET 5688 (read) is about 2020 BX14 and the alpha Cap complex; names OC2, not DA54. DA54 as alpha Cap match: Borovicka et al. (arXiv 2209.11254). Link: Deen on BAA page.
## Failed checks
Carruba+2026 full text (Springer challenge page/503; INPE copy 401): abstract + search snippet only. MPML/groups.io: probe page, not searched. Wikipedia search API rate-limited (5 raw pages read). comets-ml not read.
