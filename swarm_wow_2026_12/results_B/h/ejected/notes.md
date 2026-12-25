# ejected notes
Plan: A) fast DR4 RV stars -> orbits back vs ~160 GCs (M15 star J0731+3717 = control). B) stars around each GC whose relative PM points straight out of the core + CMD. C) young blue runaway pairs/young clusters. Null = shifted/rotated clusters.
- WARNING: big Gaia queries return at most 50,000 rows silently; split them.
- Gaia queue (3 slots shared) is the bottleneck: use fewer, bigger queries via tools.py only (no direct calls).
