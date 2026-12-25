# quad notes
Known context: Galluccio+ 2026 arXiv:2612.05683 (GravLens DR4; 63 new pair candidates, PU learning on PAIRS only, n<=6, sep<6"); slopdealer/space-dealer AS-031 (12 pairs, HESIOD>=0.755 only).
Plan: (A) multiplets n=3-8 with >=3 components surviving pm/plx star veto; (B) wide 6-40" same-z groups in qso_candidates (outside GravLens 6" radius)
GOTCHA: gaia(big=True) silently truncates at 50000 rows (no MAXREC sent). Patched locally with MAXREC.
GOTCHA: VizieR CfA mirror returns HTTP 200 with '#INFO Error=...not reachable' -> vizier_cone() then falsely returns {}. Check for Error=.
GOTCHA: anonymous Gaia jobs aborted at 60 s execution; no big joins. Fetch single tables with MAXREC then local work.
B: 3,314,178 qso_candidates (pq>0.5), 1,790,519 with zscore>0.8,z>0.6 -> close (healpix-adjacent, <~100") pairs 190048; same z (dz/(1+z)<0.02) 18482 vs null shuffled 9.0k; triples 802 vs 465 null
B compact same-z triples: T1 292.9946 -16.8985 (z 2.66,2.65,2.65; max9.6"), T2 309.3561 -60.3798 (z 2.81 2.79 2.77; max 12.7"), T3 225.4935 +69.1716 (z1.12; max18.9"). Recovers GraLJ1651-0417 blind.
** LEAD T1 = J1931-1653 (292.994486 -16.898298): PS1 irg image shows 3 blue PSFs on an arc around red galaxies to S (group/cluster lens geometry). DR4 4180271779209064832 (G19.64 z2.65), ...5088 (19.89 z2.66), 4180271774920569088 (19.52 z2.65); all pm,plx ~0. Needs XP spectra, claims, 4th image.
T1 ALREADY CLAIMED: github.com/macrogrants/skydex PR #1822 (three-image naked cusp group lens)
T2 = J2037-6022 (309.358545 -60.378978) three z~2.8 QSOs 3.8/10.1/12.7": no claim found so far.
A: 368,993 systems n3-8 -> 156,895 >=3 clean comps -> 43,933 |b|>12 etc -> 1,800 compact(<5.2") hes>.6 -> 44 star-free (10 known) -> 34 to view (W.pkl)
A: viewed 34, no quad (stars, galaxy fragments); rest outside LS coverage
T2 checks: LS DR10 g-r .32/.39/.48, W1 excess all; A G var chi2r 23.5, C 6.0, B 1.8; no bright galaxy between (z>22) => triple quasar more likely than lens; B weakest (flags 2076, alt z 1.575, dz A-B 1.5 sigma). Chance triples expected 0.0027 (smooth), VizieR/IRSA/NED unreliable today.
