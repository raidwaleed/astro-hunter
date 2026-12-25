# streak notes
- Data: Euclid DR1 MER wide survey HATS parquet on public S3 (nasa-irsa-euclid-dr1/contributed/dr1/hats/reformatted_catalogs/mer_catalogue_wide_survey, 768 files, 756 GB, read only needed columns); VIS mosaics on S3 dr1/MER/<tile>/VIS.
- Known: RBH-1 (2302.04888, 2512.04166; edge-on rebuttals 2304.12344, 2406.00102, 2602.10682). No Euclid streak search found on arXiv API (search done).
- 06:0x pull.py reading 768 files (random order) -> sel/; ~92% of long thin NIR-detected sources are diffraction spikes of bright stars. De-spike: neighbour with same PA within 120", then image test that line ENDS.
- 06:1x FULL: 888,152,165 MER wide rows scanned; 4.59M e>.7,A>0.6"; 306,635 long thin NIR-detected; 9,507 left after de-spiking (g.pkl). metr.py measures flatness/tips on VIS cutouts -> M*.pkl. Novelty: 2612.25535 "Anomalus" is a DR1 anomaly search to check.
