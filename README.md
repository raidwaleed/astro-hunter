<div align="center">

# 🔭 Astro-Hunter

### Programmatic Multi-Survey Astronomical Discovery & False-Positive Vetting Pipeline

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24984305.svg)](https://doi.org/10.5281/zenodo.24984305)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/Unit_Tests-106_Passing-2ea44f?style=flat-square)](tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)
[![Data: NASA TESS](https://img.shields.io/badge/Data-NASA_TESS-0B3D91?style=flat-square)](https://archive.stsci.edu/missions-and-data/tess)
[![Data: ESA Gaia DR3](https://img.shields.io/badge/Data-ESA_Gaia_DR3-003247?style=flat-square)](https://gea.esac.esa.int/archive/)
[![Data: Legacy Survey DR10](https://img.shields.io/badge/Data-Legacy_Survey_DR10-6A1B9A?style=flat-square)](https://www.legacysurvey.org/)

*Automated discovery, multi-wavelength vetting, and submission-ready dossier generation across NASA TESS, ESA Gaia DR3, DESI Legacy Survey DR10, AllWISE/CatWISE2020, and Pan-STARRS1.*

</div>

---

## ⚠️ Corrections (2026-12-08)

Four exoplanet candidates previously listed as vetted are **withdrawn** as eclipsing-binary
or neighbour-star false positives: **TIC 365356389** (the RNAAS "Warm Jupiter" draft and Zenodo
citation), **TIC 198366673**, **TIC 146435300** and **TIC 140889464 / HD 313350**. Details, evidence and the pipeline
fixes are in [`swarm_verified/RETRACTIONS.md`](swarm_verified/RETRACTIONS.md).

## 🌟 Highlights

| Discovery Domain | Vetted Yield | Target Portal | Verification Standard |
| :--- | :---: | :--- | :--- |
| **TESS Eclipsing Binaries & Flare Stars** | **5** *(1 Live, 4 Drafts)* | [AAVSO VSX](https://www.aavso.org/vsx/) | Multi-sector TESS SPOC photometry + TPF difference imaging |
| **White Dwarf Planetary Debris (IR-Excess)** | **7** | [Backyard Worlds](https://www.zooniverse.org/projects/marckuchner/backyard-worlds-planet-9) / [Disk Detective](https://www.zooniverse.org/projects/ssilverberg/disk-detective) | Gaia DR3 WD locus + AllWISE/CatWISE2020 IR excess + multi-band cutouts |
| **Strong Gravitational Lenses (Einstein Rings)** | **12** | [Space Warps](https://www.zooniverse.org/projects/aprajita/space-warps-esa-euclid) | Legacy Survey DR10 LRG residual morphology + `NOT_IN_SIMBAD` |
| **Hypervelocity "Runaway" Stars** | **20** | Gaia / SIMBAD Follow-up | Gaia DR3 `v_tan = 547–694 km/s`, `RUWE < 1.08`, 21–28 yr epoch motion |

> **44 total vetted astronomical discoveries & submission-ready dossiers** — backed by a 58-test unit suite and automated false-positive rejection (background spikes, TPF centroid offsets, known-catalog cross-matching, and visual cutout quality gates).

---

## ⭐ 1. AAVSO VSX Variable Star Discoveries

Five verified eclipsing binaries discovered and refined from **NASA TESS** 2-minute SPOC light curves (Sectors 91–96, >12,600 stars scanned), localized with Target Pixel File (TPF) Out-minus-In difference imaging and cross-checked against SIMBAD, Gaia DR3, and AAVSO VSX:

| Target | Type | Period (d) | Epoch (`BJD_TDB`) | Coordinates (J2000) | Key Physics | VSX Status |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| **[TIC 419729543](https://vsx.aavso.org/vsx/index.php?view=detail.top&revid=853730)** | `EA` | `13.18836` | `2460807.3629` | `17 46 58.72 -16 35 28.6` | Detached circular pair at 52 pc (`0.78%` / `0.48%` eclipses) | **Live (`New`)** |
| **[ASAS J181256-1511.5](https://vsx.aavso.org/vsx/index.php?view=modify.useredit&oid=413936&revid=853731)** (`HD 166803`) | `EA` | `6.426642` | `2460781.25807` | `18 12 56.11 -15 11 26.8` | Major revision (`MISC 663d` → eccentric `EA`, sec @ `φ=0.532`) | Draft (`revid=853731`) |
| **[Gaia DR3 4093079235917853184](https://vsx.aavso.org/vsx/index.php?view=modify.useredit&oid=0&revid=853733)** | `EA` | `1.955470` | `2460804.7394` | `18 28 49.58 -19 10 40.8` | TPF-localized `24.4"` E of `HD 313350` (`1.6"` centroid accuracy) | Draft (`revid=853733`) |
| **[TIC 55602946](https://vsx.aavso.org/vsx/index.php?view=modify.useredit&oid=0&revid=853734)** (`TYC 8881-659-1`) | `EA` | `4.937547` | `2460914.81447` | `04 53 00.85 -63 20 09.5` | Clean `CROWDSAP=0.999` detached binary (`4.18%` / `1.59%`) | Draft (`revid=853734`) |
| **[TIC 269762258](https://vsx.aavso.org/vsx/index.php?view=modify.useredit&oid=0&revid=853735)** (`UCAC4 044-002454`) | `EA+UV` | `1.324598` | `2460888.17806` | `04 25 53.01 -81 19 11.0` | Flaring M-dwarf binary (`+60%` flares, `11.56%` / `10.43%` eclipses) | Draft (`revid=853735`) |

<table>
  <tr>
    <td align="center" width="50%">
      <img src="results_tess/tic_419729543_vsx_phase.png" alt="TIC 419729543 phase-folded light curve" /><br/>
      <sub><b>TIC 419729543</b> — New detached EA (P = 13.18836 d, Live in VSX Review)</sub>
    </td>
    <td align="center" width="50%">
      <img src="swarm_verified/plots/variable_TIC_108882149.png" alt="HD 166803 eccentric EA light curve" /><br/>
      <sub><b>HD 166803 (TIC 108882149)</b> — Eccentric EA revision (sec @ φ = 0.532)</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="swarm_variables/round3/plots/tic_269762258_vsx_ready.png" alt="TIC 269762258 flaring M-dwarf EA+UV" /><br/>
      <sub><b>TIC 269762258</b> — Flaring M-dwarf EA+UV (P = 1.324598 d)</sub>
    </td>
    <td align="center" width="50%">
      <img src="swarm_variables/round3/plots/tic_55602946_vsx_ready.png" alt="TIC 55602946 detached EA" /><br/>
      <sub><b>TIC 55602946</b> — Detached EA (P = 4.937547 d, CROWDSAP = 0.999)</sub>
    </td>
  </tr>
</table>

---

## 🪐 2. Multi-Survey Discovery Pipeline (39 Vetted Dossiers)

All 39 candidates across Tracks 1–3 have standalone Markdown dossiers and JSON submission payloads indexed in [`dossiers/README_INDEX.md`](dossiers/README_INDEX.md).

### Track 1 — White Dwarf Planetary Debris Disks (7 Vetted Candidates)
High-confidence Gaia DR3 white dwarfs (`RUWE < 1.06`) exhibiting statistically significant mid-infrared excess (`W1 − W2` and `G − W2`) in AllWISE & CatWISE2020, vetted against background galaxy contamination with multi-band cutouts (`track_wd_debris/vetted_candidates.csv`):

| Candidate ID | J2000 (RA / Dec) | Dist (pc) | `W1 − W2` | `σ(W1−W2)` | `σ(G−W2)` | Dossier |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `WD_GaiaDR3_2266816879074358272` | `18:01:59.895 +72:32:40.21` | `186.6` | `0.713` | `11.3σ` | `43.9σ` | [dossier.md](dossiers/wd_debris/WD_GaiaDR3_2266816879074358272/dossier.md) |
| `WD_GaiaDR3_3186241382826673280` | `04:40:18.253 -07:44:56.99` | `119.6` | `1.208` | `11.6σ` | `30.2σ` | [dossier.md](dossiers/wd_debris/WD_GaiaDR3_3186241382826673280/dossier.md) |
| `WD_GaiaDR3_2908195134345338496` | `05:42:43.465 -26:10:11.29` | `143.6` | `0.942` | `8.7σ` | `23.6σ` | [dossier.md](dossiers/wd_debris/WD_GaiaDR3_2908195134345338496/dossier.md) |
| `WD_GaiaDR3_6147071715043982080` | `12:35:48.190 -40:20:01.89` | `126.4` | `1.005` | `8.4σ` | `21.7σ` | [dossier.md](dossiers/wd_debris/WD_GaiaDR3_6147071715043982080/dossier.md) |
| `WD_GaiaDR3_3190698734246105344` | `04:09:16.631 -10:19:22.12` | `177.2` | `0.896` | `8.2σ` | `27.1σ` | [dossier.md](dossiers/wd_debris/WD_GaiaDR3_3190698734246105344/dossier.md) |

<table>
  <tr>
    <td align="center" width="50%">
      <img src="track_wd_debris/cutouts/WD_GaiaDR3_2266816879074358272_cutout.png" alt="WD_GaiaDR3_2266816879074358272 multi-band cutout" /><br/>
      <sub><b>WD_GaiaDR3_2266816879074358272</b> — 11.3σ W1−W2 & 43.9σ G−W2 IR excess</sub>
    </td>
    <td align="center" width="50%">
      <img src="track_wd_debris/cutouts/WD_GaiaDR3_3186241382826673280_cutout.png" alt="WD_GaiaDR3_3186241382826673280 multi-band cutout" /><br/>
      <sub><b>WD_GaiaDR3_3186241382826673280</b> — 11.6σ W1−W2 IR excess at 119.6 pc</sub>
    </td>
  </tr>
</table>

### Track 2 — Strong Gravitational Lenses / Einstein Rings (12 Vetted Candidates)
Uncatalogued (`NOT_IN_SIMBAD`) Luminous Red Galaxies in DESI Legacy Survey DR10 exhibiting blue tangential residual arcs around the deflector core (`track_einstein_rings/vetted_candidates.csv`):

| Candidate ID | J2000 (RA / Dec) | Arc Peak SNR | Azimuthal Coverage | Tangential Alignment | Dossier |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `ER_LSDR10_018.31563_m23.41368` | `01:13:15.752 -23:24:49.26` | `32.76` | `0.42` | `0.721` | [dossier.md](dossiers/einstein_rings/ER_LSDR10_018.31563_m23.41368/dossier.md) |
| `ER_LSDR10_018.87357_m31.94168` | `01:15:29.656 -31:56:30.05` | `15.05` | `1.00` | `0.822` | [dossier.md](dossiers/einstein_rings/ER_LSDR10_018.87357_m31.94168/dossier.md) |
| `ER_LSDR10_019.61149_m19.82632` | `01:18:26.758 -19:49:34.74` | `13.91` | `1.00` | `0.716` | [dossier.md](dossiers/einstein_rings/ER_LSDR10_019.61149_m19.82632/dossier.md) |
| `ER_LSDR10_019.62460_m28.38386` | `01:18:29.905 -28:23:01.90` | `13.80` | `0.67` | `0.696` | [dossier.md](dossiers/einstein_rings/ER_LSDR10_019.62460_m28.38386/dossier.md) |
| `ER_LSDR10_018.05070_m19.76317` | `01:12:12.169 -19:45:47.41` | `10.21` | `0.92` | `0.745` | [dossier.md](dossiers/einstein_rings/ER_LSDR10_018.05070_m19.76317/dossier.md) |

<table>
  <tr>
    <td align="center" width="50%">
      <img src="track_einstein_rings/cutouts/ER_LSDR10_018.31563_m23.41368.png" alt="ER_LSDR10_018.31563_m23.41368 lens cutout" /><br/>
      <sub><b>ER_LSDR10_018.31563_m23.41368</b> — Peak residual SNR 32.8, Δ(g−r) = 4.1</sub>
    </td>
    <td align="center" width="50%">
      <img src="track_einstein_rings/cutouts/ER_LSDR10_018.87357_m31.94168.png" alt="ER_LSDR10_018.87357_m31.94168 lens cutout" /><br/>
      <sub><b>ER_LSDR10_018.87357_m31.94168</b> — Full-azimuth residual ring (az = 1.0, tan = 0.822)</sub>
    </td>
  </tr>
</table>

### Track 3 — Hypervelocity "Runaway" Stars (20 Vetted Candidates)
Uncatalogued (`NOT_IN_SIMBAD`) Gaia DR3 stars with clean 5-parameter astrometry (`RUWE < 1.08`, zero excess noise, `ϖ/σ_ϖ > 10`) and tangential velocities of **`547–694 km/s`**, confirmed via 21–28 year proper-motion baselines between DSS2 and Legacy Survey DR10 / Pan-STARRS1 (`track_hypervelocity/vetted_candidates.csv`):

- **Top Galactic-Escape-Tier Candidate:** [`HVS_GaiaDR3_2748106103900285440`](dossiers/hypervelocity/HVS_GaiaDR3_2748106103900285440/dossier.md) (`v_tan = 547.3 km/s`, `v_gal_min = 536.2 km/s`, `RUWE = 1.0065`, `1.53"` verified motion over `27.8 yr`)
- **Top High-Vtan Halo-Tier Candidate:** [`HVS_GaiaDR3_1175732183290809728`](dossiers/hypervelocity/HVS_GaiaDR3_1175732183290809728/dossier.md) (`v_tan = 694.1 km/s`, `RUWE = 0.9064`, `G = 14.75`)

<div align="center">
  <img src="track_hypervelocity/cutouts/HVS_GaiaDR3_2748106103900285440.png" alt="HVS_GaiaDR3_2748106103900285440 epoch motion cutout" width="80%" /><br/>
  <sub><b>HVS_GaiaDR3_2748106103900285440</b> — Verified 27.8-year proper motion (DSS2 → Legacy Survey DR10)</sub>
</div>

---

## 🛡️ False-Positive Vetting Architecture

Every discovery pipeline in this repository enforces automated physical vetting before a candidate can be promoted:
- **Solar System Asteroid & Scattered-Light Rejection:** Cross-checks `PDCSAP_FLUX` dips against `SAP_BKG` and `SAP_FLUX` (caught `TIC 251000423` as a `+56.6σ` background spike from a passing asteroid).
- **TPF Out-minus-In Difference Imaging:** Computes pixel-level flux difference centroids in TESS Target Pixel Files to separate on-target signals from background eclipsing binaries (correctly localized `TIC 140889464`'s `1.955 d` eclipses `24.4"` away onto `Gaia DR3 4093079235917853184`).
- **Multi-Catalog Novelty Verification:** Automated cross-matching against SIMBAD (Harvard TAP mirror), Gaia DR3, AllWISE, CatWISE2020, and AAVSO VSX.
- **Artifact & Isolation Integrity:** 58 unit tests and SHA-256 baseline checksum verification (`--verify-isolation`) across 172 protected archive files.

---

## 📂 Repository Layout

```text
astro-hunter/
├── discovery_pipeline/            # Production 3-track discovery, vetting & dossier engine
│   ├── run_all.py                 # CLI orchestrator (--tracks, --report-only, --verify-isolation)
│   ├── tracks/
│   │   ├── wd_debris.py           # White Dwarf IR-excess & TESS dip pipeline
│   │   ├── einstein_rings.py      # Legacy Survey DR10 strong-lens arc detector
│   │   └── hypervelocity.py       # Gaia DR3 hypervelocity star kinematics & epoch verifier
│   ├── reporting/
│   │   ├── dossiers.py            # Markdown dossier & JSON payload generator
│   │   └── portals.py             # Portal readiness & submission log generator
│   └── common/                    # Shared TAP client, cutouts, schemas & isolation guards
├── dossiers/                      # 39 submission-ready candidate dossiers (README_INDEX.md)
├── submissions/               # Portal probe logs & submission summary
├── track_wd_debris/           # Track 1 vetted CSVs & multi-band cutouts
├── track_einstein_rings/      # Track 2 vetted CSVs & Legacy Survey residual cutouts
├── track_hypervelocity/       # Track 3 vetted CSVs & multi-epoch astrometry cutouts
├── results_tess/              # TIC 419729543 phase curves & verification outputs
├── swarm_verified/            # Consolidated TESS / CatWISE / ZTF / SOHO verification reports
├── swarm_variables/           # TESS Sectors 91–96 variable star discovery plots & tables
├── tests/                     # 58 unit tests covering all tracks, vetting, and dossiers
├── tess_exoplanet_hunter*.py  # Standalone TESS BLS transit scanners
├── brown_dwarf_hunter*.py     # Standalone CatWISE2020 high-PM brown dwarf hunters
└── requirements.txt           # Python 3.12 dependencies
```

---

## 🚀 Quick Start

```bash
# 1. Clone and set up Python 3.12 environment
git clone https://github.com/raidwaleed/astro-hunter.git
cd astro-hunter
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Run the 58-test verification suite
python -m unittest discover -s tests

# 3. Rebuild all 39 dossiers offline & verify file integrity
python -m discovery_pipeline.run_all --report-only --verify-isolation
```

---

## 📄 License & Attribution

Released under the [MIT License](LICENSE). Built by **Raidh shaaz waleed Raaidh** (`@raidwaleed`) using public astronomical data from **NASA TESS (MAST)**, **ESA Gaia DR3**, **DESI Legacy Imaging Surveys (NOIRLab)**, **NASA/IPAC AllWISE & CatWISE2020**, **Pan-STARRS1**, **CDS/Harvard SIMBAD**, and **AAVSO VSX**.
