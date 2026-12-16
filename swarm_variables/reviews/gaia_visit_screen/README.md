# Can Gaia detect a brightness change within one visit?

This is an **exploratory method for review**. A visit contains up to nine G-band
measurements from successive astrometric field (AF) detectors. The test asks
whether the first three and the last three disagree even after removing any one
of those six measurements. It flags visits for inspection. A trigger alone
cannot establish an eclipse, a period, an event duration or a stellar origin.

## Public research notes · 16 December 2026

**[Raidh Shaaz Waleed](https://orcid.org/0009-0003-8360-7835)** · [Version record and checksums](pilot/RECORD.md)

- [WDJ030929.20−690428.13](target/README.md) shows one apparent change in
  calibrated photometry. Alternative image measurements reduce its rank.
  The stellar origin remains unconfirmed.
- [Matched pilot](pilot/README.md) found no triggers in 982 matched visits
  per group. The pilot cannot establish equal rates. The groups also differ
  in proper motion.

## What the reference run found

The [comparison manifest](comparison.csv) identifies 4,293 white-dwarf candidates
by public Gaia DR4 source ID. The original archive contained 376,035 rows.
Of these, 188,087 visits passed the detector checks. All 4,293 sources had at
least ten such visits. The chronological comparison flagged **53 visits on 51
stars**. Splitting the same six detectors into the other nine possible
three-against-three groups produced 6–16 flags per split.

| Selection | Visits | Trigger rule | Fades | Rises | Stars flagged |
|---|---:|---|---:|---:|---:|
| Clean | 188,087 | Base | 33 | 20 | 51 |
| Clean | 188,087 | Both extra cuts | 2 | 1 | 3 |
| Routine with source quality cuts | 185,799 | Base | 25 | 20 | 44 |
| Routine with source quality cuts | 185,799 | Both extra cuts | 0 | 1 | 1 |

[All 17 checks](reference.csv) include each extra cut on its own. We combined
the two extra cuts after inspecting the data. The zero in the last row cannot
give a discovery probability or an upper bound on astrophysical events.
Observations of the same star are correlated. Detector order also tracks time,
so instrument effects can produce an apparent chronological excess. The
mixed splits reuse the same measurements and give no permutation p-value.

The [matched field-star protocol](PROTOCOL.md) tests a different question.
Among stars observed on the same scan, how often do candidates trigger compared
with nearby field stars of similar colour and brightness? That pilot uses
different stars and a different colour range. The reference counts above are
from the original comparison sample only.

## Run the checks

Use Python 3.10 or later. The scripts use the standard library. Run from this
directory. The tests are synthetic and require no network access.

```sh
python3 -B -m unittest -v
python3 retrieve.py comparison.csv epochs
```

The second command previews the download size in batches. To replay the
comparison from the archive, obtain the
[ESA calibration ZIP](https://anonftp.cosmos.esa.int/pub/GAIA_PUBLIC_DATA/Gaia_DR4/gaia-dr4-coefficients-for-photometric-error-renormalization.zip).
Use the original **AdditionalErrorsGccd.csv** for individual G detectors. The
reader checks its SHA-256 digest. The commands below make 537 serial DataLink
requests. Allow for archive queues and rerun the retrieval command to resume
interrupted downloads. Use a separate directory for each manifest.

```sh
unzip -j gaia-dr4-coefficients-for-photometric-error-renormalization.zip '*/AdditionalErrorsGccd.csv'
python3 retrieve.py comparison.csv epochs --download
python3 screen.py --mixed AdditionalErrorsGccd.csv comparison.csv epochs/*.zip > replay.csv
diff -u reference.csv replay.csv
```

With the same Gaia-model CSV archives already on disk, skip the download and
point the glob at those files. The program checks for missing sources,
unlisted IDs and duplicate source/transit pairs. It cannot infer whether an
archive omitted individual visits. For a new sample, provide a CSV with
`source_id,safe` and record its selection separately. Preserve the full integer
IDs. Spreadsheet software can round them.

## Selection and arithmetic

* The original comparison used the [Gentile Fusillo et al. EDR3 catalogue](https://doi.org/10.26093/cds/vizier.75083877)
  with Pwd > 0.95, 18.45 ≤ G ≤ 19.05 and |BP−RP + 0.06123| ≤ 0.21.
  It used the first 4,480 candidates in SHA-256 order of
  `raidh-pilot-v3-` followed by the decimal EDR3 ID, omitted earlier panels
  and required the same ID and a position match within 0.3 arcsec after
  correcting DR4 positions for 1.5 years of proper motion. The supplied
  manifest fixes the final set. This colour window and the requirement
  of unchanged IDs limit generalisation. These candidates lack uniform
  spectroscopic confirmation.
* Keep nine finite magnitudes and increasing times spanning 38–40 s, with
  finite positive fluxes and flux uncertainties. Ignore the Sky Mapper entry
  in both flag arrays. Require all nine AF `phot_ccd_proc_flags` to be zero
  and reject mask 64 in any AF entry of the first `ccd_proc_flags` block.
* Interpolate the additional ESA flux error at each measured G magnitude,
  clamp at the table edges and add in quadrature. For each group of n readings
  use the unweighted mean flux and variance of the mean Σσᵢ²/n². The score z
  is the late minus early mean flux divided by the square root of the sum
  of the two mean variances. This ignores correlations between detectors.
  Use the late minus early median magnitude for ΔG. Positive ΔG denotes fading.
* Compare AF1–3 with AF7–9. Require |z| > 3 and |ΔG| ≥ 0.10 mag in the full
  comparison and after every single endpoint deletion. Both statistics must
  each retain their initial sign. Mixed partitions anchor AF1 in the first
  group and enumerate the other two members in increasing detector order.
  Their signs have no chronological interpretation.
* The two extra cuts require |ΔG| ≥ 0.20 mag in the full comparison and a
  minimum |z| > 4 across the full comparison and all deletions, respectively.
  All results first require the base rule. The `safe` flag in the manifest
  requires DR4 RUWE < 1.4, IPD multiple peaks ≤ 5% and
  `unreliable_g_photometry=false`. The routine subset also requires the
  first AF processing flag to be 0 or 8192 and AF2–9 flags to be zero.
  Reapply the ten-visit minimum to this subset.

## Sources and credit

[Gaia DR4 detector data model](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry_ccd.html)
· [Photometric error coefficients](https://www.cosmos.esa.int/web/gaia/dr4-coefficients-for-photometric-error-renormalization)
· [Gaia short-timescale processing](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_sts/ssec_cu7var_sts_processing.html)

Data from ESA's Gaia mission, processed by DPAC, and CDS VizieR. The Gaia DR4
photometric error coefficients were prepared by Saad Ahmed and Dafydd Wyn Evans
for ESA/Gaia/DPAC/CU5. See Evans et al., [Gaia Data Release 4, Photometric
calibrations and catalogue](https://www.cosmos.esa.int/web/gaia/dr4-papers).
The repository license covers the code. [Gaia data terms](https://www.cosmos.esa.int/web/gaia-users/license)
apply to the survey data. AI-assisted code and analysis for Raidh Shaaz Waleed's
Astro-Hunter project. Independent scientific review is welcome.
