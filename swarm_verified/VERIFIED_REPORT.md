# Final Consolidated Scientific Verification Report (Round 1 + Round 2)

> **CORRECTION (2026-12-08): item 1 below is RETRACTED.** The 1.956 d eclipses attributed to
> `TIC 140889464` (HD 313350) come from the neighbouring Gaia DR3 4093079235917853184, ~29" away,
> which is itself an eclipsing binary at P = 1.95547 d. It is **not** an ExoFOP cTOI candidate.
> See [`RETRACTIONS.md`](RETRACTIONS.md).

**Consolidated CSV:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified/verified_discoveries.csv`  
**Raw Vetting JSONs:** `round2_exoplanet_vetting.json`, `exoplanet_vetting_raw.json`, `variable_vetting_raw.json`  
**Diagnostic Plots:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified/plots/`

---

## Executive Summary — Submission-Ready Discoveries (Across 5,200 TESS Stars & 3,560 sq deg CatWISE2020)

1. ~~**SUBMISSION-READY EXOFOP cTOI EXOPLANET CANDIDATE — `TIC 140889464` (`HD 313350`)**~~ **RETRACTED — eclipse is on a neighbour (see banner above)**
   - **Host Star:** Bright solar twin (`Tmag = 8.96`, `Teff = 5775 ± 130 K`, `R* = 1.051 ± 0.052 R☉`, `M* = 1.03 ± 0.13 M☉`, `log g = 4.41`, `d = 91.92 ± 0.40 pc`), `RA = 277.199445°`, `Dec = -19.177972°` (`18h 28m 47.87s`, `-19° 10' 40.7"`), SIMBAD `PM*`.
   - **Novelty:** **0 TOIs, 0 cTOIs, 0 TCEs, 0 notes on ExoFOP**; **0 on-target AAVSO VSX records**; **first-ever TESS SPOC observation (Sector 92, May–June 2025)**!
   - **Transit Parameters (9 transits in S92):**
     - **Period:** **`P = 1.955996 d`**
     - **Epoch:** **`T0 = BJD_TDB 2460804.7342`** (`BTJD 3804.7342`)
     - **Duration:** **`2.0 hr`** (exact physical match to $T_{14} \approx 2.2\text{ hr}$ for a $1.956\text{ d}$ orbit around a solar-type star)
     - **Depth & Radius:** **`784 ± 43 ppm`** median / **`~880 ppm`** 20-min binned (**`18.38σ`**), **`Rp ≈ 3.2–3.6 R⊕`** (Warm Sub-Neptune / Neptune), textbook flat-bottomed U-shape!
   - **Independent Vetting Checks:**
     - Raw `SAP_FLUX`: **`797 ppm` (`19.3σ`, `SAP/PDC = 0.80`)** — confirmed in raw photometry.
     - `SAP_BKG`: Flat (**`-1.89σ`**, peak `+1.77σ`) — zero asteroid or scattered-light contamination.
     - Pixel Centroids (`MOM_CENTR1/2`): Flat (**`dR = 0.0007 px`**, **`0.62σ`**).
     - Odd vs Even: `890 ± 63 ppm` vs `672 ± 58 ppm` (**`2.54σ`** < 3σ — passes).
     - Phase-0.5 Secondary: No localized eclipse dip visible on `r2_vet_TIC_140889464.png` (formal `139 ± 45 ppm` reflects baseline scatter).
     - **Recommended Pre-Confirmation Follow-up:** Because `CROWDSAP = 0.843` in this Galactic-plane field and ESA/VizieR Gaia DR3 TAP was temporarily unreachable (503/timeout), verify Gaia DR3 `RUWE`, 42" neighbors (`ΔG <= 7.5`), and a TPF difference-image centroid before final confirmation.
   - **Plots:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified/plots/r2_vet_TIC_140889464.png` and `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_tess_planets/round2/plots/tic_140889464_r2_diag.png`
   - **ExoFOP URL:** `https://exofop.ipac.caltech.edu/tess/target.php?id=140889464`

