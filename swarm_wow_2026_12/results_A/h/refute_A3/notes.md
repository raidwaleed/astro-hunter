# refute_A3 notes (own re-derivation from raw FITS / TESScut / official PRFs / DR4 epoch photometry)
- TIC 389660193: blind BLS on QLP+SPOC raw FITS: z=12.2 at P=7.20352 h, next unrelated 6.0, flipped max 6.1; depth 467+-34 ppm (default ap), SML 298, LAG 457; odd 482+-49, even 452+-48, half-phase 17+-34. S105 pixels (not in LC search) 247+-73 ppm. PRF fit 5 sectors: target chi2 331 vs 370/395/437/441 for neighbours. DSS 1980/1993: nothing at the 2020 position. Listed by eumemic at 2P, rejected.
- TIC 124604724: already published in Koen 2022 MNRAS 516 2540 table 2 (first row), plus Prsa, Gao, ATLAS, Olmschenk, Petrosky.
- TIC 951582312: dip real (z 9.6 vs flipped 6.5), but suspected faint star EXCLUDED: 5 Gaia transits within 8 min of mid-dip have mean 1.009, needs ~0.5. PRF chi2 269/267/268 for K dwarf / faint / bright star: source unresolved, bright star not excluded.
- 6749: P=3.3555838 h, blind in 5/5 sectors z 8.7-19; Gaia dip phase -0.0126; PRF joint best at 0,0 (256 vs 546 next). DR4 flag NON_VARIABLE.
- 6708: P=2.9066088 h, blind; Gaia LS same P; total eclipse 2-min. DR4 lists it VARIABLE (class WD, prob_ecl 0.61) and gaiadr4.spurious_signal gives freq 8.25703 c/d = the orbital period.
- Down/failed: SIMBAD (CDS, CfA), VSX live site 504, NED reset, TNS, GitHub repos not opened.
- Zenodo: ~83 of 94 records named by the DR4 dip catalogue's OTHER_TEAMS list scanned by id, no hit for the leads (some large files skipped). Cutouts of 389660193 and 951582312 removed for space: re-fetch with code/tcget.sh
