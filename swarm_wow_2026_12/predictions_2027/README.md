# Predictions for 2027: is the 244 s pulse of Gaia DR4 4223502720986764672 still slowing down?

Written on 25 December 2026, before any 2027 observation. Unconfirmed candidate; AI-assisted analysis, not reviewed by an expert.
**Do not edit the numbers or the rule below. Put corrections in a new dated section.**

Star: RA 302.899379, Dec -2.227928 (J2000), G = 18.5. Background and doubts:
[SLOWDOWN.md](https://github.com/raidwaleed/astro-hunter/blob/claude/wave6-ffi-planet-hunt/swarm_wow_2026_12/reports/SLOWDOWN.md).

## The two clocks
Phase of a tone = n (f x + fdot x^2 / 2) - p, with x = MJD (TDB, barycentric, mid-exposure) - 59585.0. Whole numbers are brightest light.

| Tone | n | Clock | f (cycles/day) | fdot (cycles/day^2) | p |
|---|---|---|---|---|---|
| **122 s, primary** (fitted to 2018-2026) | 2 | slowing | 353.782994896 | -3.4785e-7 | 0.2181 |
| | 2 | constant | 353.782710648 | 0 | 0.1100 |
| 244 s, secondary (fitted to 2018-2025) | 1 | slowing | 353.782979971 | -3.5265e-7 | 0.1124 |
| | 1 | constant | 353.783011313 | 0 | 0.1849 |

The 122 s tone is primary because the 244 s tone nearly vanished in the 2025-2026 images.

## First brightest light after 0h TDB on each date
Errors are 1 sigma, from resampling whole nights 300 times. They do not include irregular wandering of the pulse.

| Date | MJD | 122 s: slowing | 122 s: constant | Apart | 244 s: slowing | 244 s: constant | Apart |
|---|---|---|---|---|---|---|---|
| 1 May 2027 | 61526 | .001332 +- 4 s | .000887 +- 6 s | 38 s | .000035 +- 15 s | .001017 +- 11 s | 85 s |
| 15 Jun 2027 | 61571 | .000755 +- 4 s | .000259 +- 6 s | 43 s | .002288 +- 15 s | .000352 +- 11 s | 77 s |
| 1 Aug 2027 | 61618 | .001411 +- 5 s | .000860 +- 6 s | 48 s | .000121 +- 16 s | .000913 +- 12 s | 68 s |
| 15 Sep 2027 | 61663 | .000839 +- 5 s | .000233 +- 7 s | 52 s | .002378 +- 17 s | .000247 +- 12 s | 60 s |
| 15 Oct 2027 | 61693 | .000929 +- 5 s | .000285 +- 7 s | 56 s | .001057 +- 17 s | .001688 +- 12 s | 54 s |

"Apart" is the shortest distance between the two clocks around one cycle. For later pulses use the formula, not a fixed period.
Best time: August to October 2027. By July 2028 the two 244 s predictions coincide, so that tone alone could not decide then.

## The rule, fixed in advance
Fit the 122 s tone to new data after removing the orbit (0.15559795347 d, three harmonics). A run counts only if the tone is detected
(false-alarm chance under 1 in 1,000) and its phase error is at most 0.04 cycle (5 s). Compare in cycles of the 122 s tone:

| Result | Condition |
|---|---|
| Supports the steady slowdown | within 0.12 of the slowing clock and at least 0.20 from the constant clock |
| Against it, for a constant clock | within 0.12 of the constant clock and at least 0.20 from the slowing clock |
| Neither / undecided | anything else, or the tone is not detected |

- An unrelated phase would land within 0.12 of either clock about one time in four. One run is therefore only moderate evidence:
  a firm statement needs two runs at least 60 days apart that both pass, by the same rule.
- The 244 s tone is reported too, whatever it shows, but does not change the verdict.
- Report every run, including failures and non-detections.

## What this test cannot do
- It cannot tell a white dwarf pulsar from an accreting magnetic white dwarf: both can slow down. That needs X-ray, radio and polarisation data.
- In 2015 the 244 s pulse came 30 +- 10 s earlier than a steady slowdown predicts. A similar shift in 2027 would give "neither", even if the star is slowing on average.
- The constant clock is less secure: fitted without the 2025-2026 images, its 122 s prediction for 1 May 2027 moves by 22 s; the slowing one moves by 4 s.
- A steady clock whose pulse shifts with the star's brightness fitted 2018-2025 only slightly worse than a slowdown. Record the star's average brightness too.

## Observing notes
- Cover at least one full 3.73 h orbit, in one filter or in g and r together, with exposures plus readout of 20 s or less.
- Record mid-exposure times to 1 s and convert them to the barycentre in TDB: leaving that out shifts them by up to 8 minutes.
- Above 30 degrees in a dark sky for two hours or more: late April to late October from Chile, May to early November from La Palma.

## Reproduce
`python predict_2027.py points_2018_2025.csv points_2025_2026.csv 300` gives [output.txt](output.txt). It also lists the 122 s fit without the 2025-2026 images.
The data files are in `swarm_wow_2026_12/slowdown_note/` at commit `fc0ff662cf1fa15b882f56109d4f20935281ffb2` and in the
[archived record](https://doi.org/10.5281/zenodo.25634976).

| File | SHA-256 |
|---|---|
| points_2018_2025.csv | 3c2d6f3e2fd24c0853702da52ba3ff936bbb36be60a4a335c2a7c65b7508caaf |
| points_2025_2026.csv | 44705daaccb4227440d08f12e17d000a6a7d9c05734ecc4a7e5e508dd7128211 |
