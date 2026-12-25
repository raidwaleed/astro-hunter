# s3 notes, start 07:53 UTC
ids refetched; L1 LS DR10 viewer catalogue: nothing within 2.3 arcsec (13 sources around, depth r~26.4); L2 PSF r=26.23 at 0.28 arcsec. template MJD 60874-61024 empty for L1
KEY: Euclid DR1 deep survey (ESA TAP dr1.mer_catalogue_deep_survey) object -609537570499176492 0.15 arcsec from L1, VIS 27.28 (13 sigma), H 26.6: hunter 'hostless' wrong. L2: Euclid wide -602725809481688363 VIS 26.5, point_like_prob 2e-7
L1 astrometry: July E +0.204+-0.050 after per-visit correction (63 control objs), but controls snr<15 same visits have robust sd 0.146 and 18.5% >0.2 => not significant; late E -0.003+-0.013. Batch 2 (irtransient) requested by coordinator: PGC 2447040, PGC 2455498, PGC 31715
L4: Fink ZTF resolver: ZTF24abdiwiy = AT 2024qjn, TNS discovery 2024-07-26, no type, no z
Batch 2 (08:06): NEOWISE re-reduced (neo.py, lc2.py): P2447040 peak MJD 59555 W1 11.957 W2 11.463 vs quiet ~12.34/12.20; P2455498 12.345/11.710 -> 13.60/13.47; P31715 11.782/10.828 -> 12.89/12.55 still slowly fading. All match hunter. SDSS spectra: P2447040 Sy2/LINER narrow only; P2455498 Ha broad blue wing (3 epochs 2000-01, no [OIII]); P31715 narrow Sy2/composite. No ID/coord hit in local paper texts. PS1: no optical flare seen >~0.1-0.2 mag (coarse).
P2447040: AllWISE 2010 already 12.15/11.81 and 12.10/11.77 (hunter missed): recurrent AGN. P2455498 2010 quiet 13.54/13.33; host listed in arXiv 2609.02179 as low-mass BLAGN. P31715 rise under way Dec 2010 (W2 12.99->12.71).
FINAL 08:14
L1 weakened: real source, NOT hostless (Euclid VIS 27.0-27.3 at 0.15"), no TNS (reverse resolver with working control), 0.2" offset not significant; gap 61236-61343 so flatness unproven; quasar unlikely. SN IIP at z~0.2 or luminous z~0.4-1.
L2 weakened: Euclid extended host VIS 26.5 at 0.24" (not a star); no TNS; r fades 23.43->24.0, i flat.
L3 already_known: AT 2026akxl, no type, no z.
L4 already_known: AT 2024qjn (ATLAS24luy, Gaia24ccd), no type; no host z; DESI DR1 for this position timed out / pool error, NED row for red galaxy has no z.
IR1 PGC 2447040 refuted as one-off: 2010 W2 11.81/11.77 vs quiet 12.20; DESI MJD 59655 (near IR peak) no broad/coronal line.
IR2 PGC 2455498 survives: known low-mass BLAGN (arXiv 2609.02179, logM 5.36); flare unlisted in lists checked. No DESI DR1 spectrum. Gaia/PS1 no optical echo (coarse).
IR3 PGC 31715 weakened: known Sy2 (VCV), smooth decade-long fade, rising already Dec 2010; DESI MJD 59552 no new lines.
Lists checked: MIRONG, Flaires tables; Wang26, Masterson24, 2609.01421, 2612.10806, 2012.06806 text only. NOT checked: Wang22 table (catalogue id wrong), Dodd23, Dai20, Assef18 var, CRTS, ASAS-SN, SNAD, eROSITA.
