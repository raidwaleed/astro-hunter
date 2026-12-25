# Paper and catalogue search for reports 2 to 4 (25 December 2026, 10:36 to 11:00 UTC)

SIMBAD was offline, so this used other sources: every VizieR catalogue around each position (CfA mirror), arXiv, alphaXiv and web searches, the full
text of the closest papers, the ESO, Gemini, SDSS DR19 and LAMOST archives, and Zenodo. No match here means "not found", not "unreported".

## 2CXO J184508.9-030446 (X-ray source)
- Listed without a period in the Chandra Source Catalog, Wang+ 2016 (J/ApJS/224/40; flux varied by a factor of 118 or more) and Quintin+ 2024 (STONKS).
- Papers using the same Chandra observations do not mention it: arXiv 1905.03741, 1702.02587, 2306.12134, 1605.03413, 1608.00077.
- No report of the 8.97 s period was found.

## GALEX J20530+0410 (fading star)
- HASH planetary nebula database (V/163, ID 33921): candidate central star of Pa J 2053.0+0410, a *possible* planetary nebula about 270" wide,
  reported by the amateur Dana Patchick in July 2025. First image: https://www.imagingdeepspace.com/pa-j205300410. Neither mentions a fade.
- Published temperatures disagree: 55,000 K from a brightness fit (Perez-Fernandez+ 2016, J/MNRAS/457/3396) and 31,000 K (Wang+ 2025, J/ApJS/281/52).
- No spectrum in SDSS DR19, LAMOST, ESO or Gemini. No report of the fade was found.

## Gaia DR4 4223502720986764672 (pulsing star)
- **Professionals already have spectra.** VLT/X-shooter programme 115.28GM ("Exo-planet taxonomy across host star mass and age"; Gaensicke, Swan, Koester,
  Izquierdo Sanchez, Xu), 23 to 24 April and 15 to 16 September 2025. All data are public in the ESO archive. No paper on them was found.
- First look at the 16 blue and 16 visual spectra (`scripts/xshooter_lines.py`), not reviewed by an expert: He II 4686 is 1.9% of H-beta in flux
  (1.2 to 3.1% per exposure); H-alpha and H-beta are about 500 km/s wide (380 to 570); strong He I, Ca II and Balmer jump in emission; red dwarf features.
  Weak He II is unlike most intermediate polars (Pelisoli+ 2025, arXiv 2505.04693). Lines this wide are unlike J2306+2440 (under 70 km/s, arXiv 2506.20455).
  The type stays open.
- Listed as a cataclysmic variable candidate in Ranaivomanana+ 2025 (J/A+A/704/A70, arXiv 2510.23776) with a period of 310.7 s, not 244.2 s.
- The 3.73 h period was already in Chen+ 2020 (J/ApJS/249/18) and VSX.
- Not in the candidate table of Pelisoli+ 2025. No report of the 244.2 s pulse was found.

## Not checked
SIMBAD (offline), the GitHub project named in report 4 (access refused), the NOIRLab archive (connection failed), unpublished work.

For the pulsing star only, telescope archives were searched later the same day; the list is in [SLOWDOWN.md](SLOWDOWN.md).
