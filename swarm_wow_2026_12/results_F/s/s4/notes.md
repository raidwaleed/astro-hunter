# s4 skeptic notes
- Zenodo 25558495 file c012_candidates_master.csv: J2022 LS P=0.00615138297 d (8.85799 min), log10FAP -308, bucket FALSE_POSITIVE (GAIA_NEIGHBOR_BLEND_2P5ARC).
- J0353: in top list (274) as CANDIDATE_SHALLOW_TRANSIT_OR_ECLIPSER, BLS 29.7365 min, LS 27.999 min (1/d,2/d aliases of 29.133). VSX auto entry type WD.
- J1620: master list FALSE_POSITIVE SINGLE_BAND_LS_GLITCH; BLS 24.40585 min (right), LS 23.2229 (3/d alias).
- 08:08 Own fits: J2022 ZTF 8.8579918(3), Gaia-only blind peak same f (dchi2 61 vs shuffle max 35.3/150), joint 8.85799183(31); coherent phases 2014-2025; amps g .092(4) r .047(2) i .027(6) G .056(6); no f/2, no 2f.
- J0353 joint 29.133238(8); strong f/2 power in all bands (true cycle likely 58.2665); Gaia-only peak at noise level (34.8 vs shuffle max 36.4) but coincides with ZTF f. SDSS: featureless blue + possible narrow Ha emission.
- J1620 Gaia blind 24.40588 dchi2 56. Spectrum DA with sharp cores: check Zeeman.
- ZTF HMJD confirmed already heliocentric (chi2 1007 vs 1969).
- TO CHECK: ZVAR arXiv 2611.16166, SCoPe zenodo 20057104, github hits
- J2022 ALREADY NAMED: github macrogrants/skydex findings/ztf-dr24-hats-30m-compact-stars-survey.md tier1 'Ultra-rapid 8.86 min coherent magnetic rotating WD or LISA double WD'. ZVAR needs login=failed check.
- J0353: f/2 extra power 430 (10 dof) in all bands -> true cycle 58.26648 min, unequal halves. f/2 amps rise to red (g .057, r .085, RP .12). Weak Ha emission EW 0.64+-0.17 A (maybe nebular).
- J1620: fundamental only; no f/2. ZTF 24.4058770(36), Gaia blind.
- skydex entries dated 2026-12-22
- J0353: SCoPe (Zenodo 20057104, field_507.parquet, _id 10507221004897) period 0.0404628442 d = 58.26650 min -> period already listed. TESS FFI sectors 70,71,42,43,44 all show 24.71/d (and 49.43) at target pixel.
- J1620 SDSS: no Zeeman split seen, Ha core width -> B < ~0.5 MG
- DR4 vari_short_timescale lists J0353 f=49.42807 /d. J2022, J1620 not in it.
- SCoPe J1620: P=0.03389707 d =48.8118 min (2x24.4059) in g and r.
- skydex findings/cool-fast-cycles.md names J1620+1256
- J0353 = WD 0350+098 = 1RXS J035315.5+095700 (X-ray!), MWDD magnetic flag yes
- J1620 ALREADY_KNOWN: skydex says period public in Lin et al. 2026; checking
- DECISIVE: Lin, Ren et al. arXiv:2608.19493 (19 Aug 2026), 147 candidates: J1620 own section 4.5.4 (Pref 24.4059, Porb 48.81), J0353 29.133232 min, J2320 34.055676 min, all in tables with rotation-vs-ellipsoidal test. J2022 absent from it.
VERDICTS: all three already_known (signals real). J2022: skydex GitHub 22 Dec 2026 + Zenodo 25558495 row.
Failed: ZVAR (login), MAST 20s/120s search (timeout), SCoPe field 729 not read (549 MB), TESS J2022 FFI no signal (weak constraint)
