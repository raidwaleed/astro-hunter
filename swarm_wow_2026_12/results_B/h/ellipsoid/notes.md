Best X-ray match: 6000516440103015168 = 1eRASS J152318.8-441941 (P=5.72 d giant, Lx~1e33). Checking Fermi (huntsman pulsar?), literature. X-ray xmatch: xm.py; table an.py
2nd: 4048251562703375488 G13.3 P5.785 d giant, 5XMM J183204.6-292314 class AGN(hard?), Lx 2e32 at 1.28 kpc, near unassoc 4FGL J1831.4-2909 (0.268 deg, r95 0.247): huntsman pulsar candidate?
- 6000516440103015168: 3eRASS (VizieR J/A+A/712/A171) J152318.8-441938 0.98" from star, 89 cts, also hard band. VSX type RS (auto from Gaia). Lx/Lbol >1e-3 saturation. Same class as PSR J1417-4402 (huntsman).
- 4048251562703375488: XMM pos 2.15" off (err .11 stat) and strongly absorbed hard spectrum -> likely unrelated AGN / other object; check.
- PROCESS NOTE: one direct curl to Gaia TAP (06:30 UTC) bypassed the shared slot queue; not repeated.
- LEAD 6000516440103015168: TESS S38,S65,S103 (2021-2026) show the P/2=2.86 d signal with stable amplitude (8.3,9.4,9.6 e/s) and phase (158,157,141 deg): ellipsoidal, not spots. tc.py. No 4FGL within 0.7 deg. No RV amplitude in DR4 (too faint). fx/fbol ~ 1e-2.
- 4048251562703375488 = V1017 Sgr (known old nova, P 5.786 d; XMM target of Mukai). KNOWN, dropped; serves as recovered positive control.
- CAUTION: e3_real/e3_null.csv (VizieR list mode, 39 vs 2) are INCOMPLETE: the main lead is missing from the list though the single cone returns it. Do not quote 39 as a complete count.
- CUT (P>1 d, log fx/fbol>-2.5; threshold set after seeing data): real 2 (this lead + V1017 Sgr), null 0 in two 3' shifts. V1017 Sgr = giant+WD, so a white dwarf accretor is a leading alternative for the lead.
- Epoch photometry: G P/2 peak 2.8602 d explains 92% (shuffled max .19); semi-amp G .0938 BP .0964 RP .0913 (achromatic). Epoch RVs all invalid (NaN), so NO mass. PM/RV give v_R ~ -200 km/s galactocentric.
