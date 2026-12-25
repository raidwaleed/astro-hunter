# ejected notes
Plan: A) fast DR4 RV stars -> orbits back vs ~160 GCs (M15 star J0731+3717 = control). B) stars around each GC whose relative PM points straight out of the core + CMD. C) young blue runaway pairs/young clusters. Null = shifted/rotated clusters.
- WARNING: big Gaia queries return at most 50,000 rows silently; split them.
- Gaia queue (3 slots shared) is the bottleneck: use fewer, bigger queries via tools.py only (no direct calls).
- Lead: near NGC 6752, DR4 6439846445770281472 RV 363, points back to core 1.04 Myr ago, vej 400, feh -1.86 (XP) vs -1.55. Checking.
- B (46k stars, RV+plx>10sig, v>300; 1/2 sky): feh-matched traceback hits 223 real vs 215 time-reversed: no excess, no individual lead.
- A (~45 GCs |b|>8-10, cones 1-2.2 deg, RV stars): feh-matched rotation null expects 0.27 at q<1 (obs 1), 1.64 at q<1.5 (obs 4). Fast (>300) q<1 expects 0.025 (obs 1 = the NGC 6752 star). Star is Galaxy-bound (v_gal 279 km/s).
- NGC 6752 star REJECTED: too metal-poor. Same-catalogue comparison: J/A+A/687/A177 -2.83 (members -1.80+-0.2), J/ApJ/984/58 -1.95+-0.04 (members ~-1.32), SkyMapper -2.6, GALEX -2.6; also 0.03 mag bluer than the cluster RGB. Halo interloper.
- B final: 162,614 fast stars (~83% of sky); metal-poor subset 11,469 x 60 clusters: 60 real vs 44 reversed at s<0.2 kpc, 240 vs 250 at s<0.4. No usable excess.
- 187607611763282432 (would trace to M22, v_gal 850): RV +816 is at S/N 2.4, outlier prob 0.53: treat as spurious RV. Same for other |RV|>550 rows.
- C (young pairs) NOT done. FINAL: no leads.
