# Group F, "things that change": results (25 Dec 2026)

8 hunters, then 4 skeptics (two of them took a second batch), then a judge check on raw data.
Everything here is an **unconfirmed candidate**. "Unreported" means only that our searches found nothing. SIMBAD,
the live VSX and TNS did not answer or block scripts, so those three need a check by hand before anyone claims anything.

## Survivors, best first

### 1. Fifteen F stars that each brightened by several percent for months (a group, not one star)
Gaia DR4 shows quiet F stars (about 7,000 K, G 11.7 to 13.4) that jump by roughly 5 to 13% and return to normal over
weeks to months, more strongly in blue than in red. Figure: `judge/group.png`.
- **Not calibration:** 44 to 59 field stars around each of the first eight did not move at the same times (0.2 mmag or less).
- **Blind repeat on 2,951 fresh, fainter stars:** in the same F-star box, 8 single brightenings against 1 dip; in the other
  boxes, 16 against 22 (Fisher p = 0.013 one-sided, 0.023 two-sided; recomputed by the judge). Seven of the 8 look like the
  first group. That is moderate evidence, because the first box was drawn after seeing the first stars.
- **Second dataset:** weak. Only 5495323759453731328 has a hint (NEOWISE W1, 15 +- 3 mmag brighter, and one of its two
  visits came after Gaia was back to normal). The other stars rest on Gaia alone.
- **Partly known:** the brightest example, TYC 7610-01285-1 (4803275133590057472, not counted in the 15), was described on
  23 Dec 2026 in Zenodo 25581101, with TESS, ASAS-SN and NEOWISE support. Its author must get the credit.
  5495323759453731328 is listed there but marked "not examined". The other 14 are not in the main tables of the two
  Zenodo releases (25581101, 25384688). We found no paper on such a group.
- **What it may be (no spectra):** an outburst in the star's outer layers, or in a faint accreting companion such as a white
  dwarf. The extra light is at about 9,000 to 12,000 K for the first eight stars.
- **Caveats:** a few have smaller extra bumps (5630828263957402240 has a clear second one); a fast rise with a slow fade is
  not general (4 of the 8 blind events). The seven new stars are not vetted for neighbours or literature.
- **Odds:** events real 97%, unreported as a group 75%.
- **Would settle it:** ASAS-SN light curves of all 15, then spectra of two or three to look for a companion.
- First eight: 5495323759453731328, 572050405006039680, 268743186114277248, 3141120625377122944, 3163910134163924480,
  2627646732401762304, 5630828263957402240, 3021604948386994560. Seven from the blind test: 1887459528970229504,
  5282525485903107200, 5589703436703063296, 3436096638506327168, 5598401844995304064, 4052460935585562240, 1962894101178274944.

### 2. GALEX J20530+0410: a hot subdwarf that has faded for 130 years and is still fading
RA 313.25433, Dec +4.17639, Gaia DR4 1734533812483812736. About magnitude 13.0 on Harvard plates in 1885-1905, 13.4 in
the 1940s, 14.1 today. On plates from 1895 and 1901 it is as dark as stars of 12.6 to 12.9 (`s/s2/cut2.png`).
- **Skeptic:** slope +0.0092 +- 0.0009 mag/yr before 1956; none of 110 similar hot subdwarfs does this (scatter 0.0015).
  Colour effects, plate limits and blends ruled out. The slope still differs somewhat between plate series.
- **Judge check, independent of the plates:** in Gaia DR4 (2014-2020) it fades by 5.3 +- 0.4 mmag/yr. 302 comparison subdwarfs
  have a median of -0.4 and a scatter of 0.7; one of them fades as fast.
- **Listed as:** a hot subdwarf, and a small-amplitude pulsator in VSX. We found no mention of the fade.
- **What it may be:** a star changing within a human lifetime, for example after a shell flash. Speculative: we found no spectrum.
- **Odds:** real 95%, unreported 85%. **Would settle it:** one good spectrum.

### 3. Gaia DR4 506347305284704896: a star that jumped about 3 magnitudes in 2012 and has faded ever since
01:56:23.4 +59:09:37 (ZTF19abwsbyg). i-band 19.9 before, 16.7 after; the rise came between Dec 2011 and Sep 2012 and the peak
was not seen. In ZTF, r went from 18.62 (2018) to 19.70 (2025) (`h/ztframp/lead1.png`; fade refitted by the judge).
- **Skeptic:** 147 neighbour light curves are flat. The fading light also has a 5.18 day period, found separately in ZTF r
  and Gaia G (`s/s1/per.png`); the phase in the early Gaia data is off by about 0.15.
- **What it may be:** a decade-long outburst of gas falling onto a small, probably young star. A nova missed in 2012 is
  unlikely but not excluded. Against a young star: no H-alpha or strong infrared excess, and no clear young group.
