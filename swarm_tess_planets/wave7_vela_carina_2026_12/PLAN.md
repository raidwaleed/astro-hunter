# Wave 7: the southern Milky Way in Vela and Carina. Written before any star was searched (2026-12-25)

**Why here.** For every patch of sky (3,072 of them) the number of TOI and CTOI hosts among K and M dwarfs was compared with
the number expected from the count of such dwarfs (Gaia DR3) and of TESS sectors. Within 15 deg of the Galactic plane it is
0.67 +- 0.05 of what is expected, against 1.09 to 1.38 beyond 20 deg. The lowest values (0.1 to 0.2: Centaurus, Lupus, Scorpius, Ara) are
largely covered by wave 6. Of the stretches that wave 6 did not touch, Galactic longitude 260 to 280 has the best mix: 24,297 dwarfs,
9.2 sectors each, 13 known hosts where 26 are expected. Sagittarius and Ophiuchus are emptier but have about 2 sectors.

**What the gap does not prove.** The Milky Way is crowded and TESS pixels are 21 arcsec wide, so dips there are diluted and
false alarms from neighbours are more common. Part of the gap is that, not neglect. Expect more background eclipsing binaries.

**Selection.** Galactic longitude 260 to 300, latitude -15 to +15. All other cuts as in wave 6 (`select_targets.py`), except that any
QLP sector from 1 to 105 counts, not only 100 to 105. Stars searched in wave 6 are left out. Order of work: expected signal, as in wave 6.

**Search and gates.** The unchanged wave 6 code: `survey.py`, `search.py`, `measure.py`, `gates.py`, then the same checks by hand.
Nothing is tuned on these stars. If the run stops early, the number of stars searched is reported, not the number selected.

**Star list, fixed before the search started (15:48 UTC).** 45,308 Gaia dwarfs, 28,443 with a QLP entry, 21,335 with 9 < T < 14, 17,308 single by the
Gaia cuts, 17,283 without a TOI or CTOI, 16,935 with two sectors, less 3,037 searched in wave 6: **13,898 stars**, 6.6 sectors each on average.

**Is the gap only a delay in the official lists?** No. Leaving out sectors 97 to 105 or 87 to 105 changes the Vela and Carina ratio only from 0.55 to
0.53 or 0.57, and Centaurus to Ara from 0.24 to 0.29 (`sky_map/robust.py`).
