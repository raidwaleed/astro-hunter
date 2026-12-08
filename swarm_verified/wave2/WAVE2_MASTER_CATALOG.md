# Wave 2 Master Verified Discovery Catalog (`swarm_verified/wave2`)

**Independent Verification Audit:** All Wave 2 tracks audited for (1) zero duplicates against Wave 1 (`track_wd_debris/`, `track_einstein_rings/`, `swarm_verified/`), (2) zero internal duplicates, (3) 100% cutout/plot PNG existence & non-empty file size (`>10 KB`), (4) coordinate & metric sanity, and (5) direct visual inspection of top diagnostic PNGs.

---

## Executive Summary — Wave 2 Verified Totals

| Wave 2 Track | Target Portal | Raw / Audited | **Strictly Verified Clean** | Wave-1 Dups | Int. Dups | PNGs Verified | Source CSV |
|---|---|---:|---:|---:|---:|---:|---|
| **1. Strong Gravitational Lenses (Einstein Rings)** | Space Warps | 40 | **40** (`NOT_IN_SIMBAD`) | 0 | 0 | 40/40 | `swarm_einstein_rings/wave2/vetted_einstein_rings.csv` |
| **2. White Dwarf Planetary Debris Disks** | Backyard Worlds / NASA Disk Detective | 23 | **23** (`KNOWN_WD_NEW_EXCESS`) | 0 | 0 | 23/23 | `swarm_wd_debris/wave2/vetted_wd_debris.csv` |
| **3. TESS Variable Stars (S87–S90, 12,000 stars)** | AAVSO VSX | 29 | **27** *(+2 SIMBAD `Ce*` flagged)* | 0 | 0 | 29/29 | `swarm_variables/wave2/vetted_variables.csv` |
| **4. TESS Exoplanets (W2 S87–S90 + W2B S95–S96, 5,400 stars)** | ExoFOP-TESS cTOI | 0 | **0** *(0 false positives; 1 known `SB*` caught)* | 0 | 0 | N/A | `swarm_tess_planets/wave2/vetted_exoplanets.csv` |
| **WAVE 2 TOTAL** | **Multi-Portal** | **92** | **90 strictly clean** *(92 raw)* | **0** | **0** | **92/92** | — |

---

## Track 1: Strong Gravitational Lenses / Einstein Rings — **40/40 VERIFIED**

- **Catalog:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_einstein_rings/wave2/vetted_einstein_rings.csv`
- **Cutouts:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_einstein_rings/wave2/cutouts/` (40/40 verified non-empty 4-panel PNGs)
- **Audit Results:** `bad_coords = 0`, `int_dups (<15") = 0`, `w1_dups (<15") = 0`, `simbad_status = NOT_IN_SIMBAD (40/40)`, `vetting_status = VETTED_SUBMISSION_READY (40/40)`, `artifact_rubric_pass = True (40/40)`, `arc_peak_snr = 5.03–30.84`.
- **Visual Spot-Check:** Inspected `ER_LSDR10_150.02894_p10.63551.png` (crisp blue curved arc south of LRG at `SNR=30.84`), `ER_LSDR10_030.09686_m31.15416.png` (clean blue ring/arc around LRG), and `ER_LSDR10_030.03755_m22.58686.png` (ring/barred residual structure).
- **Top 6 Hits for Space Warps:**
  1. `ER_LSDR10_150.02894_p10.63551` (`150.02894, +10.63551`) — `SNR=30.84`, `az=0.583`, `d(g-r)=3.181`, `tan=0.594`
  2. `ER_LSDR10_150.17551_p07.16920` (`150.17551, +7.16920`) — `SNR=17.62`, `az=0.500`, `d(g-r)=1.737`, `tan=0.635`
  3. `ER_LSDR10_030.03755_m22.58686` (`30.03755, -22.58686`) — `SNR=13.83`, `az=1.000`, `d(g-r)=1.435`, `tan=0.579`
  4. `ER_LSDR10_029.97236_m25.68947` (`29.97236, -25.68947`) — `SNR=13.43`, `az=0.750`, `d(g-r)=1.088`, `tan=0.714`
  5. `ER_LSDR10_030.23351_m23.12204` (`30.23351, -23.12204`) — `SNR=12.96`, `az=0.917`, `d(g-r)=1.401`, `tan=0.751`
  6. `ER_LSDR10_030.09686_m31.15416` (`30.09686, -31.15416`) — `SNR=11.58`, `az=1.000`, `d(g-r)=2.160`, `tan=0.680`

---

## Track 2: White Dwarf Planetary Debris Disks — **23/23 VERIFIED**

