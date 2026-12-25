# x_merger notes (skeptic)
- 07:30 fetched OCVS ident/ell/ecl/remarks/paper + raw I,V for 3 leads + 20 ELL + 20 ECL random controls (sample.csv, seed 77). Code in code/.
- First pass (full 4-harmonic template): within-season periods independently show slope change. BUT ELL-020110 and ECL-268083: all OGLE-III seasons prefer a HALF-CYCLE shifted template (dchi2 15-31, 4-10 per season) relative to OGLE-IV -> unequal minima swapped 2009/2010 -> odd harmonics not stable, contradicts hunter "shape constant". ELL-020666: no swap. Rewriting with even-only template (oc2.py).
- CORRECTION: the "half-cycle swap" above was my misreading of a full-cycle wrap (1.1153-P=-0.199). Odd harmonics h1/h3 are the SAME sign in OGLE-III, OGLE-IV (and V) for ELL-020110 and ECL-268083: full period is right, shape stable.
- Final O-C (oc.py), results lead.txt; controls c0.txt c1.txt; t2.txt colours, DR4 timing, late behaviour. ECL-268083: period change STOPPED ~2019 (late Pdot consistent 0). ELL-020666: decline flattening after 2018 (Pdot -4.5+-4.7e-6). ELL-020110 still -1.8+-0.3e-5 after 2018.
- BIC prefers sinusoid/LTT over cubic for all three.
- t4.py KEY: quadratic + eccentric LTT beats cubic (dBIC -45, -19, -269): third star only ~1.8, 1.1, 2.8 Msun min, P_out 14-18 yr. Kills "needs >=17/5.5/11 Msun" and "accelerating". Steady Pdot -1.2e-5,-1.0e-5,-6e-6 remains.
- Control ECL-138149 (1 of 27 with >=12 seasons) shows same bend. Zenodo 25596448 = other 1.57 d star, check.
- Prior claims: none of 3 in Hajdu 2019 (full VizieR table), Pietrukowicz17/Hong22/Hong24 paper text, Zenodo (name+DR4 id); listed plain in VSX (ELL, ELL, EC). NOT checked: Hong 2022 machine table (404), SIMBAD, GitHub (search returned 0 for everything = unreliable), DR4 lists re-check. Related: Zenodo 25596448 (OGLE-GD-ECL-262255, 1.57 d, -12 s/yr, faster).
- VERDICT: 020110 weakened (steady decline real), 020666 weakened, 268083 refuted as accelerating/precursor (period change real, constant since ~2018).
