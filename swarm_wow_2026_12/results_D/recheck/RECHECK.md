## Recheck by the session lead (2026-12-25, separate code, fresh archive data)

Files are in `recheck/`. All three objects are unconfirmed candidates.

### 1. Asteroid pair (48514) 1993 FN22 - 2014 QS487: holds, best lead
- Fresh JPL orbits, 30 x 30 clones drawn from the JPL covariances, eight planets plus Ceres, Vesta and Pallas,
  random Yarkovsky drift, integrated back 6,000 years.
- Every clone pair crosses in orbital longitude: median 2,190 years ago (5-95%: 1,990-2,630). Nominal crossing: 2,230 years.
- Separately from that, the node, perihelion and orbit-shape differences shrink to their minimum at the same time:
  the orbit difference falls from 1.95 m/s today to 0.039 m/s at 2,330 years, then grows again.
- **Null test:** 660 fake partners in two batches (60, then 600), with offsets of the same size as the real one.
  499 cross in longitude within 6,000 years, and none does so with an orbit difference below 0.2 m/s. In the batch of 600 the
  closest is 0.23 m/s and the median 2.4 m/s. The real pair: 0.08 m/s. So an accidental match this good happens in
  fewer than about 0.5% of cases (95% confidence).
- **Already listed?** Neither name appears in the Johnston pair list, Pravec et al. 2019 (paper and supplement) or
  arXiv 2107.10345. The control pair (63440) was found in the first two sources but not in 2107.10345, so that last
  one is a weaker check. One web search found nothing.
- **Not done:** no lightcurve or spectrum compares the two bodies; close-approach distances were not recomputed here;
  Wang & Xu 2025, VizieR and SIMBAD were not checked; the model has no relativity or non-gravitational outgassing.
- **Would settle it:** colours or spectra of both bodies, and a rotation period for the primary.

### 2. Asteroid pair 2010 MA151 - 2017 BD92: pair looks genuine, age is NOT established
- Nominal longitude crossing 2,830 years ago; 81% of clone pairs cross within 6,000 years (median 2,715, 5-95%: 2,160-3,965).
- **Null test weakens the age:** of 60 fakes, 17 cross and 3 do so below 0.1 m/s, like the real pair (0.066 m/s).
  The two orbits stay within about 0.2 m/s for the whole 6,000 years, so a crossing says little about when they separated.
- The case that they are a pair rests on how close the orbits are (skeptic's scan of 1.6 million orbits), which I did not repeat.

### 3. Ring galaxy WISEA J003015.70-222423.0 (RA 7.56544, Dec -22.40642): the ring is real, its type is open
- From the Legacy Surveys DR10 FITS images, median surface brightness in g is 26.61 mag/arcsec2 at 4-5" and
  25.72 at 7-8". The gap and ring also show in r and i, and more weakly in z.
- By eye: a round yellow core and a separate, nearly complete, bluer ring, brighter on the west side, with a faint plume to the south-east.
- That is Hoag-like, but a wound-up spiral arm or a disturbed ring fits too. No spectrum exists; the photo-z (0.216) could not be
  re-queried because NOIRLab Data Lab was down.
