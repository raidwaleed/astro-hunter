dwarfgal notes. Known this month: 2612.35461 (Her II, Peg VIII; XP-giant seeds), 2612.17300 (160 LS DR11 candidates), 2612.39517 CCATS, 2612.26445 AstroLink.
Plan: RR Lyrae seeds (nobody listed uses them in DR4): RRL pairs/groups + comoving isochrone stars around distant RRL.
Gaia async limits: 60 s, 50,000 rows.
Validation (s.py, known centres): Peg VIII T=8.6, Her II 3.6; ~27/38 known MW dwarfs T>5. Query form: literal source_id ranges (upload joins time out).
Search (run.py): field RRL dm>17.6 seeds + null = same seeds shifted 0.8 deg in Dec. out/*.pkl
RRL pair excess overall: none over expectation (pairs.csv).
Blind run recovered Pegasus VIII as the top hit (RRL seed, T=7.6). Rest similar to null; LS check via ls.py/ls_top.py
FINAL: 13,488 real seeds vs 13,488 shifted-null: T>4 36 vs 38, T>5 7 vs 10, T>6 3 vs 3, T>7 1 vs 1. Only real survivor = Pegasus VIII (already published 2612.35461). LS matched filter on the others: nothing >2.5 sigma. No leads. LS pass incomplete for the remaining T>3.4 seeds.
