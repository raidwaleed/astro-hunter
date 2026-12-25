# interstellar hunter notes
- 07:29 UTC: own integrator (integ.c, lib.py; DOP853, Sun(+Mercury)+7 planet barycentres from Horizons J2000 state integrated with rebound IAS15, 1PN Sun, JPL A1/A2/A3/DT). Back to 250 au, barycentric 1/a. survey.py: 100 covariance clones each.
- Controls OK: 1I vinf 26.37, 2I 32.26, 3I 57.93 km/s; C/1980 E1 orig +27e-6 (bound).
- C/2026 W1 and X2 (e=1.008,1.006; 6 sigma "open") are fragments of periodic comet 1739 K1 (BAA page) -> short-arc JPL sigmas are not trustworthy for faint active small-q comets.
- CODE catalogue original orbits scraped (pad2.astro.amu.edu.pl) -> code_orig.csv
- LEAD A: C/1951 G2 = C/1952 C1 (Groeneveld-Palomar), q=3.64 au, 9 obs 1950-52. JPL covariance clones -228+-58, own refit -229+-32, Nakano CBET 5254 (2023) -241+-28 (e-6/au). i.e. published number, open original orbit at large q. testing with pessimistic errors.
- C/2016 J2 (Denneau): JPL gravity-only -16+-5; own refit with A1/A2 chi2 1434->249 and orig +49+-5 (H2O law) / -41+-16 (r^-2 law, worse) => NG artefact.
- LEAD A demoted: with the discoverers' own +-5" for the three 1950 Harvard plates (CBET 5254), a bound original orbit (1/a=0) costs only dchi2=4.5 (2.1 sigma), residuals 4-8" in RA. Unweighted fits (Nakano, JPL) give fake 7 sigma / 4 sigma.
- C/2025 V1 (Borisov): refit -15942+-2770 (10 d arc), NG unconstrained. W1/X2 same signature, and those are periodic.
- full survey done: 877 objects (all JPL orbits with heliocentric (1-e)/q<1.5e-3 and a sigma), 876 with covariance, 100 clones each. 117 nominally open; 41 open in >=97.5% clones; 23 asteroidal. fetch.log: no failures.
  sigma<50e-6 sample: q<1.5: N=138, >3 sigma open 17 (null 0.00); 1.5-3: N=139, 1 (2016 J2; null .00); q>=3: N=356, 2 (1997 BA6 -1.6+-0.4 but CODE gives +5..+31; 2011 J2-B = fragment). => excess only at small q = outgassing.
  MPC CometEls: 227 near-parabolic, 18 nominally open, same set.
- C/2026 P2 (PANSTARRS): Jupiter 0.32 au, future 1/a -2130e-6 => future ejection; checking.
- LEAD B: C/2026 P2 (PANSTARRS), q=2.48 T=2027 Nov. orig 1/a +603+-4 (bound, a~1660 au). Jupiter 0.3188+-0.0001 au ~2029-04-14 -> future 1/a -2119+-3 e-6, 200/200 clones open, vinf 1.37 km/s. NG up to 1e-7 changes nothing. BAA page mentions the 0.3 au pass, not the ejection. Check CBET 5734, MPEC 2026-R102.
- CBET 5734 (Sept 2026, Nakano) already lists C/2026 P2 orig +0.000577 fut -0.002144 +-8e-6 and Jupiter 0.32 au on 2029 Apr 15. So numbers are public; ejection not spelled out there.
- own refit P2 (607 MPC obs): orig +603+-2.
- Radiant pair test, 226 good near-parabolic: pairs <1.5 deg 5 vs null 4.9; <3: 22 vs 20.0; <5: 70 vs 53.8 (p .02); <10: 257 vs 212 (p .003) = known broad anisotropy, no tight pair.
- failed checks: code.cbk.waw.pl (used pad2 mirror), aanda.org 403 (Krolikowska 2001 table), VizieR J/A+A/640/A97 absent, Wikipedia 429 for C/2026 P2. 1772 JPL near-parabolic orbits without sigma (mostly SOHO sungrazers, e=1 assumed) not tested. LSST forum candidate (3 nights, e~10.6) not in JPL/MPC lists.
- Horizons check (independent): P2 1/a_bary 1700 = +602.6, 2150 = -2119.1 (vinf 1.371 km/s); 1951 G2 1700 = -228.5; 2024 L5 2200 = -9101.3 (2.841 km/s). My code gives the same.
- CODE vs mine: q>3, no NG: 176 comets, median diff -0.7, sd 7.0 e-6.
- Rubin forum candidate (e 10.6) = false linkage, author conceded.
FINAL: no new interstellar candidate. Lead 1 = C/2026 P2 future ejection (already public as numbers). C/1951 G2 demoted (2.1 sigma).
