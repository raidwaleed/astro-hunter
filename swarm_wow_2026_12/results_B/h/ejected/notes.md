# ejected notes
Plan: A) fast DR4 RV stars -> orbits back vs ~160 GCs (M15 star J0731+3717 = control). B) stars around each GC whose relative PM points straight out of the core + CMD. C) young blue runaway pairs/young clusters. Null = shifted/rotated clusters.
- WARNING: big Gaia queries return at most 50,000 rows silently; split them.
- Gaia queue (3 slots shared) is the bottleneck: use fewer, bigger queries via tools.py only (no direct calls).
- Lead: near NGC 6752, DR4 6439846445770281472 RV 363, points back to core 1.04 Myr ago, vej 400, feh -1.86 (XP) vs -1.55. Checking.
- B (46k stars, RV+plx>10sig, v>300; 1/2 sky): feh-matched traceback hits 223 real vs 215 time-reversed: no excess, no individual lead.
