# Handover: carrying this project on in a local session (25 December 2026)

Branch: `claude/wave6-ffi-planet-hunt` (all hunt and check branches are merged into it; it is not merged into `main`).

## What is done
- Planet hunt: `swarm_tess_planets/wave6_hunt_2026_12/HUNT_RESULTS.md`. Two unconfirmed candidates, TIC 276217653 and TIC 410308061.
- Rare-object hunt: `swarm_wow_2026_12/RANKED.md` (15 leads, all unconfirmed).
- One-page reports on the top four: `swarm_wow_2026_12/reports/`. The email with report 1 was sent to Dr Goodwin on 25 December at the owner's request. Report 4 was sent to Dr Pelisoli on 25 December, also at the owner's request, before the August 2026 burst was found; a follow-up with the burst and the SkyMapper result was sent the same day at the owner's request. Two Gmail drafts, for reports 2 and 3, are **not sent**. Plan: hold them until 4 January 2027, look up SIMBAD if a copy answers, then send with the owner's yes.
- Paper search for reports 2 to 4 is done: `swarm_wow_2026_12/reports/PAPER_SEARCH.md`. The three reports and drafts were corrected.
- The fourth lead's pulse was found to be slowing down (`swarm_wow_2026_12/reports/SLOWDOWN.md`). Reports 3 and 4 and their drafts were updated again on 25 December, about 11:30 UTC. Number 4 is now the strongest lead.
- The slowdown record is published: https://doi.org/10.5281/zenodo.25633655 (newest version, now 1.1, which corrects `note.pdf`; owner's yes, 25 December). **Do not publish it again**; changes to its files need a new version.
- GitHub release v1.1.0 is published and archived as DOI 10.5281/zenodo.25620483. **Do not publish it again.**

## Done in the owner's browser on 25 December, 10:10 UTC (both checked live)
1. **GitHub release v1.0.0:** change only the title, from "Astro-Hunter v1.0.0 — 135 Verified Astronomical Discoveries" to "Astro-Hunter v1.0.0 (superseded, see v1.1.0)".
2. **Zenodo record 24984305 (version 1.0.0):** Edit, replace only the description with the text below, Publish. The DOI stays the same.

   > **Correction (December 2026): this version contains errors.** TIC 365356389, described here as a "4-sector-confirmed Warm Jupiter", is an eclipsing binary and not a planet. TIC 140889464 (HD 313350), called "submission-ready" in the files, is not a planet candidate either: its eclipses come from a neighbouring star. The total of "135 verified astronomical candidates" is withdrawn; every object listed is an unconfirmed candidate. Corrected files are at https://github.com/raidwaleed/astro-hunter and in any later version of this record.
   >
   > Astro-Hunter is open-source Python code that searches public survey data (TESS, Gaia DR3, DESI Legacy Surveys DR10, AllWISE, CatWISE2020 and Pan-STARRS1) for candidate objects and checks them for false positives.

## Checks still open (read-only)
Look up each position in SIMBAD, NED and the Transient Name Server (TNS), and note any earlier name, type or report.

| Lead | RA, Dec (J2000, degrees) | Look in |
|---|---|---|
| NVSS J145824-373010 | 224.6014, -37.5030 | SIMBAD (NED and TNS done: see `RANKED.md`) |
| 2CXO J184508.9-030446 | 281.2871, -3.0797 | SIMBAD |
| GALEX J20530+0410 | 313.2543, +4.1764 | SIMBAD (no spectrum in SDSS, LAMOST, ESO or Gemini) |
| Gaia DR4 4223502720986764672 | 302.8994, -2.2280 | SIMBAD |
| TIC 276217653 | 224.4347, -40.7054 | SIMBAD |

TIC 410308061 needs the same SIMBAD check; its position is in its candidate file.

SIMBAD's main site is offline because of a cybersecurity incident in Strasbourg (notice dated 7 December 2026 on https://cds.unistra.fr/, no return date).
Official copies: https://simbad.cfa.harvard.edu/simbad/ (data to 14 October 2026) and https://simbad.idia.ac.za/. On 25 December at 10:27 UTC neither answered.
Test with Vega first: a blank reply means the service failed, not that the object is unlisted.
If a lead turns out to be known, correct its report and `RANKED.md` before any email goes out.

The public GitHub project `slopdealer/space-dealer-dr4-vst-harmonics-and-wd-pulsars` (study AS-015, 6 December 2026) listed the fourth lead first, as a possible white dwarf pulsar without a pulse period.
The session on the owner's computer read it; the record and `RANKED.md` credit it. The emails to Dr Pelisoli say only that it was unread.

## Rules
- Call nothing a discovery or a planet. Every object is an unconfirmed candidate.
- Send, submit or publish nothing without the owner's yes for that item. No paid computing without a price and a yes.
- ExoFOP takes community candidates only from accepted, refereed papers (read on 13 December 2026).
- Keep the owner's name and contact details out of requests to archives. This repository is public: no email addresses or keys in it.
- Do not pose as a browser from a script to get past a site that refuses scripts.
- Two tests failed before this work: `test_live_workspace_isolation_intact` and the live-track test in `test_portals_and_dossiers`.

## Setting up
`git clone --depth 50 -b claude/wave6-ffi-planet-hunt https://github.com/raidwaleed/astro-hunter`
Python packages used: numpy, scipy, pandas, astropy, matplotlib, reportlab, requests.
