# Group C: judge's results, 2026-12-25

**Every object here is an unconfirmed candidate.** "Unreported" means only that our searches found no earlier report. Probabilities and "wow" scores (0-10) are judgements, not measurements. Score = P(real) x P(unreported) x wow. I took the probabilities from the skeptics and set the wow scores myself. "Real" means that the signal is real, not that the favoured explanation is right.

39 leads were filed: 20 survived, 9 were weakened, 3 were refuted and 7 are already known or very probably known. No new observation was made for any lead.

## Best lead: a star that pulses every 244 seconds
**Gaia DR4 4223502720986764672** (J201135.9-021341), RA 302.89939, Dec -2.22795, G 18.5, about 440 pc. Score 6.7.

- **What it is:** two stars orbiting every 3.734 hours, with a sharp pulse every 244.2175 s. It is either a white dwarf pulsar (only a handful are known) or an intermediate polar, an ordinary type in which a spinning magnetic white dwarf is fed by its companion. The data do not decide.
- **My recheck** (own code, the skeptic's saved ZTF data, 1,354 points): orbit 3.73435 h. A blind search from 100 to 1,200 cycles per day gives 244.21751 s with power 0.243. The next unrelated peak is 0.037, and three shuffles reach 0.022-0.023. The period is the same in g, r and i.
- **It is slowing down:** 244.2174 s in the first half of the data and 244.2177 s in the second. A steady drift of about -4.7e-17 Hz/s raises the power from 0.245 to 0.320. The skeptic got -4.25e-17.
- **Plot:** a clear pulse, from about -15% to +30%. A star 6 arcsec away is flat at the same period.
- **The 2025 papers:**
  - Ranaivomanana et al. 2025 (A&A 704, A70; arXiv 2510.23776). I read our saved copies of the table and the text. The table does contain this star: cluster "CVs" (cataclysmic variables), Gaia class "Short TS", no literature class, and a period of 0.0035961 d = **310.7 s, not 244.2 s**. The text does not name the star, AR Sco or white dwarf pulsars, and it warns that some of its short periods may be aliases. ZTF shows nothing at 310.7 s (power 0.005). The main session's test suggests that it is a sampling echo of the orbit. So this paper **did not report the 244 s pulse**, but the star is a row in its table.
  - Pelisoli et al. 2025 (arXiv 2505.04693, 56 candidates): the star is not in the text or table we hold.
- **Who has priority:** the star is already a published white dwarf pulsar candidate (Space Dealer AS-015, doi:10.5281/zenodo.25081522), with no pulse period. That project must be credited. The pulse and the slowdown are now public in this project's own record, Zenodo 25634976 (25 Dec 2026).
- **Against the pulsar reading:** that record reports a roughly fourfold brightening on 17 Aug 2026 and a main pulse that has almost vanished since late 2025. Both suggest gas falling onto the white dwarf. I did not recheck either. Gaia supports the pulse only modestly.
- **Real 0.99, pulse unreported by others 0.85.** White dwarf pulsar: no better than even, and lower if the August brightening holds.
- **Next:** one orbit of fast photometry with polarimetry, a spectrum through the orbit, and deep radio and X-ray data.

## Second: YZ Cep, a Sun-like star whose warm dust brightened suddenly in 2015
**Gaia DR4 2198490988845341184**, RA 334.50508, Dec +57.28818, about 260 pc. Score 5.8.

- **My recheck** (skeptic's NEOWISE download): W2 went from 9.555 to 9.071 and W1 from 9.537 to 9.374 between MJD 57208 and 57385. W2 then faded slowly to 9.31 by late 2023 and 9.41 in mid-2024. In Gaia, 0 of 32 transits before MJD 57295 are more than 0.05 mag faint, against 57 of 72 after. The deepest is G 11.89.
- **Not an instrument fault:** two separate sets of 23 and 28 comparison stars stayed constant to within 0.01 mag.
- **Plot:** one clean infrared step followed by a slow decay. The visible flickering starts in the same months.
- **Reading:** fresh hot dust, perhaps from a collision. A flare in an existing dusty disc is also possible.
- **Weak points:** the star is well known and was long classed as an irregular variable. Mild dips are reported in 2011-12, so "steady before 2015" is too strong. Its old age rests on limited evidence.
- **Prior work:** arXiv 2612.10405 (7 Dec 2026) covers its 1924-40 fade and its November 2015 dip, but not the infrared jump. Its authors plan a paper on the present dust. J/ApJS/278/10 lists the infrared change as one unexplained table row.
- **Real 0.97, infrared jump unreported 0.75.**
- **Next:** a 10-micron spectrum and new 3-5 micron photometry.

## Third: WD J1655+2533, a very heavy white dwarf that dimmed in 2017
**Gaia DR4 1306197930941817984**, RA 253.91238, Dec +25.56208, 36.6 pc. Score 5.7.

- **My recheck:** Gaia brightness relative to normal is 0.973-0.983 (MJD 57918), 0.949-0.959 (57928), **0.914-0.922 (57971)**, 0.940 (57997), 0.966-0.979 (58076-58090), 0.982 (58139) and 0.988 (58195). Normal scatter is 0.76%.
- **Second instrument:** saved ATLAS points give 0.931 +/- 0.014 and 0.945 +/- 0.007 in the dip, 1.011 +/- 0.008 before and 1.010 +/- 0.006 after. The skeptic's separate measurement gives 0.91-0.92.
- **Plot:** a fast fade and a slower recovery in both instruments.
- **Not settled:** ATLAS is still at 1.000 +/- 0.008 over MJD 57900-57935, when Gaia is already 2-5% down. At the minimum I get BP 0.907 and RP 0.950, but those bands are too noisy to claim reddening.
- **Reading:** a passing dust cloud is favoured, not shown. An earlier check found no metals in its public spectra. WISE is too noisy to show or exclude an infrared excess. Several similar one-off fades of white dwarfs are already published, so I lowered the hunter's wow score from 8 to 7.
- **Real 0.98, unreported 0.83.** The star is well known and is a row in bulk tables.
- **Next:** official ATLAS forced photometry, then a high-resolution spectrum to look for metals.

## All survivors, ranked

| # | Lead | What it is | Real | Unrep. | Wow | Score | Main weakness |
|---|---|---|---|---|---|---|---|
| 1 | Gaia DR4 4223502720986764672 | 244 s pulse, slowing down | 0.99 | 0.85 | 8 | 6.7 | Star already a published candidate; type open |
| 2 | YZ Cep | Infrared jump in 2015 | 0.97 | 0.75 | 8 | 5.8 | Known active star; rival paper planned |
| 3 | WD J1655+2533 | 8% fade in 2017 | 0.98 | 0.83 | 7 | 5.7 | Dust not shown; start time disputed |
| 4 | ASKAP J1745-5051 + 0.91" neighbour | Slow radio pulser with a possible third star | 0.87 | 0.80 | 8 | 5.6 | Parallaxes differ by 2.3 sigma; no velocity |
| 5 | WISEA J041527.14-370120.7 | Galaxy centre lit up in late 2017; W2 +2.0 mag | 0.98 | 0.70 | 7 | 4.8 | A weak active nucleus may have been there before |
| 6 | WISEA J115021.04-334344.9 | Galaxy-centre flare, July 2017, with infrared echo | 0.99 | 0.63 | 7 | 4.4 | Torn-up star or nucleus switching on: open |
| 7 | Luhman 16 A, lensing in 2036 | Prediction: passes a star at about 50-90 mas, shift 1.5-2.7 mas | 0.85 | 0.85 | 6 | 4.3 | Source astrometry flagged unreliable; hard to measure |
| 8 | M33 star J013459.47+303701.9 | B[e] supergiant with a 245-day cycle | 0.92 | 0.78 | 6 | 4.3 | Companion not shown; pulsation fits as well |
| 9 | WISEA J080949.45-243409.9 | Galaxy-centre flare, early 2015, G 20.4 to 17.0 | 0.98 | 0.62 | 7 | 4.3 | Gaia only; bright supernova possible |
| 10 | WISEA J222635.27-303939.6 | Galaxy-centre flare, 2019; W2 +2.4 mag; z 0.060 | 0.99 | 0.50 | 7 | 3.5 | May be in the unpublished sample of arXiv 2606.31926 |
| 11 | Gaia DR4 5255084763758421504 | Red star, about 5-year outburst from 2016-17 | 0.97 | 0.65 | 5 | 3.2 | Young star or nova: no spectrum |
| 12 | WISEA J215556.16+210052.0 | Active nucleus that faded and came back | 0.90 | 0.70 | 5 | 3.2 | No change of spectral type shown |
| 13 | SDSS J155532.00+035038.0 | Quasar that lost most of its broad H-beta | 0.97 | 0.60 | 5 | 2.9 | Hundreds known; may be brightening again |
| 14 | LGGS J004459.11+412732.7 | Fading yellow star towards M31 | 0.97 | 0.60 | 5 | 2.9 | Ordinary instability likely; not a vanished star |
| 15 | ASASSN-20hy | 23.09 min clock (23.46 min possible) | 0.95 | 0.75 | 4 | 2.9 | Probably the spin of an ordinary intermediate polar |
| 16 | Gaia DR4 2204136882281518080 | Two long red outbursts; possible AM CVn (helium-transferring pair) | 0.55 | 0.72 | 7 | 2.8 | No period, no spectrum |
| 17 | Gaia18bxi | Probable reddened nova, 2018 | 0.98 | 0.68 | 4 | 2.7 | Flagged infrared frames; no spectrum |
| 18 | CXOU J163855.1-470145 | Star matching a 95-min X-ray source | 0.80 | 0.75 | 4 | 2.4 | No H-alpha excess; X-ray period not seen in Gaia |
| 19 | CXOU J112347.4-591834 | Star matching a 25.4-min X-ray source | 0.88 | 0.65 | 4 | 2.3 | Already suspected to be a cataclysmic variable |
| 20 | SDSS J144841.35+021233.2 | Quasar that dimmed strongly | 0.92 | 0.60 | 4 | 2.2 | Weak broad lines remain |

### Weakened: the signal reproduces, the claim is smaller than filed

| Lead | Real | Unrep. | Wow | Score | What is left |
|---|---|---|---|---|---|
| OGLE-BLG-ELL-020110 | 0.95 | 0.75 | 4 | 2.9 | Orbit is shrinking; steady decay plus a third star fits better than a coming merger |
| WISEA J055702.42+335534.1 | 0.97 | 0.50 | 5 | 2.4 | Known young variable MGAB-V1763; only the infrared outburst looks undescribed |
| WISEA J114908.79-650111.6 | 0.95 | 0.60 | 4 | 2.3 | Repeating dusty variable, already in VSX; the nine-year forecast is unsupported |
| SDSS J145007.23+315050.6 | 0.40 | 0.78 | 7 | 2.2 | 586-day pattern; quasars imitate cycles, so poor evidence for two black holes |
| OGLE-BLG-ECL-268083 | 0.93 | 0.75 | 3 | 2.1 | Period changed around 2016-18; not a merger spiral |
| Gaia DR4 1908374232996393472 | 0.99 | 0.35 | 5 | 1.7 | Known young star with a disk; long faint state, not "vanished" |
| KIC 12103379 | 0.97 | 0.40 | 4 | 1.6 | Ordinary dusty evolved star; dust and fade already listed separately |
| K dwarf 4267889936728497920, 2031 lensing | 0.65 | 0.75 | 3 | 1.5 | Source position rests on 11 transits and is flagged unreliable |
| OGLE-2017-BLG-1216 | 0.30 | 0.60 | 6 | 1.1 | Published 0.32 solar masses looks wrong, but a dark remnant is not shown |

## Refuted or already known

| Lead | Result | Reason |
|---|---|---|
| Gaia DR4 6733428488637673984 (J1833-3607) | Already known | Its 6-mag eclipse and infrared excess are in Zenodo 24780128 (4 Dec 2026) |
| WISEA J054648.84+250411.9 | Refuted | No new eruption: old plates show it as bright as now; it recovered from a faint spell |
| MASTER OT J013730.51-585139.8 | Refuted as AM CVn | 82.45-min period in TESS and Gaia points to a magnetic white dwarf binary (polar) |
| Gaia DR4 6468640074023886592 (J2017-5714) | Refuted as AM CVn | 81.39-min period in TESS and Gaia points to a polar |
| Gaia17ckr | Very probably known | Its magnitudes match an unnamed nova candidate plotted in arXiv 2511.11541 to 0.01 mag; inferred, not a named match |
| Gaia17ajx | Very probably known | Same paper, match to 0.02 mag; slightly less secure |
| OGLE-BLG-ELL-020666 | Already known | Same speeding-up tabulated on GitHub on 23 Dec 2026 (quantavane-astronomy-records) |
| ASASSN-V J174121.29-355925.4 | Already known | SkyDex published the same evidence on 24 Dec 2026 |
| GDS_J1702257-450204 | Already known | Gaia DR3 has classed it as R Coronae Borealis since 2022 |
| GDS_J1626273-462251 | Already known | Described and set aside by SkyDex on 24 Dec 2026 |

**Worth refiling:** the two polars. The periods look secure and we found no earlier report of them. J2017-5714 is the better one (unreported 0.85), and MASTER J0137 is at 0.6. The TESS catalogue of cataclysmic variables (arXiv 2603.03539) must be read first; its table could not be downloaded.

## What each topic searched, and what needs a second look

| Topic | Searched | Second look? |
|---|---|---|
| wddust | 140,440 white dwarfs; 25,739 with DR4 variability data; about 20 light curves pulled | **Yes:** most of the 198 looser candidates were never viewed |
| ultracompact | 1,851 of 3,993 northern targets, 1,570 with enough ZTF data | **Yes:** the south was hardly searched, and no eclipse search was run |
| longeclipse | 4,873 DR4 stars selected, none of their light curves inspected; leads came from another project's list | **Yes, first choice:** its own list is untouched and no null test was run |
| failedsn | 14,218 stars in M31 and M33 | **Yes:** LMC, SMC and smaller galaxies were not examined, so there is no null result there |
| vanished | 34,404 short light curves and 7,884 large changes; about 40 viewed | **Yes:** about 570 of 611 smooth cases unread; no truly vanished star found |
| darklens | 1,359 DR4 events; 326 fitted with OGLE data; 3 full joint fits | **Yes:** the bulk fits used a set-up later found faulty |
| futurelens | 8,055 bright stars, 652 pulsars, 585 brown dwarfs, 3 black holes; 2027-2037 | Low priority; check the swapped Luhman 16 A/B labels |
| outburst | 895 objects, 37 with DR4 light curves | **Yes:** most prioritised objects unread, and all three leads were already listed in VSX |
| collision | About 1.28 million Sun-like stars (estimate); about 90 followed up | Partly: dust that appeared after 2018 is missed |
| clquasar | 11,761 variable nuclei cut to 1,930; 187 with both SDSS and DESI spectra | Partly: about 25 further changes not vetted |
| smbhb | 10,611 light curves; 795 tested with ZTF | Low priority: red noise limits what this method can show |
| amcvn | 1,564 variables; 933 spectra measured | **Yes:** two of three leads were polars; run a period search before filing |
| wdpulsar | 743,075 sources cut to 5,275; 110 searched for spin | **Yes:** AR Sco itself was missed by the spin search, and the south was not tested |
| oldnova | 11,048 Gaia alerts; 746 light curves near the plane, 45 viewed | Partly: rounded source ids spoiled part of the alert search |
| nuclear | 23,850 galaxies cut to 6,629; infrared for about 23 of 124 good flares | **Yes, best yield:** about 100 good flares have no infrared check |
| merger | 257,182 OGLE systems; 36,555 with good coverage | Low priority; the excess of shrinking orbits is already reported by others |
| rcb | About 2,500 light curves; 723 spectra | **Failed on novelty:** all three leads were already public |
| longperiod | 28 radio transients and 45 X-ray sources | Partly: eROSITA, 4XMM and EXTraS lists not covered |

## Checks that failed for the whole group

- **Transient Name Server:** not properly checked for any lead. Some verdicts say "no entry", but an earlier note records that at least one such answer came from a script posing as a browser, so I give none of them weight. A person should look up the four galaxy flares by hand first.
- **SIMBAD** was offline. NED and full VizieR position searches mostly failed. A blank answer from them is not "not found".
- **ASAS-SN** Sky Patrol was unreachable. It matters most for the 2015-2019 flares.
- **My own recheck** covered only the top three. It used data that other agents had downloaded, so it tests their analysis, not the downloads. All other rows rest on the hunters' and skeptics' reports.
