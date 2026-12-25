# L8P: prior-claims check, lead 8 (three late M dwarfs, dark companions of 0.11-0.125 Msun)

**1 VERDICT: weakened.** The idea, and one of the three stars (2179436456644102912), were already singled out in a public GitHub log on 23 Dec 2026. The other two are only rows in official tables, with the same masses; I found nobody who singled them out.

**2 Numbers** (published values looked up, not refitted; Msun)
| DR4 id | hunter | nss_masses m2 (range), flux ratio | DPAC m2_dark (validation table) | P (d) |
|---|---|---|---|---|
| 4906032943405291776 | 0.125 (.121-.129) | 0.118 (.114-.123), 0 | 125.0 MJ = 0.119 | 593.2 |
| 6805951244786192768 | 0.108 | no value (.097-.117), 0-0.05 | 104.4 MJ = 0.100 | 1331.8 |
| 2179436456644102912 | 0.122 (.120-.123) | 0.119 (.115-.124), 0 | 125.4 MJ = 0.120 | 763.4 |

Official primary masses: 0.099, 0.105, 0.156. GAMS uses 0.223 for 2179..., so its host mass is not settled.

**3 Tests**
- Ids searched as text and binary inside the shared Zenodo/GitHub archives, 14 more Zenodo records and 14 more GitHub projects: no hit. 19 paper texts: no hit.
- Class size: the official validation table (strict sample) has 178 orbits with m2_dark 95-140 MJ and host < 0.12 Msun; 21 have a/err > 20, 8 of those with M_G > 13. Our three lead those 8.
- Boring explanation, not tested here: a close pair of faint STARS. The GitHub author first proposed a "forbidden band" for such masses, then withdrew it: star pairs of 0.1+0.1 to 0.2+0.2 Msun shine enough to pull the photocentre back to the same wobble. Only a light limit separates them. "Must be brown dwarfs" does not follow from the mass alone.

**4 Prior claims**
- **Singled out (2179... and the class):** github.com/Zer0codestuff/exploringtheuniverse, `programs/planets/LOG.md`, goal B2, 23 Dec 2026: "unresolved pairs of brown dwarfs posing as one companion (Gl 229 B)". 128 stars pass its cuts; 2179436456644102912 (120 MJ) is among four "best objects seen". Its finished write-up ("hidden-pair-of-brown-dwarfs") is on another star, 1635111852228375168 (128 MJ, light < 1.3%). In the log I read, 2179... gets no light test by name. Its sample stops at M_G 14, so 4906... (14.5) and 6805... (14.1) fall outside.
- **Listed, not singled out (all three):** nss_two_body_orbit (Orbital and OrbitalAlternative), nss_masses, and nss_orbital_alternative_validation_criteria_k1_a0 (strict sample; no candidate number, not gold, p_dark empty). Not in gaia_exoplanet_candidates, nss_multiple_orbits or nss_resolved_pair.
- **GAMS:** 2179... has p_ms = 0, p_tr = 1, i.e. above the single main-sequence companion limit and inside the triple limit. The other two have no_m1, so are unclassified.
- **DR4 paper 2612.06171:** its brown-dwarf list stops at 100 MJ dark.
- **Class precedents:** Gl 229 B (arXiv 2410.11953); HIP 79431, a brown-dwarf pair in an M-dwarf system (2612.27749).
- **Before DR4:** 2179... is in the accelerating-star list J/AJ/165/193 and Kervella J/A+A/657/A7 (RUWE 6.4, 0.14 Msun). 2MASS J21401056+5916351, J20543137-2413227, J00172104-5927133. No spectral type or known multiplicity found.
- **Our own leak:** GitHub code search finds all three ids in this project's public repository (`results_B/h/bdmass/notes.md`). Not independent.

**5 Failed or not done**
- GitHub API and archive download refused the Zer0codestuff repository. I stopped there, so its 128-star list (`bdlist.txt`) and write-up are unread; whether our other two appear in them is unknown (its M_G cut suggests not).
- SIMBAD is offline.  VizieR rows were read only for a few catalogues. WDS, ExoFOP and VSX were not queried by name.
- Zenodo files over 120 MB skipped.
- One download (skydex, 516 MB) broke the 300 MB rule; searched, no hit, deleted.

**6 Probability**
- (a) Orbit and dark-mass value real: 0.9. Companion a brown-dwarf pair: about 0.35 without a light test (my judgement).
- (b) Unreported as singled-out objects: 4906... 0.85, 6805... 0.85, 2179... 0.05. The class as a new idea: 0.05.

**7 Wrong or incomplete in the hunter's text**
- "None of the ten IDs" in three papers is true, but the notes miss the official masses and the GitHub claim.
- "Needs a pair, each .05-.08 Msun" is too strong unless pairs of shining stars are excluded.
- "Never classified" (GAMS no_m1) is true of GAMS only: Gaia publishes masses for these stars.
