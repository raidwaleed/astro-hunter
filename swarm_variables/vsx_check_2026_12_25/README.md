# HD 166803: eclipse times remeasured before the VSX submission (25 December 2026)

HD 166803 = TIC 108882149 = ASAS J181256-1511.5 (VSX OID 413936, listed as MISC, 663 d). TESS shows eclipses, so the draft revision proposes type EA.

| | Draft (sectors 91 and 92) | Remeasured (sectors 80, 91 and 92) |
|---|---|---|
| Period (d) | 6.426642 | **6.42657 +- 0.00004** |
| Primary minimum (BJD TDB) | 2460781.25807 | **2460781.2551 +- 0.0007** |
| Secondary at phase | 0.532 | **0.531** |

- Six primary and eight secondary eclipses. Depths: about 6.1% and 2.1% in the TESS band.
- The secondary eclipses alone give 6.42644 +- 0.00006 d, 1.8 sigma from the primary value.
- Single times scatter by 2 to 7 minutes, more than their formal errors, because the star also varies between eclipses.
- `python3 timing.py DIR` needs `DIR/hd80/c.zip` (TESScut, sector 80, 15x15 pixels) and `DIR/hdfits/` (the two SPOC 2-minute light curves from MAST).
