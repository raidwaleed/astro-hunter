# L2D: data check of TIC 401319657 (Gaia DR4 6160407798952103936)

**1 VERDICT: survives.** The 2023 TESS dip is on the star and has no instrumental cause I could find, and the 2017 Gaia pair is a real dimming in G at the TESS depth. Still an unconfirmed candidate: an unresolved eclipsing pair is not excluded.

**2 Numbers (fresh TESScut pixels, my own photometry and fit)**

| Quantity | Mine | Hunter |
|---|---|---|
| TESS mid-time (BTJD) | 3050.029 +- 0.003 | 3050.029 |
| k, for b = 0 to 0.8 | 0.125-0.143 (+-0.003 each) | 0.127-0.137 |
| Radius (R* = 0.73 Rsun assumed) | 0.89-1.01 RJ | 0.89-0.97 (1.0 at b=0.8) |
| Duration T14 | 6.75-8.15 h | 6.8-7.5 h |
| chi2 with / without transit (230 bins) | 224 / 807 | 775 / 1072 (1,123 points) |
| Circular-orbit P | 69-195 d for b <= 0.7; 317 d at b=0.8 | 70-190 d |
| Gaia G, catalogue median | -1.70, -1.90, then -0.23 % | same |
| Gaia pair, local baseline | G -1.92+-0.18, BP -1.70+-0.40, RP -1.75+-0.38 % | not given |
| Gaia mid-time | 915.02 +- 0.03 | 915.02 +- 0.02 |

Periods above 60 d with no contradiction: 64.70, 68.87, 79.08, 85.40, (92.83), 101.67, 112.37, 125.59, 142.34, 194.09, 237.23, 305.0, 427.0, 711.7 d, plus 2135 d. This matches the hunter's list. 92.83 d is untested, not passed: its only S37 epoch (2307.41) is in heavy scattered light. All even n fail on S101 at 4117.55 (0.06+-0.09 %).

**3 Tests**
- *On target:* the difference image shows one source, 1.1+-2.1 arcsec from the star. Box depths are 1.62+-0.10, 1.38+-0.11 and 1.06+-0.13 % in apertures of 1.3, 2.1 and 3.1 px. Lost counts (7.8, 9.7, 9.9) fit a dip on the star diluted by neighbours. The three Gaia neighbours within 20 arcsec are each under 1 % of its flux, too faint to cause it.
- *Instrument:* no quality flags within 0.5 d. Nearest flagged momentum dumps are at 3048.33 and 3055.30; the dip is 1.7 d from the nearest data gap. Background rises smoothly, with nothing matching ingress or egress. Pointing untested (POS_CORR is zero in these cutouts).
- *TESS control:* 380 shifted boxes in S64 give a largest dip of 0.68 % (scatter 0.14 %) against 1.62 %. S101 maximum 0.29 %. S10 and S37 controls reach about 1.5 % with errors near 1 %. No other convincing event in the four sectors.
- *Gaia per CCD:* at 914.931 eight of nine AF CCDs are 1.6-2.2 % low (one reads -0.24 %); at 915.107 all eight valid CCDs are 1.35-2.2 % low. The separate sky-mapper fluxes agree (-1.7, -2.1 %) and recover to -0.5 % at 915.181. One CCD in each low pass carries flag 128; the medians do not depend on it.
- *Same-scan control (strongest):* 58 field stars (G 12.5-15.8, within 0.3 deg). Those seen in the same three scans have median changes of -0.02, +0.14 and -0.03 %, scatter about 0.3 %.
- *How often do such pairs occur?* Among 53 quiet stars, 2 of 2,187 consecutive pairs were both over 1 % low; both look suspect (one has flag 128 on nearly every CCD and an 8 % drop, the other RP 8 % high).
- *Starspots:* this star does vary slowly (G down to -1.5 % near BTJD 21-49), but spots cannot recover 1.7 % in 1.8 h.

**4 Prior claims:** not searched (P checker's task). It has a row in DR4 `vari_rotation_modulation`.

**5 Failed or not done:** MAST product search (SPOC/QLP) gave no usable answer, so there is no cross-check with a pipeline light curve. TESScut also lists S102, but the star is off the exposed pixels there. Companion mass limit, stellar radius and mass not re-derived. No injection test. Comparison sample was 58 of 221 stars (slow service).

**6 Probability:** (a) TESS transit-like event real and on the star 0.98; Gaia pair is the same object 0.92; both as described 0.90. (b) Unreported: not assessed.

**7 Hunter's text**
- No material error in the numbers I re-derived.
- "One BP point does not follow" is correct, but the two BP points average -1.7+-0.4 %, consistent with G.
- Missing caveat: Gaia's astrometric solution used none of the three BTJD 915 transits. This is a time-based exclusion: three field stars show the identical list of nine unused transits. Comparison-star photometry is normal then.
- 92.83 d should be marked "untested".
