start 07:22
Data: ZTF BTS explorer CSV (966 SNe, peak<17.3, quality+purity cuts), Rochester active list (90 more <17.3), TESScut FFI 21x21 px.
827 had estimated explosion date inside a sector>=27; sector service answered for all; 40 SNe (41 SN-sectors) really in field.
Control: SN2021zny (published TESS SN) rise recovered. Clear rises visible: 2024iey, 2024gev, 2024ywj, 2025ztn, 2026aaxq, 2026afco, 2026afi, 2026afrp (Ib, sharp onset ~2459330+... BTJD 4330).
Simple aperture showed a "shoulder" at BTJD 4331.5 in SN2026afrp (Ib): it is an image-motion dipole of neighbours; template-fit photometry (tf.py: bkg+PSF+pointing gradients) removes it. Smooth rise, onset ~4329.5-4330.5.
Widened selection: 62 SNe / ~67 SN-sectors downloaded. Pre-explosion "outbursts" in aperture curves of 2024advj (IIn), 2026ajdg, 2026alof vanish in template fit.
bump.py: power law + Gaussian bump test, 12 comparison positions forward and time-reversed as null, 12%-of-peak injection.
LEAD: SN2025ztn (IIb). arXiv:2612.38615 adopts explosion MJD 60959.19+-0.14 (ATLAS/ZTF only, no TESS in text). TESS s97 template fit: flux up from ~MJD 60957.6 (power-law t0 BTJD 2457957.6 -> MJD 60957.1). Checking robustness (onset.py).
No bump beyond null in 15 clean rises. 2026afrp dchi2=18 at BTJD 4334.6: 0/12 fwd, 5/12 reversed -> not significant.
SN2025ztn foot demoted: during it the image motion is outside the range seen before (extrapolation), foot changes from +2.4 to -0.8 with the pointing model, difference image shows host dipole, position fit is 1.5 px off the SN. Not established.
SN2026afrp (Ib, IC 2099): unreported TESS s109 rise; arXiv/web search nothing. Onset depends on photometry: BTJD 4327.4-4330.2 (5 variants). ZTF limits r>20.12 at JD 2461329.98, first detection JD 2461331.84. No bump.
Final: NO early bump, breakout or pre-explosion outburst survives. Failed/not done: TNS (403, not tried), ATLAS forced photometry (login), arXiv query for 2022rky and 2025hkm (429), Zenodo/GitHub search not done. All 74 cutouts (63 transients) were looked at as aperture curves; the stricter fits were made for the ones with a clean rise or an apparent precursor.
FINISHED.
