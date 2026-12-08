# Brown Dwarf Round 2 Faint Sweep Summary (`swarm_brown_dwarfs/round2`)

## Sweep Configuration
- **Target**: Faint uncatalogued Backyard Worlds T/Y brown dwarfs via IRSA TAP `catwise_2020`.
  - **Round 2A (SGC + NGC, 60 3-deg cones, 46 completed cleanly = ~1,300 sq deg)**: `W2 = 15.6–17.0`, `w2snr > 10`, `W1 - W2 > 1.5` (or `w1mpro IS NULL` / `w1mpro > 17.5 & w2mpro < 16.5`), `PM > 250 mas/yr`, `PM SNR > 6`, `ab_flags='00'`, `nb=1`, `|glat| > 20 deg`.
  - **Round 2B (Deep South Dec -60 to -42, 32 3-deg cones, 11 completed cleanly = ~310 sq deg)**: `W2 = 15.5–17.0`, `w2snr > 10`, `W1 - W2 > 1.5` (or `w1mpro IS NULL`), `PM > 250 mas/yr`, `PM SNR > 5`, `ab_flags='00'`, `cc_flags='0000'`, `nb=1`, `|glat| > 25 deg`.
- **Anti-Blend & Novelty Filters**: Harvard SIMBAD TAP (25" smart check), 0 CatWISE2020 neighbors within 10", bright-star halo rejection (`W1/W2 < 8.5–9.5` within 55"–75"), AllWISE stationary rejection, and visual inspection of unWISE NEO4 vs NEO7 + LS-DR10 cutouts.

## Results (124 Unique Raw Faint CatWISE2020 Hits)
- **Recovered Known Faint Brown Dwarfs (2 — confirms faint sensitivity)**:
  1. `J114601.01+342459.5` (`W2=15.68, W1-W2=2.40, PM=546 mas/yr`) -> `WISE J114601.25+342458.4 (BD?)`
  2. `J215949.54-480855.5` (`W2=16.22, W1-W2=2.00, PM=882 mas/yr`) -> `WISE J215949.48-480854.9 (BD*)`
- **Catalog-Level Rejections**: 90 CatWISE 10" blends, 25 stationary AllWISE sources, 1 AllWISE 10" blend.
- **Visual Cutout Rejections (5/5 Round 2A survivors)**:
  - `J025237.31-275455.8`, `J231541.91-113519.0`, `J135217.46+350525.6`: WISE diffraction spikes (`cc_flags` wasn't filtered in 2A).
  - `J121121.26+264659.8`: Bright stationary blue optical point source in LS-DR10.
  - `J012047.43-014813.9`: Stationary optical/IR blend in NEO4/NEO7 & LS-DR10.
- **1 Clean Optically-Blank Deep South Candidate (Marginal — Needs WiseView Blink)**:
  - **`CWISE J030132.57-405211.8`** (`source_id=0456m409_b0-044314` / `RA=45.38574 deg, Dec=-40.86995 deg, b=-60.6 deg`)
  - `W2 = 16.60` (`w2snr = 13.0`), `W1 - W2 = 1.53`, `PM = 612 mas/yr` (`PM SNR = 6.8`), `ab_flags='00'`, `cc_flags='0000'`, `nb=1`, 0 CatWISE neighbors within 10", **NOT IN SIMBAD**, **completely blank in LS-DR10 optical** (no star, galaxy, or spike).
  - **Caveat**: Very faint in static single-epoch unWISE NEO4/NEO7 JPEGs (`deep_south/cutouts/01_J030132.57-405211.8.png`), so epoch-to-epoch motion is marginal visually and requires WiseView blink confirmation:
    `http://byw.tools/wiseview#ra=45.385740&dec=-40.869950&size=120&band=3&speed=125&minbright=-15.0&maxbright=120.0&window=1.0&diff_window=1&linear=1&color=&zoom=2&border=0&gaia=1&invert=1&maxdyr=0`

## Saved Files
- `round2_summary.md`
- `round2_faint_bd_survivors.csv` & `cutouts/01_*.png`..`05_*.png` (Round 2A)
- `deep_south/deep_south_survivors.csv` & `deep_south/cutouts/01_J030132.57-405211.8.png` (Round 2B)
- `raw_faint_catwise_hits.csv`, `recovered_known_faint_bds.csv`, `deep_south/raw_deep_south_hits.csv`, `deep_south/recovered_known_deep_south.csv`
