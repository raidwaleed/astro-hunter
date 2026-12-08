# Brown Dwarf CatWISE2020 Sweep Summary (`swarm_brown_dwarfs`)

## Sweep Configuration
- **Target**: Uncatalogued nearby cold brown dwarfs (`W1 - W2 > 1.0`, `12.5 <= W2 <= 16.0`, `w2snr > 12`, `ab_flags = '00'`, `nb = 1`, `PM > 200 mas/yr`, `PM SNR > 6`, `|glat| > 25 deg`).
- **Sky Coverage**: 96 non-overlapping high-galactic-latitude 3-deg cones across SGC (RA 0–75, RA 320–355, Dec -35 to +25) and NGC outside RA 140–225 Dec 0–35 (Dec -20 to -10, Dec +42 to +52, RA 128–132, RA 235–242).
  - **69 cones completed cleanly (~1,950 sq deg)**; 27 cones timed out at 60s on IRSA TAP.
  - Note: NOIRLab Data Lab TAP (`datalab.noirlab.edu/tap/sync`) timed out on all tables (`catwise2020.main`, `allwise.source`, `ls_dr10.tractor`) during the run, so the pipeline automatically fell back to **IRSA TAP** (`catwise_2020`, `allwise_p3as_psd`) + **Harvard SIMBAD TAP** + **Legacy Survey DR10 cutouts** (`unwise-neo4`, `unwise-neo7`, `ls-dr10`).

## Vetting Results (185 Unique Raw CatWISE2020 Hits)
| Category | Count | Notes |
|---|---:|---|
| **GOLD uncatalogued brown dwarfs** | **0** | Strict null result across ~1,950 sq deg |
| **Confirmed Known in SIMBAD** | **24** | Includes **7 known T/Y brown dwarfs** (e.g., Y0 dwarf `WISE J2220-3628` W1-W2=3.58, Y1 dwarf `WISEA J2354+0240` W1-W2=3.01, `WISEU J0048+2508` PM=1384 mas/yr, `WISE J0135+1715`, `WISE J1257+4008`, `WISE J0259-0346`, `SIMP J2233-1331`) + 1 PM* + QSOs/AGNs — confirms pipeline sensitivity |
| **CatWISE2020 10" Neighbor Blends** | **91** | Eliminated by strict 10" CatWISE anti-blend filter |
| **Weak / Unaligned AllWISE Motion** | **58** | Failed `shift >= 1.1"` & `cos_sim > 0.75` (0 even reached `shift >= 0.8"` & `cos_sim > 0.7`) |
| **AllWISE 10" Neighbor Blends** | **4** | Eliminated by strict 10" AllWISE anti-blend filter |
| **No AllWISE Counterpart (<10")** | **8** | Visually inspected via unWISE NEO4/NEO7 + LS-DR10 cutouts (`cutouts/no_aw_*.png`): all are bright-star halos, diffraction spikes, or stationary blue optical stars |

## Saved Artifacts
- Raw 96-patch hits (185 rows): `raw_catwise_hits_all.csv`
- Recovered known SIMBAD objects (24 rows): `recovered_known_simbad_bds.csv`
- Inspected `NO_ALLWISE` non-SIMBAD sources (8 rows + WiseView URLs): `no_allwise_clean_candidates.csv`
- Cutouts (unWISE NEO4, NEO7, LS-DR10): `cutouts/no_aw_01_*.png` .. `no_aw_06_*.png`
- Gold candidates table (0 rows): `gold_brown_dwarf_candidates.csv`
