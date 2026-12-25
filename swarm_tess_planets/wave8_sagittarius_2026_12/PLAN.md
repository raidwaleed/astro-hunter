# Wave 8: toward the centre of the Milky Way. Written before any star was searched (2026-12-25)

**Why here.** The gap map of wave 7 (`../wave7_vela_carina_2026_12/sky_map/`) has its lowest value here: 3 known TOI or CTOI hosts among K and M dwarfs
at Galactic longitude 350 to 40, latitude -15 to +15, where 25 are expected for the dwarfs and TESS sectors available (12 %).

**What to expect.** Most stars have only about two sectors, so long periods and shallow dips will be missed and a dip is harder to confirm. The field is at
least as crowded as Vela and Carina, where 10 of 77 passing signals came from the searched star. Finding nothing is the likely outcome.

**Selection.** Galactic longitude 350 to 40, latitude -15 to +15. All other cuts, the order of work and the code as in wave 7 (`select_region.py`): QLP
sectors 1 to 105, at least two of them, no TOI or CTOI (lists of 25 December 2026), stars searched in wave 6 left out.

**Search and gates.** The unchanged wave 6 code (`survey.py`, `search.py`, `measure.py`, `gates.py`), then the checks used in wave 7: known lists, position of the
dip in the images, depth by sector, SPOC data where they exist, catalogues of variables, and by eye. Nothing is tuned on these stars.

**New in this wave: the miss rate.** Made-up planets (0.6 to 12 d, 1.5 to 11 Earth radii, log-uniform) are put into the light curves of 600 randomly drawn stars
of the list and searched blind with `inject.py`. The share found and passing the gates is reported by size and period.

**If the run stops early**, the number of stars searched is reported, not the number selected.

**Star list, fixed before the search started.** 62,690 Gaia dwarfs, 35,060 with a QLP entry, 26,326 with 9 < T < 14, 22,409 single by the Gaia cuts, 22,404 without a
TOI or CTOI, 11,801 with two sectors, less 1,387 searched in wave 6: **10,414 stars**, 2.6 sectors each on average (6,721 have exactly two).
