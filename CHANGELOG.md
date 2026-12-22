# Changelog

## 1.1.0 (not yet released)

### Corrections to 1.0.0

- **TIC 365356389 is not a planet candidate.** Version 1.0.0 called it a "4-sector-confirmed Warm Jupiter". It is an
  eclipsing binary with a main eclipse 13.8% deep.
- **TIC 140889464 / HD 313350 is not a planet candidate either.** Version 1.0.0 called it "submission-ready"; its eclipses
  come from a neighbouring star.
- Two signals in the tables of 1.0.0, TIC 146435300 and TIC 198366673, are also eclipsing binaries. Evidence for all four:
  [RETRACTIONS.md](swarm_verified/RETRACTIONS.md).
- The total of "135 verified astronomical candidates" is withdrawn. The groups it listed add up to 133, and passing
  automated checks does not verify an object. Every object in this repository is an unconfirmed candidate.
- Older reports keep their wording ("verified", "submission ready"). Read it as "passed automated checks".

### Added

- A search of TESS full-frame images for 55,539 K and M dwarfs ([results](swarm_tess_planets/wave6_hunt_2026_12/HUNT_RESULTS.md)).
  Two unconfirmed candidates that we found listed nowhere else: TIC 276217653 (3.233195 d) and TIC 410308061 (0.892126 d).
  SIMBAD could not be reached, so that check is open.
- Searches of all SPOC detection tables ([results](swarm_tess_planets/wave5_hunt_2026_12/HUNT_RESULTS.md)). Four of the six
  leads turned out to be published by others already.
- Eclipsing-binary checks for the planet searches, and tests for them ([what went wrong and what changed](VETTING_ROADMAP.md)).

### Fixed

- The exclusion lists of known planets now stop a run when they cannot be downloaded; before, a failed download counted
  as "not known".
- The full-frame search counted transits as if every sample lasted 10 minutes; sectors 1 to 26 use 30 minutes. All 3,200
  stars this could affect were measured again. Neither candidate is affected.

### Use of generative AI

AI agents did much of this work at the author's direction. From 8 December 2026, Anthropic's Claude Code wrote most of the new
code, ran the searches, vetted the signals and drafted the reports, including the whole full-frame search. The earlier
searches were developed with Google Antigravity.

## 1.0.0 (2026-12-08)

First release. Its description contains the errors listed above.
