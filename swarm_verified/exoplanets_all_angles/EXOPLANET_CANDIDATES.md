# All-Angles TESS Exoplanet Swarm — Independent Verification Report

> **NOTE (2026-12-22): nothing in this report is confirmed or ready to submit.** The "Tier-1 gold" and
> "submission-ready" labels below are those of an automated check. TIC 78893174 rests on three dips in one TESS
> sector, has not been seen again, and is not among the candidates of the later, stricter hunts (waves 4 to 6).
> ExoFOP accepts community candidates only from refereed papers. See [`../RETRACTIONS.md`](../RETRACTIONS.md).

**Directory:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified/exoplanets_all_angles/`

---

## TIER-1 GOLD SUBMISSION-READY EXOFOP cTOI CANDIDATE

### **`TIC 78893174` (`BD-21 1638`, Angle 3 — SPOC Sector 108 TCE-1)**
- **Host Star:** Bright nearby K0V single dwarf (`Tmag = 8.85`, `Gaia G = 9.36`, `Teff = 5322 K`, `R* = 0.786 R☉`, `Gaia DR3 RUWE = 1.054`, SIMBAD `BD-21 1638` `PM*`, 0.0")
- **Coordinates (J2000):** `RA = 103.418097°` (`06h 53m 40.34s`), `Dec = -22.127102°` (`-22° 07' 37.6"`)
- **ExoFOP Novelty:** **`TOI = 0`, `cTOI = 0`, `TCE = 0`** (`https://exofop.ipac.caltech.edu/tess/target.php?id=78893174`)
- **Transit Parameters (S108, 3 transits):**
  - **Period:** **`P = 8.20797 d`**
  - **Epoch:** **`T0 = BTJD 4303.0180`** (`BJD_TDB 2461303.0180`)
  - **Duration:** **`3.37 hr`** (physical match for an 8.21d orbit around a `0.786 R☉` K0V star)
  - **Depth:** **`687 ppm`** median (`16.9σ`; SPOC DV `923 ppm`, `14.8σ`)
  - **Planet Radius:** **`Rp = 2.25 R⊕`** (SPOC DV `2.95 R⊕`) — **Warm Sub-Neptune / Mini-Neptune**
- **Independent Visual & Quantitative Vetting (ALL PASSED):**
  - **Morphology:** Textbook flat-bottomed U-shaped transit (`V = 1.19`) in both `PDCSAP` and `SAP` (`SAP/PDC = 0.89`, `16.0σ`).
  - **TPF Difference Image (`tic_78893174_s108_tpf.png`):** **DEAD-CENTER ON-TARGET** (`offset = 0.05 px` / `1.0"`, `+30 e-/s` peak directly on pixel `(4, 4)` at target star; zero flux change on the faint `dG=+3.1` neighbor at `13.4"` north).
  - **Anti-False-Positive Checks:** `CROWDSAP = 0.910`, `Odd/Even = 1.95σ` (< 3σ), `Secondary @ phase 0.5 = +0.88σ` (zero secondary), `SAP_BKG = -2.70σ` (peak `+1.03σ`), `MOM_CENTR dR = 0.89σ`.
- **Diagnostic Plots:**
  - `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/angle3_tce_rescue/plots/tic_78893174_s108_ctoi_4panel.png`
  - `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/angle3_tce_rescue/plots/tic_78893174_s108_tpf.png`
- **Final Pre-Submission Sanity Check Ready (`verify_tic78893174.py`):** Checks NASA Exoplanet Archive (`pscomppars` 36" cone), AAVSO VSX (60"), and all prior TESS SPOC 2-min sectors for multi-year transit confirmation.

---

## Cleanly Rejected Angle 3 Candidates
- **`TIC 146435300` (`TYC 6466-1115-1`, S106 TCE-2):** **REJECTED (Blended / Grazing EB)** — distinctly V-shaped, `Odd/Even = 4.15σ`, `Gaia RUWE = 4.21` (binary host), borderline `0.48 px` (`9.7"`) north TPF offset.
- **`TIC 58582428` (`V* MX Lup`, S103):** **REJECTED** — known T Tauri star (`TT*`) with flare/dipper variability.
- **`TIC 23406439` (`L 415-204`, S104):** **REJECTED** — `Gaia RUWE = 18.18`, sinusoidal spot modulation (`Sec@0.5 = -13.2σ`) + flare.

## Status of Other Angles
- **Angle 1 (`tess-planets`, USP & Shallow Sub-Neptunes, S81–S84, 2,400 LCs):** Verified null (**0 new candidates, 0 false positives**).
- **Angle 2 (`tess-single-transit`, S75–S80)** & **Angle 4 (`tess-wd-transits`, 30 debris WDs + 350 bright WDs):** Pending execution / handoff.
