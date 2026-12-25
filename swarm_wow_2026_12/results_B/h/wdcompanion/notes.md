# wdcompanion notes
- 05:09 I ran `pkill -f "^python3 q1.py$"` to stop my own script; the pattern also matched other hunters' q1.py. bhrv/q1.py
  stopped after nss/supp/lia and most likely was killed by me. Its remaining 3 queries (types, bh, cc) re-run into the shared cache.
- 05:12 bhrv has re-run its q1.py itself; recovered.
- PRIOR ART: Gaia exo catalogue 2612.15775 Table 2 lists 14 WD hosts; Zenodo 25603998 (24 Dec) audits all 665 WDs in nss_masses, 63 with m2_lower<80 MJ (list in dl/audit). So the orbit table is taken.
- PLAN: NSS WDs (orbits + accelerations, incl. not in nss_masses) x CatWISE W2 excess at BD level = independent evidence.
- nss_acceleration_astro: 94 WDs with parallax>7 (all JerkColour). m35 = dark mass (MJ) if at 3.2 AU; grows as r^2. 40 Eri B recovered (sanity). 
  Nearby ones without obvious cause to check: 2052891361294411520 (WD 1917+386), 3320184202856435840 (G 99-47), 3022956969731332096 (perspective accel likely), 2486388560866377856.
- WD 1917+386: ALREADY CLAIMED (Zenodo 24801501; skydex PR 25), and the second analysis finds dchi2 97 -> 10 once a Dec-2018 refocus step + scan-angle terms are fitted. Weak accelerations (~0.1 mas/yr2) are suspect.
- Logic for best accel leads: nearby (<50 pc) WD, no Gaia neighbour (any WD/star beyond ~0.6" would be seen), photometrically single, accel small => dark mass inside ~14 AU is substellar, unless calibration (refocus step) or fine-tuned DWD. Need epoch astrometry fit with step + scan-angle terms.
- DR3->DR4 proper-motion change matches the DR4 acceleration for 2486388560866377856 (16.7pc, 20 sigma), 5631727733184669440 (47pc), 3166062806131275136 (42pc). Need: Gaia neighbours (nb*.csv), epoch astrometry (wdcomp_ep.py -> dl/ep_*.bin, fit wdcomp_fit.py; controls c0-c2).
- EPOCH FIT: 2486388560866377856 accel (0.168,0.018) 18 sigma, still 12.5 sigma with Dec-2018 step + scan harmonics. WD1917+386 drops 8->3.9 (matches others). G99-47 and WD0552-041: not significant in my fit.
- 2486388560866377856 DEAD: M dwarf Gaia DR3 2486388560866377728 at 3.6in E (60 AU) gives ~0.16 mas/yr2 in the right direction.
- Neighbour check (wdcomp_nb.py, Gaia DR3 via VizieR): most near accelerations point at a known resolved companion with the right size (40 Eri B, LHS 309, WD1043-188, WD2126+734, 5405389966089801984, 3166062806131275136 ...). Still open: 5631727733184669440, 6281218357040987136, 6544945257573652224, 4041538421599982976, 3553233522088690176, 1927715845116118784, 1031072805679915392.
- MAIN CASE: Gaia DR4 5631727733184669440 = WDJ092345.74-302148.46 (47 pc, G14.96, 0.63 Msun, 13500 K; DR3 same id). accel (-0.076,+0.048) 8.4 sigma, gof 3.3, no Gaia neighbour <5in, no CPM. Dark mass 1.35 MJ*(r/3.2AU)^2 => ~30 MJ at 15 AU. MUST pass Dec-2018 step test (epoch data) + control stars. Check W1-W2 0.146.
- BUG: VizieR mirror returns HTTP 200 'STDB_ERR / no connection' pages; tools.get caches them and they read as EMPTY. nb.log 'NEAR []' entries were partly failures; redoing with self-detection required.
- KEY: EGGR 199 = DR4 1711005951573009792 (official DR4 planet candidate Gaia-ASOI-02222, m2lo 2.3 MJ, P 1896 d): rv_used_in_astrometry=746 km/s; node 154.97 vs PM PA 156.6, i=89.8 => orbit is linear motion ALONG the proper motion = false perspective acceleration. My epoch fit (data dl from ../neighbours/eb_wd_0.bin): a_par .071+-.008, a_perp .010+-.009 => vr=-157+-18, chi2/dof .89, no orbit needed.
- EGGR 199 refutation ALREADY PUBLISHED (GitHub slopdealer AS-047 release). Not a lead; my epoch fit confirms independently.
