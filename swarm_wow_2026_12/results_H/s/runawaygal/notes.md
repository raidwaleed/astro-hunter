07:59 raw spectra, cutouts, PSFs fetched; evidence_images.jpg made (lead1 residual shows edge-on disc/bar-like structure in Tractor residuals + big envelope). Paused for lens topic.
08:16 z reproduced .02112/.04492/.04748; Ha abs 1.41/1.74/1.57, Mgb 3.22/4.16/4.56, Dn4000 1.69/1.83/1.93. NED z .034084 for lead 1 loses 9700 in chi2.
sizes own PSF fit: L1 .48-.55 kpc (2-comp: inner .48"+outer 2.7", chi 5.8->1.8), L2 .51-.68, L3 .40-.58; Mr -19.35,-19.40,-19.38
08:21 isolation own calc: nearest any 1.46/2.66/1.75 Mpc (1000 km/s; at 1500 km/s lead 1 has one at 0.69), Mr<-20.5 3.93/2.66/2.49. Ordinary galaxies same Mr,z as isolated: 0.9%/0.6%(2.1% locally)/2.1%(6% locally)
# runawaygal: skeptic report
Reproduced from the raw DESI spectra and Legacy images (own code):
| | L1 252.2131+16.9378 | L2 73.2378-9.9821 | L3 36.9529+29.8225 |
|z|.02112|.04492|.04748|
|Ha abs A|1.41+-.12|1.74+-.09|1.57+-.20|
|Mgb A|3.22+-.23|4.16+-.17|4.56+-.39|
|Dn4000|1.69|1.83|1.93|
|Mr|-19.35|-19.40|-19.38|
|r_e kpc, all bands and models|.48-.55|.51-.68|.40-.58|
|nearest, 1000 km/s, Mpc|1.46|2.66 in my tables; NED one 1.25 (z .0449)|1.75|
|nearest Mr<-20.5, Mpc|3.93|2.66|2.49|
|ordinary galaxies (same Mr, z) with neighbour this far or farther|0.9%|0.6% (2.1% locally), at 2.66 Mpc|2.1% (6.2% locally)|
Redshifts, old passive spectra and small sizes all hold. No emission, no post-starburst (HdA -1.2 to -1.7). NED's .034084 for L1 is wrong (fit gain 782 against 10468).
Velocity dispersion: NOT measured by me (template resolution too low). FastSpecFit VAC: L2 139, L3 177 km/s, L1 not fitted (default 250).
L1: WEAKENED. One Sersic fails (chi2/n 5.8); two give 1.8: a flattened .48" core (q .37) in a 2.7" = 1.15 kpc envelope (q .78), and the image shows it. That is a small S0 or disc galaxy with a dense centre, not a clearly stripped core. At 1500 km/s it has a DESI neighbour at .69 Mpc and a clump of 5 entries at .9-1.1 Mpc (dv about +1200), so isolation depends on the velocity cut. Two 2MASX galaxies at 1.1 and 1.4 Mpc have no redshift I could find (NED failed), MK about -22.35 if at the same distance.
L2: WEAKENED. Clean compact old galaxy (one Sersic, chi2/n .8, no tidal feature). Coverage only 3.6 galaxies/deg2, and a 2MASX galaxy of MK -23.25 at the SAME redshift (.0449) lies 1.25 Mpc away: a possible former host. Isolation is not extreme.
L3: WEAKENED. Clean compact old galaxy, barely resolved (r_e .4-.6" with 1" seeing). Best covered field (30/deg2), but 2-6% of ordinary galaxies are as isolated. NED and 2MASX host search failed.
"Runaway": NOT supported for any. No velocity, tidal or host evidence; hunter's own normal-size red control is 3% isolated against 5%.
Survives: three old, compact (r_e about .5 kpc), relatively isolated galaxies at Mr -19.4, unconfirmed candidates.
Prior claims: closest CZ15 object is 6 deg away. arXiv 2607.21818 (701 compact galaxies) covers RA 130-230, Dec 0-60, so all three lie OUTSIDE its field. 2601.02579 is about polar structures: irrelevant. Not checked: AIMSS, Janz, Kim 2020, Chen 2022, Grebol-Tomas tables, Zenodo, GitHub.
Images: evidence_images.jpg (Legacy, residuals, PS1, deep stretch, wide)
