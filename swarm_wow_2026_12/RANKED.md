# Rare-object hunt, 25 December 2026: one ranked list

One-page reports on the top four, with figures: [reports/](reports/README.md).

Added 25 December, 10:05 UTC, for NVSS J145824-373010: the 1990 PMN map at 4.85 GHz (SkyView) peaks at 88 mJy, 5.7 sigma, 26" from the
galaxy. The PMN map catalogue (Gregory+ 1994) lists it as 88 +- 14 mJy, 35" away with an error of about 23" per axis; the main PMN catalogue
(VizieR VIII/38) does not. The session on the owner's computer found the entry in NED. It makes the fade more secure, and the similar
brightness at 4.85 and 1.4 GHz may also fit an active nucleus. SIMBAD was still offline.

Added 25 December, 10:15 UTC, for the same source: its galaxy is one of 74 X-ray bright active nuclei in dwarf galaxies in Sacchi+ 2024
(arXiv 2406.01707, Table 2: 6dFJ1458243-373012, X-ray luminosity 6.5e41 erg/s, X-ray position 2.8" from the galaxy centre with an error of 1.7").
The hunt missed this paper; the session on the owner's computer found it through NED. The paper does not mention the radio source or its fade, and
neither do two later papers on such galaxies (arXiv 2509.22783 and 2604.27065). An ordinary active nucleus that faded is now the likelier
explanation, so the scores below, set before this, are too high for this lead. The Transient Name Server lists nothing within 60".

Added 25 December, 11:00 UTC, after a deeper paper search for numbers 2 to 4 ([details](reports/PAPER_SEARCH.md)):
- Number 4: a professional team took VLT spectra of it in 2025, now public, and it was already listed as a cataclysmic variable candidate. The 244.2 s pulse was not
  found reported. He II is weak, which is unlike most intermediate polars, but the hydrogen lines are wide, so the type stays open. Its "unreported" chance is now lower than shown.
- Number 3: it is also listed as the candidate central star of a possible planetary nebula, so it may not be an ordinary hot subdwarf. No report of the fade was found.
- Number 2: only catalogue entries, none with a period.

Added 25 December, 11:30 UTC ([details](reports/SLOWDOWN.md)):
- **Number 4 is now the strongest lead.** Its 244.2 s pulse is slowing down, by (-4.9 +- 0.3) x 10^-17 Hz/s, close to the two white dwarf pulsars with published rates.
  SkyMapper images from 2015 show the pulse too, 30 +- 10 s earlier than a steady slowdown predicts, so the rate may vary.
  No earlier report of this was found. It is still an unconfirmed candidate. The slowdown passed new tests on the 2018-2025 data, but the pulse has since faded and the star burst on 17 August 2026,
  which makes an accreting magnetic white dwarf (intermediate polar) at least as likely as a white dwarf pulsar. The scores below were set before this.
- Number 4, 15:35 UTC: The public GitHub project slopdealer/space-dealer-dr4-vst-harmonics-and-wd-pulsars (study AS-015, 6 December 2026, doi:10.5281/zenodo.25081522) lists this star as a possible white dwarf pulsar, without a pulse period. The session on the owner's computer read it and found no 244 s pulse or slowdown there. So the pulsar idea is theirs first; the pulse and the slowdown were still not found reported. Archived as https://doi.org/10.5281/zenodo.25633655 (version 1.1 has the corrected note).
- Number 3: a third data set, ZTF, also shows the fade, by about 3 mmag a year from 2018 to 2025.

Eleven groups (A to I, plus two checking groups), about 220 agents. **Every object here is an unconfirmed candidate.**
Nothing has been submitted anywhere, and nobody outside has checked any of it. Report 1 was emailed to one expert on 25 December.

Score = chance real x chance unreported x how remarkable (1 to 10). The chances are judgements by the checkers, not calculations.
Differences under about 1 point mean nothing. "Rechecked" means that this main session measured it again from the raw data with its own code.

