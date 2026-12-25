# ionecho skeptic report (own fetch, own fits; fluxes 1e-17 erg/s/cm2, corrected for Milky Way dust, so ~10% above hunter)
Code: ../fitl.py ../r1.py ../r2.py ../r3.py; logs ../r1.log ../r2.log. Images: img_C.jpg img_D.jpg img_A.jpg spectra.png
1 J1319+0131: AGN-ionised gas SURVIVES; cross-ionised companion NOT PROVEN; faded echo WEAKENED (allowed, not required).
 tip z .1115: OIII 412.5+-3.1 Hb 41.5+-1.3 HeII 12.6+-.9 NeV 28.6+-2.1 NII/Ha .235 HeII/Hb .30+-.02 log O3Hb .997+-.014 sigma 33 km/s, EW Hb 35, 4363/5007 .023, SII ratio 1.44 (low density)
 centre: OIII 224+-5 Hb 49.7+-3.2 HeII 12.1+-2.5 log O3Hb .654+-.029 NeV 1.5 sigma only
 neighbour: OIII 121+-5 Hb 23.8+-4.1 (hunter 3+-3 is wrong: absorption not removed) NII/Ha 1.48 HeII none
 tip is brighter than both other positions -> no leak. NeV + narrow lines exclude starburst and fast shocks.
 photon need: neighbour 32.5 kpc Q 5e55-2.1e56 (Lbol 5e45-4e46) vs 1.3e44 from OIII; own centre 8.3 kpc Q 3.3e54-1.4e55 (Lbol 3e44-2.6e45) vs 2.5e44 from OIII. Ranges = projected vs 45 deg, dust or not; +0.5 dex systematic.
 AllWISE: neighbour W1-W2 .26 W3 11.54; companion W1-W2 .26 W3 11.37: no luminous hidden AGN in either.
2 7C 1805+6653: AGN-ionised cloud SURVIVES; faded REFUTED (hidden, active).
 cloud OIII 144.6+-1.5 Hb 19.4+-1.1 HeII 5.3+-.6 HeII/Hb .27+-.03 NeV 2.4 sigma sigma 120 km/s; nucleus OIII 33+-3 log N2Ha .21
 AllWISE W1-W2 1.01 W3 9.36. NED lists the cloud as DESI J271.2632+66.8889. Oddity: DESI targeting W2 flux 0.8 mag fainter than AllWISE; NEOWISE could not be fetched.
3 J1745+2908: ordinary extended narrow-line region SURVIVES; faded REFUTED. Host is TYPE 1, not Type 2: broad Hb sigma ~2850 km/s, broad flux 7361 vs narrow 1169.
 cloud OIII 122.5+-2.2 log O3Hb 1.08+-.04 HeII 3.9 sigma NeV 2.6 sigma sigma 24 km/s vs host ~200: no leak.
Failed: IRSA (AllWISE via VizieR instead), Legacy cat.json, VizieR cone of all catalogues (claims() returned nothing), X-ray, radio not rechecked. Keel table text not re-read by me.