- **Catalog:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_wd_debris/wave2/vetted_wd_debris.csv`
- **Cutouts:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_wd_debris/wave2/cutouts/` (23/23 verified non-empty 4-panel PS1/DSS2/unWISE W1/W2 PNGs)
- **Audit Results:** `bad_coords = 0`, `int_dups = 0`, `w1_dups = 0` (verified against all 7 Wave 1 IDs), `RUWE = 0.927–1.075`, `novelty_status = KNOWN_WD_NEW_EXCESS (23/23)`, `artifact_rubric_pass = True (23/23)`.
- **Visual Spot-Check:** Inspected `WD_GaiaDR3_2230104696925290368_cutout.png` and `WD_GaiaDR3_493804110990650240_cutout.png` — both are museum-quality isolated white-blue WDs inside the 6" WISE PSF with zero background galaxy blends, clean DSS2->Gaia proper motion, and dead-center bright unWISE W1/W2 point sources.
- **Top 6 Hits for Backyard Worlds / NASA Disk Detective:**
  1. `WD_GaiaDR3_2230104696925290368` (`343.9409, +72.7270`, `d=142.3 pc`, `G=17.76`, `RUWE=1.042`, `W1-W2=1.10 [15.4σ]`, `d(G-W2)=2.84 [40.2σ]`)
  2. `WD_GaiaDR3_493804110990650240` (`59.8368, +68.7365`, `d=217.5 pc`, `G=17.74`, `RUWE=1.026`, `W1-W2=0.80 [10.5σ]`, `d(G-W2)=3.62 [48.7σ]`)
  3. `WD_GaiaDR3_1985025719755868032` (`342.4238, +47.5151`, `d=275.5 pc`, `G=18.44`, `RUWE=1.030`, `W1-W2=1.21 [8.6σ]`, `d(G-W2)=3.03 [26.2σ]`)
  4. `WD_GaiaDR3_3297624010960666624` (`63.3605, +7.3524`, `d=210.3 pc`, `G=18.23`, `RUWE=1.007`, `W1-W2=0.90 [8.0σ]`, `d(G-W2)=3.21 [31.2σ]`)
  5. `WD_GaiaDR3_105814662595865216` (`31.0306, +27.0007`, `d=282.4 pc`, `G=18.65`, `RUWE=1.013`, `W1-W2=1.13 [6.3σ]`, `d(G-W2)=3.29 [21.7σ]`)
  6. `WD_GaiaDR3_4496424077048759296` (`270.6986, +12.7591`, `d=197.6 pc`, `G=18.01`, `RUWE=1.002`, `W1-W2=0.72 [5.3σ]`, `d(G-W2)=2.54 [21.0σ]`)

---

## Track 3: TESS Variable Stars (Sectors 87–90) — **27 STRICTLY SIMBAD-CLEAN VERIFIED** *(29 total)*

- **Catalog:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables/wave2/vetted_variables.csv`
- **Plots:** `/Users/a2251/.gemini/antigravity/scratch/astro-hunter/swarm_variables/wave2/plots/` (29/29 verified non-empty 2-panel folded phase PNGs)
- **Audit Results:** `bad_coords = 0`, `int_dups = 0`, `w1_dups = 0`, `CROWDSAP = 0.733–1.000`, `SAP/PDC = 0.72–1.11`, Sectors `{87: 9, 88: 9, 89: 7, 90: 4}`, Types `{EA: 4, EB: 2, ROT/ELL: 23}`.
- **Verifier Caveats:**
  - **2 SIMBAD Known Cepheids (`Ce*`) Flagged:** `TIC 177283525` (`UCAC4 083-011548`, `P=8.409d`) and `TIC 300449915` (`UCAC4 098-016063`, `P=2.954d`) have SIMBAD `otype = Ce*` — excluded from the strictly SIMBAD-clean count (**27 strictly SIMBAD-clean**).
  - **VSX API Status:** **4 strictly SIMBAD-clean candidates already confirmed `0_RECORDS` on AAVSO VSX** (`TIC 453098720`, `TIC 379953926`, `TIC 141124793`, `TIC 385706895`); **23 hit `VSX_TIMEOUT`** and need a quick browser VSX check prior to submission.
- **Visual Spot-Check of Crown-Jewel Detached Eclipsing Binaries (`EA`):**
  1. **`TIC 176874062` (`TYC 9189-349-1`, S88, `T=11.64`, `CROWDSAP=0.984`):** Textbook totally-eclipsing flat-bottomed **`EA`** (`P = 8.727001 d`, `BJD0 = 2460702.05926`, primary `21.65%`, secondary `5.37%` @ phase `0.502`, `D = 2.5%` / `5.24 hr`, `SAP/PDC = 0.98`). Plot: `swarm_variables/wave2/plots/tic_176874062_s88_vsx_phase.png`.
  2. **`TIC 443864464` (**NOT IN SIMBAD**, S88, `T=12.02`, `CROWDSAP=0.957`):** Razor-sharp eccentric detached **`EA`** with true orbital period **`P = 4.375518 d`** *(CSV folded at `2×P = 8.751036 d`)*, `BJD0 = 2460700.52882`, primary `5.80%`, eccentric secondary `~1.3%` @ phase `~0.48`, `SAP/PDC = 0.94`, `bkg_sig = 0.8`, `mom_sig = 2.15`. Plot: `swarm_variables/wave2/plots/tic_443864464_s88_vsx_phase.png`.
  3. **`TIC 176954188` (`TYC 9185-172-1`, S90, `T=9.89`, `CROWDSAP=0.971`):** `EA+BY` (`P = 9.772885 d`, `BJD0 = 2460754.57149`, primary `2.18%`, secondary `1.93%`).

---

## Track 4: TESS Exoplanets (Wave 2 + Wave 2B) — **VERIFIED NULL (0 False Positives)**

- Scanned **5,400 fresh non-TOI/cTOI 2-min SPOC targets** across Sectors 87–90 (2,400 targets) and Sectors 95–96 (3,000 targets, 386 cool M/K-dwarfs at `SNR >= 6.5` with inline TPF difference-image `<0.50 px`).
- Recovered 1 real on-target `SNR=11.7` single transit (`TIC 311925584`, `TPF = 0.19 px`) cleanly rejected by Harvard SIMBAD as a known `SB*` — confirming pipeline & TPF localization sensitivity with **0 false positives**.
