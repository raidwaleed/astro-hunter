# relic: skeptic report (LoTSS DR3 cutouts, RACS, NVSS, TGSS and XMM re-fetched; own code phot2.py, p200.py, null.py, xray.py, img.py)
All fluxes below at 144 MHz from the 20" map with my masks; errors from random apertures + 10%.

1. PSZ2 G084.62-15.86 (z .3673): SURVIVES as one N relic candidate; the pair is WEAKENED but plausible; no halo claimed.
 N 23.7+-2.7 mJy, 930 kpc from centre, PA 9, 720 kpc long, 87 deg from radial. S 8.5+-1.1 mJy, 1063 kpc, PA 181, 410 kpc.
 The 6" map gives 35 mJy for N (uncleaned flux): real flux uncertainty is ~40%, larger than quoted.
 Spectrum: NVSS .39+-.61 => alpha < -1.18 (2 sigma); RACS-low < -1.14; RACS-mid shows a 4 sigma excess 2.0+-.5 mJy => alpha ~ -1.1.
 XMM: elongation N-S confirmed, PA 174-8 deg for apertures 1.5-2.5'; axis ratio .34-.60 (point sources in), .61-.69 (masked). Hunter's .32 is not robust.
 The central radio source is far brighter; no ring/spoke artefact seen at N or S. No obvious optical host in Pan-STARRS (shallow, b=-16, crowded).
2. PSZ2 G200.82+27.42 (z .382): SURVIVES as two diffuse arcs; relic nature likely, pair geometry WEAKENED (arcs 130 deg apart).
 N 33.4+-3.5 mJy (tailed galaxy masked), 990 kpc, sharp outer rim; but it touches the tailed galaxy, which may feed or explain it.
 SW 20.3+-2.2 mJy, not 30: hunter included a compact source with an optical galaxy, lying between the arc's two halves. A wide bent radio galaxy with that host is not excluded.
 Limits: N < -1.07 (RACS-low), < -1.28 (RACS-mid); SW < -.94, < -1.43. NVSS blended, unusable.
3. PSZ2 G205.48+18.70 (z .423): NW relic WEAKENED; halo WEAKENED (4.5+-.7 mJy around the BCG, could be old AGN plasma).
 NW 12.9+-1.5 mJy, 1311 kpc, 800 kpc long, 86 deg from radial; NVSS => alpha < -1.15.
 The 6" map shows a filled bar with ridges in both halves: a dead double radio galaxy fits too; many faint red galaxies lie inside, none with a radio core.
Null: 64 random 1 deg2 DR3 fields. N(084)-like blobs 0.125/deg2, 205-like .23, S(084)-like .48. Per cluster annulus (.7-1.3 R500) and tangential: 6e-4, 1.1e-3, 2.2e-3.
 For 2550 clusters scanned: ~1.4 and ~2.7 chance single "relics" of type 084N and 205. So a lone source (lead 3) is expected by chance; opposite pairs aligned with the X-ray axis (lead 1) are not (approximate: assumes a uniform 3.6' R500; not all scanned clusters are that large).
Earlier claims: none in Botteon+22 PDF table, not in Stuardi+26 curated 357 (leads 2 and 3 have network scores .05 and .02, i.e. classed non-diffuse; lead 1 not scored), none by name on the arXiv API or web.
Failed: VizieR (Botteon, Jones, Hoang positional match), NED cones at leads 2 and 3, VLASS, RACS-high, Legacy catalogue photo-z, CHEX-MATE/Zenodo/GitHub not opened individually. arXiv API searches abstracts, not full text.
P(real relic): N 084 .8, pair .55; 200 .7; 205 .55. P(unreported) ~.8 each.
Images: view_084.jpg, xmm_084.jpg, view_200.jpg (view_205.jpg extra).
