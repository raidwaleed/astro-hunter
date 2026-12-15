# Infrared motion check for WDJ030929.20−690428.13

**Open question.** Does the infrared light move with [Gaia DR3 4646377710523903104](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/355/gaiadr3&Source=4646377710523903104)? This candidate came from the [original infrared-excess screen](../../wave2/vetted_wd_debris.csv). The fits leave its physical origin unresolved. No new period, companion or disk is claimed.

## Optical follow-up

The [passive heating test](passive_heating/README.md) compares short Gaia brightness changes with the available reradiated power. It includes the selection cuts, all short pairs, the conditional upper bound and a separate check of the infrared predictions.

## Check the tables

From the repository root, use Python 3.12. The check runs offline with the standard library.

```sh
python3 -I -B swarm_wd_debris/reviews/wdj030929/check_results.py
```

[check_results.py](check_results.py) recomputes displacement projections from fitted centroids, the seasonal gap and control counts, WISE scores by band, and SPHEREx score totals and grid maxima. Passing these checks establishes arithmetic consistency. It cannot establish that the image models are accurate.

## WISE results

The target is object `3536` in Legacy Surveys DR10 brick `0474m690`. Positive scores favor the specified moving model over the stationary alternative. They are changes in weighted residual sums, with no calibration as probabilities. The along-track shifts below come from separately fitted positions projected onto the Gaia proper motion vector (+29.231, +55.675) mas/yr in east and north.

| W1 comparison | Images early + late | Expected shift | Fitted shift | Score |
| --- | ---: | ---: | ---: | ---: |
| Original 2010 to 2022–24 | 28 + 35 | +0.827″ | +1.213″ | +31.82 |
| Additional 2015–17 to 2020–22 | 36 + 35 | +0.313″ | +0.823″ | +12.37 |
| May only, 2015–17 to 2020–21 | 20 + 12 | +0.286″ | +1.278″ | +5.06 |
| November only, same years | 16 + 13 | +0.288″ | −0.166″ | −1.20 |
| Separate off-center images, 2010 to May 2023 | 7 + 8 | +0.804″ | +0.239″ | −0.98 |

- The [original W1 forecast](wise/extended.csv) beats all 46 comparison objects in both time directions. Controls share exposures and differ in brightness, color and crowding. Their ranks do not provide a false alarm probability.
- In the [additional W1 sample](fresh/positions.csv), 91 of 148 requested images arrived and 86 passed cuts. The [seasonal check](fresh/season_sensitivity.csv) is exploratory. Use `May_no2022` and `November` to match the years. Six of 46 controls show an absolute seasonal gap at least as large as 1.444″, or four of 39 after excluding boundary fits. These rows overlap the larger comparison.
- In the [band comparison](wise/bandtest.csv), filter on `scene=empirical` and `scale=1`. A source exactly on the Gaia track versus a moving photosphere plus stationary excess scores +11.19 in W1 and −11.29 in W2 if each band fits its own fixed position. Requiring a single fixed position gives +5.91 jointly. That constraint changes the number of free parameters. The adopted stellar fractions are sensitivity assumptions.

## SPHEREx results

Of 96 additional frames, 91 passed the same masks used on the initial sample. Only ten usable additional images were taken more than a day from every original observation. In the [score table](scores.csv), `hold` gives +29.499 against a source fixed at the star’s J2016 coordinates, +0.014 against one fixed at its predicted J2025.8 coordinates, and +0.121 after fitting a constant offset separately for each model. During the observation window the star should move only 0.066″. These frames alone provide little leverage on motion.

## Questions for independent review

1. In [predict.py](wise/predict.py) and [season.py](fresh/season.py), could differences in scan direction, profile shape, reference-star registration or masks explain the seasonal discrepancy? Recompute May and November with the same years and check the signed perpendicular component too.
2. In [common.py](wise/common.py), do the data justify tying the two bands to one sky position? Check sensitivity to the stellar fractions and to nuisance sources.
3. In [geometry.py](geometry.py), check the nuisance projection against [native.py](native.py) and the common-offset grid. What happens when nearby observations share systematic errors?
4. Report any failure with the file, row or function, a reproducible test and the effect on the interpretation. Keep empirical findings separate from proposed observations.

## Scope and provenance

The analysis was developed with AI assistance and is open for independent review. This branch contains analysis code, selection manifests and derived results. No raw survey images or catalog snapshots are bundled. The image-level scripts require external inputs. Run them in a scratch copy as they write tables and caches. The pinned numerical dependencies are in [requirements.txt](requirements.txt).

- **WISE** — [IRSA single exposures](https://irsa.ipac.caltech.edu/ibe/docs/wise/merge/merge_p1bm_frm/) are identified in [wise/exposures.csv](wise/exposures.csv) and [fresh/selection.csv](fresh/selection.csv). The [original selection](wise/selection.csv) records unavailable and excluded frames. Refit from `wise/` with `align.py`, `predict.py`, `stress.py` and `common.py`, then from `fresh/` with `recheck.py` and `season.py`. They expect local raw cutouts, a Gaia field in `wise/raw/gaia.tsv`, and a DR10 neighbor table or Tractor brick. `fresh/fetch_new.py` additionally uses the public WISE frame index.
- **SPHEREx** — [DR1 selection](https://irsa.ipac.caltech.edu/spherex-archive-documentation/spherex-data-releases/) is recorded in [original_frames.csv](original_frames.csv) and [frames.csv](frames.csv). The scripts expect the field catalogs under `inputs/` and cutouts in `first/` and `compact/`. The [selection script](select_holdout.py) uses an archived SIA query and pilot IDs. [native.py](native.py), [geometry.py](geometry.py), [negative.py](negative.py) and [summary.py](summary.py) implement the fits and diagnostics. Simulated noise assumes independent Gaussian projections.
- **Reference positions** — [Legacy Surveys DR10](https://www.legacysurvey.org/dr10/catalogs/), [Gaia EDR3 white dwarf catalog](https://doi.org/10.1093/mnras/stab2672) and [VISTA VHS](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=II/367). [forecast.py](forecast.py) uses the published coordinates and the Ks epoch of VHS 473201216012 to illustrate constant flux fractions. The table contains predictions for future comparisons. See also [Dennihy et al. on WISE source confusion](https://arxiv.org/abs/2002.01021).
