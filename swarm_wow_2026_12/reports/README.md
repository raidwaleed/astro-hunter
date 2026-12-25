# One-page reports on the four strongest leads (25 December 2026)

All four objects are unconfirmed candidates. Reports 1 and 4 were each emailed to one expert on 25 December; reports 2 and 3 have not been sent.
Report 4 was updated after it was sent: the emailed version (commit 6841a11) does not mention the August 2026 burst.
Reports 2 to 4 were updated on 25 December after a deeper paper search: see [PAPER_SEARCH.md](PAPER_SEARCH.md).

1. `1_NVSS_J145824-373010.pdf`: radio source that faded about 80 times in a nearby galaxy
2. `2_2CXO_J184508.9-030446.pdf`: X-ray source with an 8.97 s pulse in one 2009 observation
3. `3_GALEX_J20530+0410.pdf`: hot subdwarf fading for more than a century
4. `4_Gaia_DR4_4223502720986764672.pdf`: star with a 244 s pulse that is slowing down, in a 3.73 h orbit: see [SLOWDOWN.md](SLOWDOWN.md)

New check for report 3: the Harvard plate fade was remeasured from freshly downloaded DASCH light curves
(APASS B calibration, plates deeper than 14.8). Slope before 1956: +9.2 +- 0.6 mmag/yr. 27 comparison hot
subdwarfs give a median of -2.0 with a scatter of 1.3, and none fades.

`scripts/` holds the code for the measurements and figures. The paths point to a temporary work folder.
