# Held-out test of TESS transit vetting gates: frozen plan, star lists and code

Start with [TEST_PLAN.md](TEST_PLAN.md). It fixes the stars, the code and the pass limits before any result exists.

| File | What it is |
|---|---|
| `TEST_PLAN.md` | The plan: four claims, their limits, and what each outcome means |
| `lock.json` | SHA-256 hashes of the code, star lists and public input files |
| `holdout_manifest.csv` | Held-out eclipsing binaries (EB), noise signals (NTP) and undecided candidates (PC), in run order |
| `toi_labels.csv` | Confirmed and known planets (CP, KP) and false positives (FP) from ExoFOP, saved 26 December 2026 |
| `used_planets.csv` | 251 planets left out because the gates may have been tuned on them |
| `d1_stars.csv.gz` | 15,000 stars for the upside-down light curve test |
| `run_holdout.py`, `analyse_holdout.py` | Run the test; apply the limits |
| `build_*.py`, `recover_used_planets.py` | How the lists were made. The first also needs a full ExoFOP `toi.csv` |

`run_holdout.py` refuses every held-out star until `lock.json` records the archive's DOI and date.
It needs the 134 public SPOC tables named in `lock.json`, from https://archive.stsci.edu/missions/tess/catalogs/tce/.

Check the package: `pip install -r requirements.txt numba pytest` (`numba` is for the upside-down test), then `python -m pytest tests/test_holdout.py`.

Source: https://github.com/raidwaleed/astro-hunter. The plan and code were written largely by Anthropic's Claude Code at the
author's direction.
