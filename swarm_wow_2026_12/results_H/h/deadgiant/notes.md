# deadgiant notes. Start 07:24 UTC
Plan: FastSpecFit VAC (VDISP, LOGMSTAR, DN4000) + LS sizes -> relic candidates.
- Data Lab desi_dr1.stellar_mass_emline works (async): has STARLIGHT vd_sl, age_sl, masscor_sl, dn4000, shape_r. q1.py
- Known lists: E-INSPIRE I (2501.16126) 430 SDSS UCMGs z<0.3; E-INSPIRE II (2609.12608) says forthcoming Paper III = DESI DR1 UCMGs (not out). CORN 2608.10163. 2607.21818 compact gals logM<10.5 z<0.05
- 07:33 streaming FastSpecFit v4.0 main-bright METADATA+SPECPHOT (stream.py) with cut z<.32 logM>10.5 fiberflux ratio>0.3; sizes later from cat.json
- known list also: Saulder+2015 1503.05117 J/A+A/578/A134 (76 compact high-sigma SDSS); Bernardi 2008. E-INSPIRE csv in dl/einspire.bin. FSF VDISP agrees with E-INSPIRE sigma for 42 matches
- 07:36 own ppxf (E-MILES, fit.py) reproduces FSF VDISP. Lead objects to check: 39627646941791515 (58.0541,-5.8611 z.114 s360), 39628512490950463 (219.1545,31.3943 z.085 s384), 39633434800296092 (107.8796,64.2351 z.198 pointlike), 39628193216335390 (204.2132,17.0453)
- 07:38 top two brightest (58.05-5.86; 219.15+31.39) are ALREADY in Saulder+2015 -> known; good blind recovery. 107.88+64.23 = secondary nucleus in BCG (image) -> rejected.
- best unlisted so far: 39628193216335390 (204.2132,17.0453), 39633143694627323 (110.3046,43.8193), 39633384086964395 (188.2276,59.6605). many.py = independent ppxf + null (30 normal-sigma galaxies)
- many.csv: 47/50 cands own sigma>300. LEADS A 39628193216335390 sig 383+-27 (FSF 360+-18) rc 1.00 kpc z.166; C 39633384086964395 188.2276 59.6605 sig 378+-20 (356+-16) rc 1.11 z.195; B 39633143694627323 343+-24 (364+-31) rc 1.08 z.199. sizes stable LS dr9/10/11. Smaller than any E-INSPIRE obj with sigma>320 (min 1.39 kpc). Images clean in LS+SDSS/PS1.
- 07:42 cand.pq: 1376 sized; only 3 have sigma>330 & rc<1.2 (A,B,C), 0 known; null 0/30; templates/wavelength ranges stable (rob.py). Blind recovery 21 known.
- 07:43 part 2: streaming main-dark for PSB z .45-1.1 -> MgII outflow
- two.py: superposition test: A improves dchi2 13 (3 dof) with two comps separated ~420 km/s (hint: rotation or blend); C dchi2 5, B none -> C first
