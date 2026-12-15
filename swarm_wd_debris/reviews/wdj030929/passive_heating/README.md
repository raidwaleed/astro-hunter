# WDJ030929.20−690428.13 · Passive heating test

Can a very low mass companion passively reradiate enough light to explain a short change in the optical brightness of [Gaia DR3 4646377710523903104](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/355/epphot&Source=4646377710523903104)?

**Exploratory result for independent review.** The largest G change among two qualifying pairs was **+322.48 ± 10.29 electrons/s**, above a **229.59 electrons/s** ceiling for the restricted model below. Selection was retrospective. The quoted error combines formal flux errors only. The comparison cannot establish an astrophysical cause or statistical significance. This calculation was developed with AI assistance. The [earlier infrared analysis](../README.md) remains inconclusive about common motion.

## Inspect the measurements

- [All short pairs](results/short_pairs.csv) come from 44 accepted G measurements among 48 visits. Fifteen pairs were within six hours. Seven had accepted G, BP and RP fluxes on both visits. Two also had neither G extra-scatter flag. The other qualifying pair changed by +91.5 electrons/s in G. Missing fluxes and flags matter.
- In the selected pair, visits `67186111025525500` and `67190203317916049`, G rose from 676.19 to 998.67 electrons/s. BP and RP rose by about 40% each. The 106.57 min separation is a sampling interval. The test does not fit or require the [catalogued 88.6 min signal](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=I/358/vst&Source=4646377710523903104) to be an orbit. A later pair with a similar decline has one G scatter flag.
- [Field comparisons](results/field_pairs.csv) use other Gaia epoch sources within 20 arcmin, with accepted G measurements within 60 seconds of each target transit. At `target_time=2611.868837`, eight others have a median change of −0.001 mag, ranging from −0.055 to +0.142 mag. The target changed by −0.423 mag. Selection for variability, differences in brightness, blends and [scan-angle effects](https://www.aanda.org/articles/aa/pdf/2023/06/aa45353-22.pdf) limit this comparison.

## Check the energy limit

[power.py](power.py) computes the [reference envelope](results/limit.csv) and a [sensitivity grid](results/power_grid.csv). Read the comments at `l1`, `response` and `energy`. The upper bound assumes all of the following.

1. A steady, spherical, isotropically radiating primary. Direct light and other contributions remain constant. No eclipse, variable obscuration, stored-energy release or beaming.
2. A synchronously rotating, circular binary with a secondary inside its Roche lobe, mass ratio M₂/M₁ ≤ 0.10, and separation a. The adopted H and He fits have R₁/a < 0.020 for periods ≥80 min. The inner Lagrange point lies within 0.283a of the secondary. This enclosing sphere differs from the smaller volume-equivalent radius used for illustration.
3. Primary bolometric flux ≤1.32 × 10⁻¹⁵ W/m². This covers the two [catalogue fits](https://doi.org/10.1093/mnras/stab2672) with parallax offsets up to twice the reported uncertainty, using R₁² = GM₁/g, inverse-parallax distance and no extinction correction. Larger mass ratios and the hotter sensitivity fit in the grid fall outside the reference assumptions. The hotter scenario uses a fit to mean G and flagged GALEX photometry.
4. Local Lambertian re-emission with instantaneous reradiated power ≤ intercepted power. To favor the model, allow all reradiated light to emerge at the wavelength giving the largest Gaia count rate per watt.

Enlarging the enclosing sphere by R₁ gives a cone with sin θ ≤ 0.303. Its sky fraction is η = (1 − √(1 − 0.303²))/2 ≈ 0.02350. A diffuse patch sends at most four times the isotropic average power per steradian toward us. With κ ≤ 1.85 × 10¹⁸ electrons m²/J from the [G response](https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=GAIA/GAIA3.G) and [Riello et al., Eq. 7 and Table 3](https://arxiv.org/abs/2012.01916), the change in count rate satisfies **|ΔG| ≤ 4ηκFbol**. If the measured change is intrinsic, at least one assumption needs revision. Independent optical measurements and a spectroscopic luminosity check would test the interpretation.

## Reproduce

Run from this directory with Python 3.12. This first command uses only the standard library and existing results. It checks arithmetic and selection within the recorded tables.

```sh
python3 -I -B check_results.py
```

For a fresh calculation, use a scratch checkout with assertions enabled. The scripts write into `results/`. The downloader keeps existing files in the ignored `data/` directory and checks row counts on download. Use a fresh directory to force a new retrieval.

```sh
python3 -m pip install -r requirements.txt
python3 fetch_inputs.py
python3 power.py
# Optional infrared comparisons
python3 fetch_inputs.py --infrared
python3 sky.py
python3 thermal.py
python3 -I -B check_results.py
git diff -- results/
```

[fetch_inputs.py](fetch_inputs.py) records the VizieR and SVO queries. The data come from ESA Gaia and DPAC, VISTA VHS, and the SVO Filter Profile Service. [parameters.json](parameters.json) records the fixed source parameters and derived stellar fluxes used in the tests. Preserve IDs as text.

## Separate infrared checks

- [Ks predictions](results/sky_predictions.csv) and [sensitivity](results/sky_sensitivity.csv) assume one constant point source. On 2027-10-05 a stationary source accounting for the full estimated residual would be about 0.665″ southwest of the star at Ks 18.40. The predicted unresolved centroid shift of 0.292″ measures a different quantity. The small original positional offset is consistent with the field scatter. No background source has been resolved here.
- [Two-band cases](results/conditional_central.csv) and [full grid](results/conditional_grid.csv) assume matched sampling, grey thermal emission and a spherical area set by [Eggleton's volume radius](https://doi.org/10.1086/160960). Moving AllWISE W2 fainter by one quoted error reverses the illustrative comparison. The WISE reductions share images. The calculation cannot exclude a real companion.
- [sky.py](sky.py) uses [VHS](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=II/367&SrcID=473201216012) and G-normalized interpolations of the [Montréal models](https://www.astro.umontreal.ca/~bergeron/CoolingModels/) using 2MASS J and Ks as proxies. [thermal.py](thermal.py) uses [AllWISE](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=II/328/allwise), [CatWISE](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=II/365/catwise), [DR10 brick 0474m690](https://portal.nersc.gov/cfs/cosmo/data/legacysurvey/dr10/south/tractor/047/tractor-0474m690.fits) object 3536, and [Wright et al. Table 1](https://arxiv.org/abs/1008.0031). The scripts reuse the stellar interpolation results in microjanskys. They do not refit the atmosphere.

## Questions for a reviewer

1. Derive the maximum count rate independently. Can a counterexample satisfy every stated assumption, including the angular and energy limits?
2. Inspect the rejected pairs and other sources. Can scan direction, cross-matching, flag selection or source confusion produce the selected change? The three bands share one observatory.
3. How much could the inferred primary luminosity change for a variable or composite source? Identify the weakest assumption and the most informative independent observation.
4. For each problem, give the exact file and function or table row, a reproducible test and its effect on the conclusion. Distinguish an error in the calculation from a breakdown of the physical model.
