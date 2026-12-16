# Version record · 16 December 2026

Raidh Shaaz Waleed · [ORCID 0009-0003-8360-7835](https://orcid.org/0009-0003-8360-7835)  
Astro-Hunter · Research notes, version 1.0

This record links two distinct analyses to their author, inputs, results and
limitations. The [individual observation](../target/README.md) and the
[matched pilot](README.md) are preliminary. No claim of scientific priority,
peer review or confirmed rapid variability follows from this record.

The [methods commit](https://github.com/raidwaleed/astro-hunter/commit/7e454aedc3eefa09a314b284d3ace217d27e4d99)
preceded these public notes. To cite this version, open either note on GitHub,
press `y` and use the resulting [commit-specific URL](https://docs.github.com/en/repositories/working-with-files/using-files/getting-permanent-links-to-files).
Use the same commit to check the files. The earlier Astro-Hunter software DOI
is separate from these research notes.

## Verify the public files

From the parent directory of this folder, run the following on the exact bytes
from Git, preserving line endings.

```sh
sha256sum -c pilot/SHA256SUMS
python3 -B target/check.py
python3 -B -m unittest -v
```

The manifest covers both reports, the measurement tables, the pilot results,
the code, the comparison sample and this record. A later edit to a file changes
its digest. The public calculation is limited to the data and steps described
in each note.

## Fingerprints for two retained archives

The following SHA-256 digests commit to the exact ZIP bytes retained by the
project. They permit comparison with a copy if later shared. Recompressing a
ZIP can change its digest even if the extracted files stay the same.

| Archive | Bytes | SHA-256 |
|---|---:|---|
| Gaia-WDJ030929-replication.zip | 139558737 | `2f82a58e6c8ce1138ee1ea468eeea181b825efb3eab6d4df4b58e93207396e92` |
| Gaia-paired-audit.zip | 3191027 | `60d2f247ac658071d8978e78c620f8c6bd02524d6b06948bfc242003b1e504ef` |

The fingerprints document the retained versions. The archive contents remain
private. Public data rights and attributions are described in the two notes.
The project used AI assistance in planning, analysis, code and writing.
