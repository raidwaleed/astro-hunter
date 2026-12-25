# Wave 7 results: Vela and Carina (2026-12-25)

**No new planet candidate.** All 13,898 stars of the fixed list were searched, every one with status OK. The plan (`PLAN.md`) was not changed.

| Step | Number |
|---|---|
| Stars searched | 13,898 |
| Some signal at S/N 7 or more | 4,639 |
| Passed every automatic gate | 77 |
| Dip from a neighbouring star (`NEB`) | 55 |
| Position unclear | 12 |
| Dip from the searched star | 10 |
| Unlisted and still standing after the checks | 0 |

Per star searched, the gates passed about as many as in wave 6 (77 of 13,898 against 284 of 55,539), but a smaller share came from the
star itself (10 of 77 against 50 of 284). That fits the crowding expected in `PLAN.md`.

## The dips from the searched star

| TIC | Period (d) | Size if a planet (Earth radii) | Outcome |
|---|---|---|---|
| 806647332 | 2.8607 | 2.5 | TOI-6704.01, official candidate |
| 44997521 | 3.5494 | 12.8 | Listed in T16 |
| 375442226 | 7.0883 | 4.5 | Listed by eumemic/exoplanets |
| 304655480 | 6.7474 | 3.1 | Listed by eumemic/exoplanets and others |
| 458191673 | 2.5707 | 2.5 | Listed by eumemic/exoplanets |
| 44516598 | 12.0491 | 2.5 | In the RAVEN signal list (Zenodo 19661443; not among its vetted signals); also in eumemic/exoplanets |
| 355461580 | 0.7355 | 14.1 | Two stars: alternate dips differ, 49.5 and 46.2 ppt (8 sigma). Listed as variable in VSX |
| 359361449 | 1.3154 | 12.9 | Two stars: alternate dips differ, 25.5 and 29.4 ppt (13 sigma). In VSX as a rotating variable |
| 911913291 | 0.5173 | 7.6 | Smooth wave over the whole cycle, not a dip; a G = 11.6 star lies 2.3 arcsec away |
| 220635780 | 0.6928 | 7.0 | Dip centred 6.5 arcsec south; the eclipsing binary Gaia DR3 5358777201421956224 is 7.3 arcsec south (VSX period 0.678 d) |

## The unclear positions

- Listed: TIC 102840237 (TOI-815.01, whose host is 6 arcsec away) and TIC 806647328 (TOI-6704.01, a duplicate entry of the star above).
- **TIC 190500036** (56 light-years, would be 1.0 Earth radius at 9.34 d): false alarm. 481 ppm in QLP, but 71 +- 54 ppm over ten transits in
  the SPOC two-minute data (`checks/ind.py`). Two other projects have the star in their target lists only, not as a signal.
- TIC 296085830: dip 2 arcsec from a neighbour 35 arcsec away; three times the period fits better (S/N 15.1 against 10.4).
- TIC 302658664: dip 1.7 arcsec from TIC 302722512, a giant of 10.7 solar radii; a planet cannot make this dip on a 4.26 d orbit.
- TIC 304170889, 134722156: one sector makes most of the dip (S36, S99).
- TIC 178656595, 191923245, 454329319: depth changes between sectors by a factor of 2 to more than 10, and the position is not on the star.
- TIC 34066868, 439722785: dip 30 +- 9 and 21 +- 7 arcsec from the star. Most likely neighbours; not proved.

## Neighbours that could host a planet

Seven dips fall on a neighbour brighter than, or less than one magnitude fainter than, the searched star (`checks/hosts.py`). Not planned in advance.
TIC 290365683 (3.6242 d) loses 0.90 +- 0.06 % in a 3 x 3 pixel box and was followed up: Gaia DR4 splits it into two stars (G = 14.7 and 15.3) with
parallaxes of 0.40 and 0.30 mas, and there is a second dip of 0.20 +- 0.04 % half a cycle later. An eclipsing pair. TIC 102840239 is TOI-815. The
other neighbours were not followed up.

## Limits

- No made-up planets were injected here, so how many real ones the search would miss in this crowded field is not measured. Wave 6's figures need not apply.
- The lists checked are TOI, CTOI (both of 25 December 2026), T16, RAVEN, two eclipsing-binary tables, VSX for five of the unlisted ones and 15 GitHub projects.
- "Listed by" means that the project names the star with this period or as a candidate; it says nothing about whether the signal is a planet.
