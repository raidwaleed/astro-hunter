# meteors notes
GMN yearly 2018-2026 parsed to gmn_YYYY.parquet. Cuts: radiant err<1 deg, eVg/Vg<5%, Qc>=5, 8<Vg<75. 
search.py scales n(1.5deg,4%V,+-1),m(2.5,5%,+-2),b(4,7%,+-5); off windows either side; Li-Ma. Modes real/perm(sol permuted in 20deg blocks per yr)/shift(each yr shifted)/all(labels ignored=control).
scale n real merged S>5: 445, unmatched to MDC (r<7,dV<15%,ds<15) 39, of which >=3yr 32. shift null S>5 unmatched&>=3yr: 3 (S>6: 8 vs 1).
Top unmatched: sol339 scl239 b64 v43; sol198 287 +52 51.5; sol178 308 +51 47.7; sol133 246 -38.6 56.5; sol24 180 -11.5 25 (2026 only)
Leads after detail (2deg/5% core, +-3d): A sol338.5 scl239.1 b+64.1 vg42.6 (RA240.3 +45.9); B sol198 287.1 +51.9 51.4; C sol178 307.7 +51.3 47.7; D sol133 245.9 -38.3 56.4 (RA32.9 -27.9); E sol207 289.4 -31.3 62.4. No MDC entry (full/pending/removed) within r7,dV15%,ds15. Parent search: nothing better than chance for A-E (DSH>0.26).
Next: independent check in SonotaCo/CAMS/EDMOND.
INDEPENDENT TEST SonotaCo 2007-2020 (346039 unified orbits, no overlap w/ GMN for most yrs): 39 unmatched GMN clusters: p<.01 in 12/39; same positions shifted +-7,10,14 d in sol: 5/234. Total n 134 vs exp 52; shifted 307 vs 350. Best: sol344 9/1.46 (2e-5), sol295 6/.39 (4e-6), sol224 12/2.4 (1e-5), sol63 5/.53, sol198 5/.58, sol178 2/.08, sol133 3/.34; sol339 3/1.7 (not confirmed).
CAMS v3 2010-2016 (394267 clean): same 39: p<.01 in 3/39, shifted null 1/234; n 94 vs exp 62. sol158 (242.7,+59,45.7) 13 vs 3.1 CAMS + 5/1.4 SNM. Combined ext (SNM+CAMS): sol158 18/4.5; sol63 7/1.1; sol198 8/2.6; sol133 4/0.9; sol344 9/2.9; sol339 6/2.9.
Parent: none better than chance. (control Andromedids->3D/Biela .073 chance .003 OK; Phaethon OK)
eMetN 2026-12-19 Ursa Minor paper, 59 newly established list, PANSY 2608.17589 read: no match to leads.
A sol 338.98 peak 338.89 FWHM 1.73d  ra 240.3 dec 45.9 scl 239.2 bet 63.9 vg 42.52 (MADsig 0.85) n 48 ring 4.0 dates 7.8 p 2.1e-22 global 3.2e-15
    [(2019, 0, np.float64(0.05), '1e+00'), (2020, 1, np.float64(0.46), '4e-01'), (2021, 2, np.float64(0.26), '3e-02'), (2022, 5, np.float64(1.09), '5e-03'), (2023, 13, np.float64(1.43), '4e-09'), (2024, 2, np.float64(0.66), '1e-01'), (2025, 17, np.float64(2.57), '2e-09'), (2026, 8, np.float64(1.25), '5e-05')]
    q 0.942 e 0.963 i 69.9 O 339.0 w 206.1; DSH<.1 0.90 <.2 1.00 radiant err 0.24 nights 16 cams 164 e>1 0.19; hyper/ell: med 1/a 0.039