| # | Object | What it seems to be | Real | Unreported | Score | Biggest doubt | Rechecked |
|---|---|---|---|---|---|---|---|
| 1 | NVSS J145824-373010 (224.6014, -37.5030) | Radio source in a small galaxy 360 million light-years away that faded about 80 times since the 1990s | 0.98 | 0.75 | 6.6 | Galaxy already listed as an active black hole (Sacchi+ 2024), so probably one that calmed down | yes |
| 2 | 2CXO J184508.9-030446 (281.2871, -3.0797) | X-ray source pulsing every 8.97 s in August 2009, gone by April 2010: magnetar or other neutron star | 0.93 | 0.80 | 6.0 | One observation, 86 to 92 photons | yes |
| 3 | GALEX J20530+0410 (313.2543, +4.1764) | Hot, stripped star that has faded for about 130 years and still does | 0.95 | 0.85 | 5.7 | No spectrum; cause unknown; may be the centre of an unconfirmed nebula | partly |
| 4 | Gaia DR4 4223502720986764672 (302.8994, -2.2280) | Star pulsing every 244.2 s in a 3.73 h orbit: possible white dwarf pulsar (three are known) | 0.98 | 0.65 | 5.7 | Could be an ordinary accreting magnetic white dwarf; professionals took spectra in 2025; a rival project was not checked | yes |
| 5 | TIC 253137685 (194.7546, -56.1637) | Object of about 90 Jupiter masses crossing a red dwarf every 41.918 d | 0.98 | 0.80 | 5.5 | Companion already a Gaia candidate; only the crossings are new | group A judge |
| 6 | IGR J19149+1036 (288.7367, +10.6108) | Known X-ray binary whose spin, 64.6 s, seems never to have been measured | 0.98 | 0.80 | 5.5 | One strong detection, near a detector edge | no |
| 7 | EPIC 251406241 (134.9513, +25.1465) | Jupiter-size body, one 14 h dip on a bright star | 0.90 | 0.80 | 5.0 | Single event | no |
| 8 | J222635.27-303939.6 (336.6470, -30.6610) | Quiet galaxy whose centre flared in 2019, followed by years of infrared glow | 0.98 | 0.70 | 4.8 | The official transient list (TNS) must be searched by hand | check 2 lead |
| 9 | TIC 401319657 (191.8419, -32.1393) | Jupiter-size body crossing an orange dwarf, seen by TESS and probably Gaia | 0.80 | 0.85 | 4.8 | Hidden pair of stars; period unknown | group A judge |
| 10 | WISEA J003015.70-222423.0 (7.5654, -22.4064) | Galaxy with a detached blue ring | 0.99 | 0.80 | 4.8 | True Hoag-type ring only about 0.35 | check 2 lead |
| 11 | J0230+5950 (37.5315, +59.8465) | Known dark companion of about 1.3 Suns; new link to the star cluster Stock 2 | 0.90 | 0.75 | 4.7 | Probably a heavy white dwarf, not a neutron star | group B session |
| 12 | Gaia DR4 506347305284704896 (29.0975, +59.1603) | Star that jumped 3 magnitudes in 2012 and has faded since | 0.99 | 0.75 | 4.5 | No spectrum | no |
| 13 | SDSS J083112.1+041525 (127.8006, +4.2564) | Gravitational lens with two images of a galaxy behind | 0.78 | 0.80 | 4.4 | Second image has no spectrum | group H session |
| 14 | V0366 Cyg (311.1242, +54.1019) | Pulsating star whose pulsations are tilted toward its companion | 0.85 | 0.85 | 4.3 | All evidence from one telescope | group G session |
| 15 | WD J2013-3000 (303.4554, -30.0098) | White dwarf fully eclipsed every 3.36 h by a dark Jupiter-size body | 0.97 | 0.70 | 4.1 | Known class; two rival lists not opened | no |

Close behind: TIC 324851034 (4.5, one 11 h dip), TIC 138440897 and TIC 275414495 (hot subdwarfs eclipsed by white dwarfs), WD J0344-4530 (light white dwarf
with an unseen compact companion), 5XMM J152304.6-443741 (one-hour X-ray burst, 4.8), YZ Cep (infrared jump of 2015, partly published), asteroid (69235) 1978 VS3
(one turn every 1.854 h), and fifteen F stars that brightened for months.