2. **SUBMISSION-READY AAVSO VSX REVISION — `TIC 108882149` (`HD 166803` / `ASAS J181256-1511.5`, VSX OID `413936`)**
   - **Host Star:** `RA = 273.233945°`, `Dec = -15.192375°`, `Tmag = 8.08`, `G = 8.12`, `B0.5III`, `Gaia RUWE = 0.84`.
   - **Current VSX Entry (`OID 413936`):** Misclassified as **`MISC`**, `P = 663.0 d`.
   - **Verified TESS S91+S92 Revision (`CROWDSAP = 0.960 / 0.961`, S91=5.96% & S92=6.29%):**
     - **Type:** **`EA`** (detached eccentric eclipsing binary)
     - **Period:** **`6.426642 d`** | **Epoch:** **`BJD_TDB 2460781.25807`**
     - **Primary Depth:** **`6.26%`** (~0.070 mag) | **Secondary Depth:** **`1.98%`** (~0.022 mag) at **eccentric phase `0.5320`** | **Duration:** **`D = 6.0%`** (`9.31 hr`)
   - **Plot:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_verified/plots/variable_TIC_108882149.png`
   - **VSX URL:** `https://www.aavso.org/vsx/index.php?view=detail.top&oid=413936`

3. **MARGINAL FAINT BROWN DWARF CANDIDATE (Needs User WiseView Blink) — `CWISE J030132.57-405211.8`**
   - `RA = 45.385741°`, `Dec = -40.869947°` (`b = -60.0°`), `W2 = 16.60 (SNR = 13.0)`, `W1 - W2 = 1.53`, `PM = 612 mas/yr (SNR = 6.8)`, `ab_flags='00'`, `cc_flags='0000'`, `nb = 1`, 0 CatWISE neighbors `<10"`, NOT in SIMBAD, **completely blank in LS-DR10 optical**.
   - **Caveat:** `UNDEF_IN_ALLWISE` and noise-level in static single-epoch NEO4/NEO7 JPEGs (`swarm_brown_dwarfs/round2/deep_south/cutouts/01_J030132.57-405211.8.png`), so real motion must be confirmed by blinking in WiseView: `http://byw.tools/wiseview#ra=45.385741&dec=-40.869947&size=120&band=3&speed=125&minbright=-15.0&maxbright=120.0&window=1.0&diff_window=1&linear=1&color=&zoom=2&border=0&gaia=1&invert=1&maxdyr=0`

---

## Summary of Clean Rejections & Resolutions (Round 1 + Round 2)
- **Exoplanets (Round 1: 5/5 rejected; Round 2: 1/2 rejected as known EB):**
  - `TIC 32431480` (`TYC 5600-377-1`, Round 2): 129σ clean eclipse (`17,224 ppm`), confirmed already known in literature as **`EBLM J1540-09`** (26.34d F+M EB) — validates Round-2 hardened pipeline sensitivity.
  - Round 1 rejections: `TIC 251000423` (Solar System asteroid `+56.6σ` `SAP_BKG` spike), `TIC 440868439` (~4d rotational trough before 6d gap), `TIC 289513804` (sector-edge PDCSAP ramp, flat SAP), `TIC 29545619` (red giant + post-gap PDCSAP ramp), `TIC 187879681` (~5d rotator + S92 edge scattered light + RUWE 2.21).
- **Variable Stars (3,500 S91/S92 stars scanned across Round 1 + Round 2):**
  - `TIC 196907008` (`HD 170251`) NEB **surgically localized via S92 TPF difference image** (`swarm_variables/round2/plots/tic_196907008_neb_tpf_localization.png`) to known bright EB **`V* V4396 Sgr`** (`G = 7.72`, VSX OID `32096`, `EA`, `P = 1.74502 d`, 91.4" away, 34.0% undiluted depth on pixel `(1, 2)`).
  - Round 2 `VSX_REVISION` candidates `TIC 87121142` (`ASAS J172534-2517.1`, OID `105904`) and `TIC 203063538` (`EPIC 204635232`, OID `690872`) independently confirmed as evolving starspot rotators folded at `2×P` / `4×P` harmonics (not EBs).
  - Round 1 known VSX matches: `TIC 114078350` (`ASAS J181820-1157.6`), `TIC 114968229` (`ASAS J181909-1410.0`), `TIC 117566590` (`UCAC4 364-126809`, `UV`), `TIC 1427667489` (`ASASSN-20hv`, `UV`), `TIC 163772030` (`Gaia DR3 4057931864864738432`, `YSO` + NEB blend), `TIC 207485592` (single flare/artifact).
- **Brown Dwarfs (126 completed 3° cones ≈ 3,560 sq deg across Round 1 + Round 2):**
  - 0 confirmed GOLD uncatalogued brown dwarfs (1 marginal optically-blank Deep South candidate `CWISE J030132.57-405211.8` above). Pipeline sensitivity validated across both bright and faint regimes by recovering **10 known SIMBAD T/Y brown dwarfs** (including Y0 `WISE J2220-3628`, Y1 `WISEA J2354+0240`, and faint `W2 = 16.22` `WISE J215949.48-480854.9`).
