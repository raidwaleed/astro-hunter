# dwd notes
- Astrometric WD orbits already mined (2612.22381, 2612.36286, 2612.39784, slopdealer GitHub). So: (a) short-P photometric WDs, (b) spec-vs-phot mass overluminous massive pairs.
- dwd_sp.py: Kepler+19 SDSS DR14 DA fits x GF21 Gaia: dM = M_G(obs)-M_G(spec Teff,logg). 95/663 massive (>0.72) DAs with dM<-0.4, vs 47 with dM>+0.4 (null). Many magnetic/ZZ-Teff-ambiguous. CLEAN near -0.75: J1700+4224, J1142+2201, J1608+0745 (S/N>45). Need spectra (Zeeman? split cores? RV by exposure).
- SDSS spectra (sp/, sp1.png): cores sharp, no Zeeman splitting, no significant RV change over 1-2 h (J1700: 28->-19 km/s trend, chi2 7/8, not significant). Candidate = twin ~0.9+0.9 Msun (total ~1.7-1.8) for J1700+4224 (DR3 1354920727141456896), J1142+2201 (3979823800073408512), J1608+0745 (4451300502100567040).
- gaia log10 on raw parallax makes queries fail: use log10(abs(plx)+1e-4)