Added 25 December, 18:30 UTC:
- **TIC 324851034** passed its data check (`checks/reports_1/L3D.md`): the 11 h dip is real, 3.3% deep and on this star. A hidden eclipsing pair is still possible, and with one event there is no period.
- **Fast-spinning asteroids, interim** (`results_I/s/fs2/`): five unconfirmed candidates, led by (28874) Michaelchen, one turn every 1.735 h at 3.0 km.
  That is faster than the limit of about 2.2 h for a loose pile of rubble. No published period was found; web searches cover only it and (86464) 2000 CU62. The last 6,980 asteroids are still being searched.
  Rechecked by the main session with separate code (`checks/spin_recheck/`): 1.73515 h for Michaelchen (log10 p -64, scrambled data -5) and 2.10833 h for 2000 CU62 (-54, scrambled -5).
  SsODNet lists a spin-axis estimate for Michaelchen (Carry et al. 2024) but no period for any of the five. Newer lists were then checked (`checks/spin_recheck/PRIOR_PERIODS.md`): Gaia DR4, ALCDEF, 17 Minor Planet Bulletin issues, the 2026 survey catalogue and 13 papers have no period for any of the five. A few full tables could not be opened.

## Rechecks by the main session

**NVSS J145824-373010.** NVSS image peak 73 mJy (catalogue 77.8 +- 2.4), SUMSS 20 mJy (catalogue 19.1 +- 1.5), and 1.36 +- 0.21 mJy in the second RACS-low
catalogue; nothing at the galaxy in the RACS-mid and RACS-high catalogues. The NVSS position is 1.4" from the galaxy, with an error of about 0.6". A second faint
source, steady at 1.0 to 1.3 mJy, lies 25" to the south-east; it is a neighbour, not the source that faded, and probably pulled the SUMSS position 7.7" south.
Neighbouring sources changed little. One web search and one paper search found no report of this source.

**2CXO J184508.9-030446.** 86 photons in 7", 5.8 expected from background. Blind peak at 8.9668 s, Z2 = 54.0; next independent peak 20.3; at most 26.3 in 60
scrambled sets. In both halves and both energy bands; absent from the background and ten other sources. ObsID 11801: 5 photons, 5.2 expected. Not in the
McGill magnetar table, the ATNF catalogue (checked by group E) or the CATS@BAR survey (arXiv 1608.00077), which used the same two observations.

**GALEX J20530+0410.** Gaia DR4 brightness only: fading by 5.3 +- 0.4 mmag a year in G and 5.9 +- 0.5 in BP between 2014 and 2020. The old photographic plates were
not remeasured here, and the comparison with neighbouring stars did not finish; group F has both.

**Gaia DR4 4223502720986764672.** Fresh ZTF data (1,354 points over 2,741 days): orbit 3.73435 h. With the orbit removed, a blind search of 16 million
frequencies (108 s to 72 min) peaks at 244.2175 s with power 0.354; the next unrelated peak has 0.038, and five scrambled copies reach at most 0.036. The same
period comes out separately in g, r and i (244.2175 to 244.2176 s) and in both halves of the data (244.2174 and 244.2177 s). This shows that the pulse is real,
not what kind of star it is.

## Must check by hand before anyone claims anything
- The Transient Name Server (TNS), the Planet Hunters forum and, for most of the day, SIMBAD could not be read. One agent reached TNS by making a script pose as a
  browser; its result is not used.
- Number 4: the public GitHub project slopdealer/space-dealer-dr4-vst-harmonics-and-wd-pulsars was read later the same day; it lists the star (see above).
- Number 15: the GitHub lists YourKey/gaia-dr4-anomalies and guillochon/gaia-dr4-deep-dimming were not opened.

## Corrected since the interim reports
- Asteroid pair 1993 FN22 - 2014 QS487: the Ondrejov group had it on file in 2022, so it is probably not new.
- TIC 253137685: the companion is Gaia-BDASOI-01629. Only the crossings seem unreported.

Details: `results_A` to `results_I` and `checks/RESULTS_1.md`, `checks/RESULTS_2.md`.