- **Listed as:** a variable without a nature (Mowlavi 2021, ALeRCE, Lasair). No outburst report found.
- **Odds:** real 99%, unreported 75%. **Would settle it:** one spectrum plus JHK photometry.

### 4. PGC 2455498 (SDSS J172005.27+535702.8): a strong infrared flare in a small active galaxy
260.0219 +53.9508, z = 0.0298. W1/W2 13.54/13.33 in 2010, 12.35/11.71 in early 2014, a smooth fade to 13.60/13.47 by about 2018,
flat since. Best reading: dust glowing after a star was torn apart, or an outburst of the active nucleus. The rise fell in a gap
in the data, so the two cannot be separated. The host is a known active-nucleus candidate (arXiv 2609.02179) and VarWISE lists the
flare automatically. Several infrared-flare lists were not checked. **Odds:** real 99%, unreported 65%, truly rare 35%.

### 5. K 2-16: a planetary nebula star that brightened by about 3 magnitudes since the 1920s
251.20439 -28.06797. 15.3 in 1910-30, 14.4 in 1930-53, 12.3 now; 21 field stars are flat. It was already called "probably variable" in
2001 and a possible "born-again" star, but we found no century light curve in print. Clearing dust would also explain it.
**Odds:** real 95%, unreported 75%.

## Weakened (real, but probably ordinary or partly known)
- **V510 Pup:** about 3 mag brighter since the 1920s on plates; a well-studied dusty binary, and a brightening was hinted at in 1999-2001.
- **Rubin 170587117094174806** (60.95370 -49.91767): seen at two epochs 172 days apart (July and Nov-Dec), with a gap between. Not
  hostless: Euclid shows a faint source 0.15" away. Probably a long-lived supernova; not on TNS by a broker lookup.
- **Rubin 170587117029687466:** probably an ordinary supernova in a faint galaxy.
- **PGC 31715:** infrared outburst in a known Seyfert 2; it was already rising in 2010.

## Refuted or already known
- **White dwarfs with periods of 8.86, 24.41 and 29.13 (true cycle 58.27) minutes:** all real (the judge recovered each period too), none new.
  WDJ162009.53+125646.75, WDJ035315.71+095633.81 and WDJ232029.82-175734.43 (34.06 min) are in Lin et al., arXiv 2608.19493. WDJ202252.04+374419.77 was
  named on GitHub (Skydex) on 22 Dec 2026.
- **TYC 7610-01285-1** and the dip of **2177632840950804352:** both in Zenodo 25581101.
- **PGC 2447040:** not a single flare; it was already bright in 2010.
- **SN 2025ztn, "light before the explosion" in TESS:** an artefact of image motion.
- **SN 2026afrp:** a real but ordinary rise in TESS.
- **AT 2026akxl** and **ZTF24abdiwiy** (= AT 2024qjn): both on TNS; the second is an ordinary supernova beside a lens candidate.

## What was searched
| Topic | Searched | Outcome |
|---|---|---|
| rubinalert | 4,683 "SN" and 2,258 "asteroid" class objects (ALeRCE), 1,633 Fink hostless; 220 known TNS objects recovered | 2 weak |
| ztframp | 736 smooth Gaia DR4 variables, 276 with ZTF in two bands; 0 passes on shuffled data and on 360 comparison stars | 1 survivor |
| ztffast | 4,279 white dwarfs, 2,460 with the corrected search; null 4 of 393 against 464 of 2,024 real | all known |
| plates | 5,114 Harvard light curves; about 10 historical novae and similar recovered; slow-change null 0 of 2,820 | 3 real |
| brightonce | 5,093 Gaia light curves of bright stars (G 6 to 12.5), plus 2,951 in the blind test. No known event was recovered through the full pipeline | the F-star group |
| irtransient | 9,843 galaxy positions in NEOWISE; 6 known flares recovered. The cut that found no. 4 had a high null (7 against 19) | 1 survivor |
| snrise | 1,056 supernovae, 74 TESS cutouts of 63 of them. Bumps under about 12% were not testable in half the cases | nothing |
| lensedsn | 33,467 lenses against ALeRCE, BTS and Gaia alerts (62 matches, 2 when shifted); SN 2025wny recovered | nothing |

## Checks that failed or were not done
- SIMBAD, live VSX and TNS itself for everything; ATLAS and ZVAR (login needed); ASAS-SN light curves.
- VizieR, IRSA and NOIRLab were down or slow at times, so some catalogue checks are missing; each is named in the notes.
- Skydex was searched only in the files one skeptic had saved, not the whole project.
- About 2,500 lower-priority bright stars, 366 southern faders and 1,819 white dwarfs were not searched fully.
- The judge did not re-fit numbers 4 and 5; those rest on a hunter and a skeptic who agree.

Details: `h/<topic>/notes.md` (hunters), `s/<n>/notes.md` (skeptics), `judge/` (final checks).
