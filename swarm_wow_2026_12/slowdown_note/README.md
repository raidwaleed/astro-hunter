# A 244-second pulse that is slowing down: data and code

Unconfirmed candidate: Gaia DR4 4223502720986764672, RA 302.899379, Dec -2.227928 (J2000). Prepared on 25 December 2026.

| File | Content |
|---|---|
| `note.pdf` | One-page summary |
| `points_2018_2025.csv` | 1,354 points from the public ZTF light curves |
| `points_2025_2026.csv` | 401 points measured here from newer public ZTF images (aperture photometry; zero points tied to Gaia G per band, so levels differ from ZTF's) |
| `points_skymapper.csv` | 210 points measured here from public SkyMapper DR4 images, mostly May to August 2015 (zero points tied to Gaia G per band) |
| `fit.py` | Measures the period change: `python fit.py points_2018_2025.csv` |

Times are mid-exposure, barycentric, MJD (TDB). In the second file `burst` marks the night of 17 August 2026 and `blurred` marks images with seeing above 4 arcsec: `fit.py` leaves both out.
Tests and doubts: [SLOWDOWN.md on GitHub](https://github.com/raidwaleed/astro-hunter/blob/claude/wave6-ffi-planet-hunt/swarm_wow_2026_12/reports/SLOWDOWN.md). Data: ZTF, via the NASA/IPAC Infrared Science Archive, and SkyMapper DR4.

The search, the measurements and the text were made largely by AI agents, directed by the author. No expert has reviewed them.

Licence: text and tables CC BY 4.0; `fit.py` MIT.