B sol 197.99 peak 198.06 FWHM 1.46d  ra 156.9 dec 67.2 scl 287.0 bet 51.8 vg 51.52 (MADsig 0.99) n 53 ring 3.4 dates 8.5 p 1.1e-24 global 1.7e-17
    [(2019, 0, np.float64(0.2), '1e+00'), (2020, 2, np.float64(0.2), '2e-02'), (2021, 7, np.float64(0.96), '6e-05'), (2022, 5, np.float64(0.62), '5e-04'), (2023, 12, np.float64(1.56), '1e-07'), (2024, 9, np.float64(1.39), '2e-05'), (2025, 4, np.float64(1.14), '3e-02'), (2026, 14, np.float64(2.45), '3e-07')]
    q 0.951 e 0.940 i 90.8 O 198.0 w 154.4; DSH<.1 0.79 <.2 1.00 radiant err 0.34 nights 16 cams 166 e>1 0.11; hyper/ell: med 1/a 0.064
C sol 178.22 peak 178.14 FWHM 1.67d  ra 157.2 dec 66.5 scl 307.9 bet 51.2 vg 47.66 (MADsig 0.70) n 28 ring 1.1 dates 1.7 p 3.1e-24 global 4.6e-17
    [(2019, 1, np.float64(0.03), '3e-02'), (2020, 2, np.float64(0.12), '6e-03'), (2021, 1, np.float64(0.07), '7e-02'), (2022, 0, np.float64(0.23), '1e+00'), (2023, 1, np.float64(0.22), '2e-01'), (2024, 2, np.float64(0.08), '3e-03'), (2025, 9, np.float64(0.52), '4e-09'), (2026, 12, np.float64(0.47), '1e-13')]
    q 0.818 e 0.981 i 80.6 O 178.1 w 128.8; DSH<.1 0.93 <.2 1.00 radiant err 0.46 nights 13 cams 87 e>1 0.29; hyper/ell: med 1/a 0.023
D sol 132.64 peak 132.84 FWHM 1.91d  ra 32.7 dec -28.0 scl 245.9 bet -38.5 vg 56.20 (MADsig 1.20) n 45 ring 5.5 dates 6.2 p 6.8e-24 global 1.0e-16
    [(2019, 0, np.float64(0.03), '1e+00'), (2020, 0, np.float64(0.06), '1e+00'), (2021, 0, np.float64(0.08), '1e+00'), (2022, 2, np.float64(0.32), '4e-02'), (2023, 10, np.float64(0.46), '8e-11'), (2024, 20, np.float64(2.09), '1e-13'), (2025, 7, np.float64(1.1), '1e-04'), (2026, 6, np.float64(2.02), '2e-02')]
    q 0.811 e 0.942 i 107.3 O 312.7 w 54.9; DSH<.1 0.76 <.2 0.96 radiant err 0.39 nights 12 cams 133 e>1 0.16; hyper/ell: med 1/a 0.074
E sol 206.51 peak 206.40 FWHM 4.53d  ra 129.1 dec -13.9 scl 289.2 bet -31.4 vg 62.41 (MADsig 0.45) n 26 ring 3.0 dates 2.2 p 3.8e-16 global 5.7e-09
    [(2019, 0, np.float64(0.05), '1e+00'), (2020, 2, np.float64(0.14), '9e-03'), (2021, 0, np.float64(0.12), '1e+00'), (2022, 1, np.float64(0.32), '3e-01'), (2023, 4, np.float64(0.44), '1e-03'), (2024, 3, np.float64(0.23), '2e-03'), (2025, 5, np.float64(0.78), '1e-03'), (2026, 11, np.float64(0.92), '4e-09')]
    q 0.826 e 0.979 i 122.1 O 26.6 w 311.3; DSH<.1 0.88 <.2 1.00 radiant err 0.17 nights 11 cams 103 e>1 0.19; hyper/ell: med 1/a 0.025
