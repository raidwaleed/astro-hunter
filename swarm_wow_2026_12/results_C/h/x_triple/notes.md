# x_triple notes
A: DR4 rows refetched -> rows.txt. Neighbour in gaia_source uses origin gaia_source_environment (pm .87,5.94 plx .98+-.26); all_source_astrometry gives .68,5.69, 1.38+-.30. Both 95-param, RUWE 1.05/0.98, blended=0. pairs4.csv = DR4 close-pair control (q2.py)
A field: pm diff .40 (chi2 2.7/2dof) SEA soln or .55 (5.2) AGIS; plx z 2.28 or 1.36. Field median pm (-2,-5.2): pair is a 3-sigma outlier of the field. Unrelated P(star <.94")~.010-.022, pm within 1 mas/yr 6-9e-4 -> ~1e-5. WebSearch: nobody claims triple.
A rel. motion: sep (E,N) mas DR2 896.9,141.8; DR3 898.4,140.0; DR4(AGIS) 898.5,141.8 -> no rel. motion ~<1 mas/yr, against DR3 PMs (predict +7,-7 mas).
B TESS (ls.py): MASTER 82.455 min z 666-1560 in s28,29,68,69,96,104, off in s2,s105 (state change?); 2P and 1.5P absent, P/2 same power. off-target ctl<19. J2017 81.39 min z 75-325 in s13,27,67; gone/weak s94-s105; 2P absent.
A close-pair control (pairs.py, 3 fields, dG<1, G18-20.4): sep .7-1.2" n=626 dpm<.55 5.0% vs shuffled 1.1%; sep 1.7-3" 1.8% vs 1.1%; median dpm unchanged 4.53 vs 4.54 => no general pull, excess = real binaries. .4-.7" corr .2-.3 (some pull/binaries).
B coherent multi-sector P: 82.45424 (MASTER), 81.3865 (alias 81.374/81.399) for J2017.
B Gaia epochs (gep.py): J2017 BLIND best period 81.3865 min, identical to TESS (pow .49, p<.002). MASTER near-TESS peak p<.002 (all), not blind.
B claims: MASTER = VSX type UG (row checked). J2017 not in VSX; eRASS1 source 1eRASS J201711.8-571433 2.6" away, 1.65e-13. MASTER no eRASS row within 30". Zenodo none. heasarc via tools fails (csv unsupported).
A phys: d~610pc, 555 AU, dv 1.2-1.6 km/s vs vesc ~2.
B CORRECTION: MASTER TESS s2 & s105 pixels are ~0 (no real data) -> "off" there is not a state change. X-ray: heasarc votable queries OK: only J2017 eRASS1; MASTER none in eRASS1/2RXS/4XMM/XMMSL/2SXPS.
Must check: 2603.03539 (TESS catalogue of 2544 CVs + candidates; table on VizieR) for MASTER J0137.
2603.03539 (Dag+ 2026, 2544 CVs/candidates, TESS): neither star named in text; the machine table (Durham FITS) = HTTP 404, VizieR id not found -> CHECK FAILED. Polar TESS list J/A+A/703/A166: no row. TICs 631474271, 1989255168.
VERDICTS: A survives (candidate, ~.9 bound/ comoving; unreported ~.75). B MASTER survives (period .97; period unreported ~.65). J2017 survives stronger (Gaia blind = TESS).
