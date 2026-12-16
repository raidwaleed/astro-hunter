# WDJ030929.20−690428.13 · An unconfirmed within-visit measurement

**[Raidh Shaaz Waleed](https://orcid.org/0009-0003-8360-7835)** · Astro-Hunter · 16 December 2026  
Public observing note for independent review · Version 1.0 · No peer review

**One Gaia visit shows an apparent fade that depends on how the light is
measured.** The central samples of the two detector groups are 29.16 seconds
apart. That number measures the sampling interval. The duration, recurrence
and physical origin of the change remain unknown.

| Quantity | Value |
|---|---|
| Gaia DR4 source | `4646377710523903104` |
| Transit | `99106387539977112` |
| Mean G | 18.753 mag |
| AF1–9 span | 38.873 s |
| AF2 to AF8 interval | 29.1607 s |
| Median G of AF1–3 | 18.589785 mag |
| Median G of AF7–9 | 18.817217 mag |
| Late minus early | +0.227432 mag, equivalent to about 19% less flux |
| Smallest gap after deleting any one endpoint | +0.1786745 mag |
| Minimum absolute flux score, including omissions | 4.666 |

The selected transit is the only hit in 47 eligible visits out of 87 archived
rows. The published [VSX entry, object 2869267](https://www.aavso.org/vsx/index.php?view=detail.top&oid=2869267)
lists 0.0615039 days, about 88.57 minutes. The question here is whether
the within-visit contrast can be distinguished from an instrumental effect.
There is no claim of a new period, a confirmed eclipse, a companion, an
accretion mechanism or a connection to an infrared excess.

## Why the measurement is uncertain

Six of seven nearby field stars passed the field check during this transit.
They crossed the same detector row within 11 seconds of the target. Their
median shift was +0.022831 mag. Subtracting that leaves +0.204601 mag.
Omitting one field star at a time gives +0.185535 to +0.223667 mag.
**All six are redder** than the target. A common shift across those stars
cannot account for the entire contrast, but colour effects, source centring,
background subtraction and other detector systematics remain plausible.

Across the target's 47 eligible visits, 39 had at least three usable field
comparisons in the same field of view and row within 120 seconds. The table
ranks the field-corrected contrast in descending order of fading. Eight
visits lacked enough controls.

| Measurement | Change after field subtraction | Fade rank among 39 |
|---|---:|---:|
| Calibrated Gaia G, AF1–3 versus AF7–9 | +0.205 mag | 1 |
| Calibrated Gaia G, AF2–3 versus AF8–9 | +0.227 mag | 1 |
| Image aperture, 4 central samples | +0.122 mag | 8 |
| Image aperture, 6 central samples | +0.112 mag | 9 |
| Image aperture, 8 central samples | +0.147 mag | 3 |

The four-detector measurements compare the mean magnitudes of AF2–3 with
AF8–9. Each image aperture uses the same exposures, subtracts a local
background estimated from the outer two samples on each side, and removes
a per-detector reference from other usable visits of the star. Light from
the star can enter those outer samples. The apertures lack Gaia's full
calibration. These checks test sensitivity to the extraction and do not
provide an independent observation.

The target was selected before this comparison. The [reference sample](../README.md)
uses a colour window centred on the target's DR4 colour, −0.061. Its own EDR3
colour, +0.179, lies outside that initial EDR3 window. The extra cuts were
combined retrospectively. The zero fades in one restricted comparison set
cannot give a probability for this event. The [matched pilot](../pilot/README.md)
uses different stars in a different colour range. The flux score assumes
uncorrelated detector errors. It is a screening statistic with no calibrated
false-alarm interpretation.

## Check the numbers

The [detector row](transit.csv) contains the Gaia AF measurements and flags.
[Field controls](field.csv), [target visit comparisons](visits.csv) and
[extraction summaries](extractions.csv) retain the sensitivity checks.
The image-aperture values here are derived results. The supplied check
recomputes the contrasts and ranks from those results. A fresh image
reduction would require the original epoch images.

From the [parent directory](../), run the first command offline. For the
second, obtain the [ESA calibration file](../README.md#run-the-checks). To
check the visit count as well, supply the Gaia DR4 EPOCH_PHOTOMETRY_CCD
Gaia-model CSV ZIP for this source alone.

```sh
python3 target/check.py
python3 target/check.py --noise AdditionalErrorsGccd.csv
python3 target/check.py --noise AdditionalErrorsGccd.csv --archive target.zip
```

**An independent test** would seek a repeat in two simultaneous optical
bands with stable comparison stars and accurate timing on at least two
nights. A trial exposure would determine whether 5–10 s sampling at this
brightness provides adequate precision. No such confirmation is reported here.

**Suggested citation**  
Waleed, Raidh Shaaz (2026). *WDJ030929.20−690428.13. An unconfirmed
within-visit measurement*. Astro-Hunter, version 1.0. Use the commit-specific
URL of this directory. [Record and file verification](../pilot/RECORD.md).

AI tools assisted with the analysis, checks, interpretation and writing.
Data from [ESA/Gaia/DPAC](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry_ccd.html)
and [AAVSO VSX via CDS VizieR](https://vizier.cds.unistra.fr/viz-bin/VizieR?-source=B/vsx/vsx).
The [additional G-CCD error terms](https://www.cosmos.esa.int/web/gaia/dr4-coefficients-for-photometric-error-renormalization)
were prepared by Saad Ahmed and Dafydd Wyn Evans for ESA/Gaia/DPAC/CU5.
[Gaia data terms](https://www.cosmos.esa.int/web/gaia-users/license).