G sol 63.00 peak 63.04 FWHM 0.54d  ra 335.5 dec 51.5 scl 304.6 bet 55.1 vg 46.34 (MADsig 0.50) n 19 ring 1.1 dates 2.1 p 1.4e-12 global 2.1e-05
    [(2019, 0, np.float64(0.06), '1e+00'), (2020, 0, np.float64(0.1), '1e+00'), (2021, 1, np.float64(0.02), '2e-02'), (2022, 1, np.float64(0.3), '3e-01'), (2023, 2, np.float64(0.42), '7e-02'), (2024, 4, np.float64(0.07), '8e-07'), (2025, 10, np.float64(0.44), '5e-11'), (2026, 1, np.float64(0.69), '5e-01')]
    q 0.876 e 0.983 i 78.7 O 62.9 w 136.4; DSH<.1 0.89 <.2 1.00 radiant err 0.23 nights 9 cams 54 e>1 0.42; hyper/ell: med 1/a 0.019
J sol 343.41 peak 343.52 FWHM 2.47d  ra 246.5 dec 29.7 scl 253.5 bet 50.5 vg 52.59 (MADsig 0.91) n 37 ring 3.6 dates 6.5 p 1.3e-16 global 2.0e-09
    [(2019, 0, 0.02, '1e+00'), (2020, 0, np.float64(0.32), '1e+00'), (2021, 0, np.float64(0.44), '1e+00'), (2022, 6, np.float64(0.9), '3e-04'), (2023, 2, np.float64(0.32), '4e-02'), (2024, 8, np.float64(1.4), '1e-04'), (2025, 12, np.float64(2.31), '6e-06'), (2026, 9, np.float64(0.78), '1e-07')]
    q 0.944 e 0.940 i 92.9 O 343.5 w 206.1; DSH<.1 0.70 <.2 1.00 radiant err 0.32 nights 15 cams 143 e>1 0.16; hyper/ell: med 1/a 0.064
K sol 158.20 peak 158.10 FWHM 1.37d  ra 356.0 dec 66.6 scl 242.7 bet 58.7 vg 45.85 (MADsig 0.56) n 30 ring 5.4 dates 9.6 p 1.2e-07 global 1.0e+00
    [(2019, 0, np.float64(0.24), '1e+00'), (2020, 1, np.float64(0.21), '2e-01'), (2021, 2, np.float64(0.68), '1e-01'), (2022, 3, np.float64(1.62), '2e-01'), (2023, 3, np.float64(0.68), '3e-02'), (2024, 5, np.float64(1.65), '3e-02'), (2025, 7, np.float64(3.01), '3e-02'), (2026, 9, np.float64(1.57), '4e-05')]
    q 0.933 e 0.970 i 77.7 O 158.1 w 212.3; DSH<.1 0.80 <.2 1.00 radiant err 0.41 nights 15 cams 95 e>1 0.30; hyper/ell: med 1/a 0.032
CNEOS cross-match done with leads (30+ km/s). shift null earlier. CBET index (to 5796) read: no lead. HDBSCAN 2507.01501: no new showers listed.
PERM null (sol permuted in 20 deg blocks): unmatched merged S>5: 0 (real 39, >=3yr 32); all merged S>5 36 vs 445. SHIFT null (each year moved): unmatched S>5 & >=3yr 3; S>6 1.
MDC orbit check D_SH: A XHE .364, B OCU .233, C BUM .334, D M2025-P1 .331, E ORP .292, G PAN .48, J STH .40.
CNEOS: 363 with velocity, 22 fast, 0 hits. Leads: D, A, B (then C,E,G,J,K).
CONTROL: labels of weak showers (30-200 members) removed: recovered at S>5: 3/12 (30-60), 11/25 (60-100), 33/57 (100-200) =47/94; at sol shifted +-40: 3 and 1 of 94.
CAMS 2018 lookup table: no assignment within 3deg/3d/8% of A-G,J. 
Boot errs: A 240.3(.15) +45.9(.16) 42.5(.2); D 32.7(.15) -28.0(.2) 56.2(.26); B 156.9(.35) +67.2(.2) 51.5(.14).
NOT DONE: scale m/b searches (stopped, CPU), CAMS post-2016 and SonotaCo post-2020 data, EDMOND, eMetN GMN report full text, GMN team contact, orbit integration (no parent to integrate).
FINAL: D, A, B; also C,E,G,J.
clean.parquet trimmed to the columns final.py/lead.py need; final.py re-run OK
