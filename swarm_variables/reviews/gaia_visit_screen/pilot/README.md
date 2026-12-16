# A matched pilot of brightness changes within Gaia DR4 visits

**[Raidh Shaaz Waleed](https://orcid.org/0009-0003-8360-7835)** · Astro-Hunter · 16 December 2026  
Public research record, version 1.0 · Exploratory analysis · No peer review

**Neither group showed a qualifying brightness change.** Of 50 candidate–field
pairs selected before retrieving their detector measurements, 47 met the
ten-visit minimum. Each group contributed 982 matched visits. With zero
discordant pairs, the exact paired test cannot distinguish the groups. These
data leave open whether the populations have different rates.

## Question and design

When Gaia observes a white-dwarf candidate and a nearby field star on the same
scan, which is more likely to show a large change within one visit?

The [protocol](../PROTOCOL.md) and [screen](../screen.py) specify the rules.
The earlier [reference sample](../reference.csv) contained 4,293 candidates.
This pilot used new detector series in a disjoint colour interval. The two
samples share the Gaia instrument and processing. The pilot does not test
whether an individual object in another sample faded.

The seed list included 320 candidates from the
[Gentile Fusillo et al. catalogue](https://doi.org/10.26093/cds/vizier.75083877).
At the time of selection, the available catalogue batches supplied 160
cross-release matches. Three failed quality or distance criteria and 107 had
no usable field match in the available snapshot. Incomplete archive coverage
limited this pilot. Later catalogue returns did not change the 50 pairs.
A local checksum manifest fixed the selection before new per-CCD retrieval.
This was an internal workflow record, with no external preregistration.

## Results

| Check | Eligible pairs | Matched visits per group | Candidates flagged | Field stars flagged |
|---|---:|---:|---:|---:|
| Same scan, primary | 47 | 982 | 0 | 0 |
| Same detector row | 27 | 459 | 0 | 0 |
| Both extra thresholds | 47 | 982 | 0 | 0 |

The archive returned 8,245 rows for 100 distinct stars. Of these, 4,189
passed the routine visit checks before pairing. The median time offset between
the two stars in a primary visit pair was 2.85 s. Each star counted at most
once in the primary test. The same-row and stricter analyses reuse the data.
Two implementations agreed on eligible measurements, matched transit IDs and
trigger counts. That agreement checks arithmetic. It provides no additional
sky observations.

## What limits the comparison

For the 50 original pairs the median absolute differences were 0.045 mag in G
and 0.048 mag in BP−RP. The two groups had median proper motions of 96.6 and
6.3 milliarcseconds per year. This difference may affect how often the stars
overlap background sources over the survey.

An exploratory check considered every otherwise eligible field option in the
50 selected sky cells. Only **4 of 177** options had total proper motion between
half and twice that of the corresponding candidate. All four occurred in **one
cell**. The diagnostic did not change the matches or endpoint. The result
applies to these cells and this field-star definition. A larger comparison
should establish whether it can match motion and crowding while retaining
enough common scans.

## Reproduce and cite

[Selected pairs](pairs.csv) · [Results by pair](by_pair.csv) · [Counts](results.json) ·
[Catalogue balance](balance.csv) · [Motion check](overlap.csv)

Use Python 3.10 or later from the [parent directory](../). Verify the data
download completed before analysis. DataLink requests can be slow.

```sh
python3 -B -m unittest -v
python3 retrieve.py pilot/pairs.csv pair_epochs --paired --download
python3 paired.py AdditionalErrorsGccd.csv pilot/pairs.csv pair_epochs/*.zip
```

The [calibration instructions](../README.md#run-the-checks) specify the ESA
file and checksum. Compare the three output sections to [results.json](results.json).
The independent audit additionally records the median lag, total rows and
catalogue differences. In [by_pair.csv](by_pair.csv) filter to `eligible=1`
before interpreting counts. The project keeps the original selection snapshot
and raw detector files separately.

**Suggested citation**  
Waleed, Raidh Shaaz (2026). *A matched pilot of brightness changes within Gaia
DR4 visits*. Astro-Hunter, version 1.0, public research record.
Cite the commit-specific URL for this directory. The earlier project DOI
identifies a different software version.

[Original methods commit](https://github.com/raidwaleed/astro-hunter/commit/7e454aedc3eefa09a314b284d3ace217d27e4d99) ·
[Record and verification instructions](RECORD.md)

AI tools assisted with the design, code, calculations, interpretation and
writing. Scientific review is pending. Data from ESA/Gaia/DPAC, with the
photometric error coefficients prepared by Saad Ahmed and Dafydd Wyn Evans
for CU5, and CDS VizieR.
[Gaia detector fields](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry_ccd.html)
· [Astrometric fields](https://gaia.aip.de/metadata/gaiadr4/gaia_source/)
· [Gaia data terms](https://www.cosmos.esa.int/web/gaia-users/license)
