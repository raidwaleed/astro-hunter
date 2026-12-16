# A matched field-star pilot

**Question.** Among stars observed on the same Gaia scan, does a larger fraction of
white-dwarf candidates than matched field stars pass a fixed within-visit screen?
A difference would be an association with the selection and measurement process.
Establishing a stellar origin needs additional evidence.

## Freeze before looking at detector series

1. Start from the [Gentile Fusillo et al. EDR3 catalogue](https://doi.org/10.26093/cds/vizier.75083877).
   Use Pwd > 0.95, 18.45 ≤ G ≤ 19.05, 0.50 ≤ BP−RP ≤ 0.90 in EDR3 and
   |Galactic latitude| ≥ 20°. This colour range is disjoint from the reference
   screen. Exclude earlier detector panels and individual follow-ups. Keep
   catalogue-only matches irrespective of variability labels. The holdout is at
   the level of new detector series. Catalogue features from Gaia share upstream data.
2. Sort by the SHA-256 digest of UTF-8 `visit-pairs-v1/` followed by the decimal
   EDR3 identifier. Take the first 320 candidates. Record source exclusions and
   coverage. Use DR4 `dr3_neighbourhood` on these DR4 IDs and require exactly one
   row marked probable per DR4 ID, the same EDR3 identifier and <300 mas
   separation. This deliberately drops changed IDs and some ambiguous cases.
   Require DR4 parallax at least five times its reported uncertainty.
3. For both arms require positive parallax uncertainty, RUWE < 1.4, IPD multiple
   peaks ≤ 5% and `unreliable_g_photometry=false`. Build a **low-parallax field
   comparison** in each order-8 nested sky cell (source ID shifted right 43 bits).
   Require 18.1 ≤ DR4 G ≤ 19.4, 0.1 ≤ DR4 BP−RP ≤ 1.3,
   −4σ < parallax and parallax + 3σ < 2 mas. Exclude the seed list and prior
   detector IDs. Field stars can vary and can include misclassified objects.
4. In hash order keep at most one pair per cell, within 0.25° on the sky.
   Match DR4 G and BP−RP to within 0.12 mag each. Minimize the sum of the three
   squared differences divided by their respective squared tolerances, breaking
   ties by lower field ID. Use at most the first 96 matched pairs. Freeze the
   IDs, input snapshots, code and this protocol by SHA-256 before any new
   per-CCD retrieval. Never replace a star based on a light curve.
5. Record missing catalogue batches, unmatched candidates, missing archives and
   losses at the visit cut. With partial retrieval label the available subset a
   **feasibility check**. A failed query or an absent time series supplies no
   negative observation. Report partial coverage separately. Avoid changing the
   matching rules after seeing outcomes.

## Endpoint and checks

Use the routine visits and base thresholds in [the screen](README.md). Within
each pair, accept the same field of view and mean AF times at most 90 s apart.
Greedily take the shortest time difference first without reusing visits, breaking
ties by candidate then field transit ID. Include pairs with ≥10 matched visits.
Use every matched visit so each side has equal opportunity within a pair.

The primary endpoint is **at least one trigger of either sign per star**.
Tabulate candidate-only, field-only, both and neither. The paired difference is
(candidate-only − field-only) / eligible pairs. The two-sided exact McNemar
calculation conditions on discordant pairs. It assumes independent pairs and
exchangeable directions under the null. A null result with few discordant pairs
is weak evidence. With zero discordant pairs the script reports no p-value.
Sky position, proper motion, image crowding, scan geometry, calibration and
selection can still confound this comparison. Report the test as descriptive
for incomplete coverage. This pilot has no prespecified power to detect a
population effect.

Two descriptive checks use the same pairs. First, require the same CCD row as
well as the same field of view and reapply the ten-visit minimum. Second, use
the original visit matches and the stricter combined thresholds. Report both
directions and all denominators. Do not search for more favourable cuts.

## Reuse on a catalogue snapshot

`match.py` accepts a seed CSV with a `GaiaEDR3` column, an exclusion file with
one DR4 ID per line and the catalogue CSVs described below. The seed list and
exclusion file are inputs. Archive queries and old follow-up lists are outside
this public methods package. `paired.py` accepts a CSV with columns
`candidate,field`, each a decimal DR4 ID used once. Additional columns are ignored.

```sh
python3 match.py panel.csv exclude.txt --candidates seed*.csv --fields field*.csv > matches.csv
head -n 97 matches.csv > pairs.csv
sha256sum PROTOCOL.md screen.py match.py paired.py pairs.csv > freeze.sha256
# Only after freezing, obtain the epoch archives for both columns of pairs.csv.
python3 paired.py AdditionalErrorsGccd.csv pairs.csv paired_data/*.zip
```

For both sets of catalogue rows export `source_id,ra,dec,phot_g_mean_mag,bp_rp,
ruwe,ipd_frac_multi_peak,unreliable_g_photometry,parallax,parallax_error` from
`gaiadr4.gaia_source`. For the candidate rows join
[`gaiadr4.dr3_neighbourhood`](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_cross_match/ssec_dm_dr3_neighbourhood.html)
on DR4 `source_id` and retain `dr3_source_id,probable_match,angular_distance`
for all candidate associations. Use unrounded values and preserve IDs as
integers or strings. The field catalogue must cover the same cells.
The two-element arrays in the paired output are ordered candidate, field.
No independent telescope data enter this comparison.
