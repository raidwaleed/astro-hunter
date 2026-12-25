# rubinalert notes (started 2026-12-25 07:21 UTC)
Open without login today: Fink LSST API (api.lsst.fink-portal.org), ALeRCE LSST API (api-lsst.alerce.online/object_api), Lasair object web pages; Lasair /api is docs only (API needs token: not used). ANTARES answers (ZTF loci).
TNS checks: Fink resolver and ALeRCE htmx/tns (TNS site itself not queried).
- Fink tags pulled: hostless_candidate 2589 alerts/1633 objects (only 7 seen on >0.8 d; the rest are single-night bright mag~19 = uncatalogued-at-the-time asteroids, sso match was off early 2026); faint_trails 345 alerts/323 obj.
- ALeRCE LSST class SN (stamp_classifier_rubin_beta_20260421, ranking 1, n_det>=6): 4683 objects; Fink object table for all; 1316 last >1 d; sources pulled for those. Null set: ALeRCE class bogus, top 800.
- prior-claims site: startrak.space "Rubin Anomaly Platform" (22,832 objects ranked, public list)
- Key blind spot: ALeRCE stamp classifier labels hostless SNe "asteroid" (SN 2026ctw Ia, SN 2026pec II). Pulled class asteroid, n_det>=4, span>=1 d: 2258 objects; clean multi-night no-Gaia 1221, TNS in alert 220 (27 classified SNe recovered = control); template <150 nJy: 326 (31 TNS).
- Of class SN objects: AT 2026hut = ordinary IIP-like plateau; odd colours all explained by few points/hosts.

## Leads (unconfirmed candidates)
1. diaObject 170587117094174806, 60.95370 -49.91767: hostless, 172 d, i=22.84 flat (-33+-170 nJy/100d), r=23.36, g fading (-302+-114), z=22.67; 31 det, template 0-90 nJy. Slow hostless transient (SLSN / IIn-like / AGN flare?). No TNS via ALeRCE with working control. Position of 3 July points offset ~0.2" E of Nov-Dec ones (straight-line fit -0.52+-0.12"/yr, but late data alone -0.09+-0.32): unexplained, check.
2. AT 2026akxl = 170560739634315315, 336.76740 -14.73139: KNOWN on TNS (Rubin alert stream via Lasair), unclassified. i 21.2 -> 22.2 in 142 d, r-i ~0.05 -> ~0.34, orphan.
3. 170587117029687466, 60.27255 -48.16890: hostless, 176 d, i=23.29 flat, r fading (-412+-104 nJy/100d). Weaker.
Also flat, single band, few points: 170587112763031618, 170591544721014858, 170604729628360730; fading 170591538847416409.
Null: long+faint-template+>=5 nights: 9 of 1221 (2 TNS); same on bogus class (798 obj): 25 positive, none with median reliability>0.5; negative-flux 0. This null is weak (bogus list = top-probability only). Shuffled-band null: not done.
TNS via ALeRCE cone: rate limits and then returns "-" (looks like "none"); the 112 of 115 "-" in ast_tns.pkl are NOT valid. Only the 6 objects in last.py have interleaved good controls. Fink resolver tns returned [] even for a known SN: failed.
Failed: NSC DR2, CatWISE, LS DR10 catalogue for lead 2 (timeouts); LS DR10 catalogue answered empty for lead 1. Not done: Gaia DR4 (only Fink's Gaia DR3 1" match, none), ZTF, startrak.space list by id, Zenodo/GitHub, Lasair pages.

Lasair pages (open, no login), read last:
170587117094174806 | True | AT name: [] | Prediction: ORPHAN The transient is not obviously associated with any catalogued galaxy nor is it coincident with a known stellar source. Difference Image Lightcurve Learn more " data-bs-html="true" data-bs-delay='{"show":0,"hide":3000}'> Access the data from this plot in the LSST Alert Packet Data table below. Learn how to interact with this plot. Context Map Recent Image Stamps target reference difference External Resources A
170587117029687466 | True | AT name: [] | Prediction: Variable Star The transient is synonymous with 10000,84123,1647 ; an r=26.23 mag stellar source found in the DESI catalogue. Its located 0.3" from the stellar source core. Difference Image Lightcurve Learn more " data-bs-html="true" data-bs-delay='{"show":0,"hide":3000}'> Access the data from this plot in the LSST Alert Packet Data table below. Learn how to interact with this plot. Context Map Recent Image Stamps ta
170560739634315315 | False | AT name: ['AT2026akxl'] | Prediction: ORPHAN The transient is not obviously associated with any catalogued galaxy nor is it coincident with a known stellar source. Difference Image Lightcurve Learn more " data-bs-html="true" data-bs-delay='{"show":0,"hide":3000}'> Access the data from this plot in the LSST Alert Packet Data table below. Learn how to interact with this plot. Context Map Recent Image Stamps target reference difference External Resources A
startrak.space object pages for all three: "not found"
