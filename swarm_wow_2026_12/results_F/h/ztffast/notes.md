# ztffast notes (started 07:21 UTC)
- IRSA nph_light_curves: times out/reset at start; using SNAD ZTF API (db.ztf.snad.space, latest DR) instead.
- Control: ZTF J1539+5027 recovered in g at 6.91299 min, in r at its +1/day alias (6.8799).
- Parent: 245,746 Gentile Fusillo+21 WD candidates (Dec>-28, G<20). Targets: 4279 with Pwd>0.3, bp-rp<0.5, G<19.6, EDR3 scatter excess >2 sigma. ZTF light curves via SNAD. Joint g+r period search 22-490 c/d (2.9-65 min); null = shuffled epochs for 1/3 of stars (search.py, runall.py, T_per.csv, T_fl.csv).
- Gaia DR4 vari_short_timescale frequencies pulled by id for targets + 8.9k hot-subdwarf candidates (gaia_st.csv).
- Direct Gaia joins on gaia_source rejected/timed out (failed).
- 07:41: 1920 stars searched; null (shuffled) >22: 2 of 215 vs 257 of 1146 real; ~50 known short-period CVs/AMs/AM CVns recovered (VSX), plus many ZZ Ceti-like pulsators.
- candidates under check: Gaia DR3 1846405001739893376 (35.66 min), 2058001302926573568 (8.969 min), 4463278341254993920 (24.40), 5125012679920173952 (40.21), 2405493294227579392 (33.27), 3061997947577041536 (6.92), 1824704383125363328 (12.73), 4220524281429040128 (18.28), 4565606963576569088 (29.59x2=59.2 CV)
- 07:48 BUG FOUND AND FIXED: SNAD times are hmjd; first pass applied barycentric correction twice (smears P<16 min). Search re-run on all stars with corrected times (T_*.csv, null 1/5); old_* files are the first pass.
- After fix J1539 = 6.913175 min in both bands. LEAD A: WDJ202252.04+374419.77 8.857992 min, ZTF g/r + Gaia DR4 blind top peak. LEADS B-D: WDJ162009.53+125646.75 (24.40), WDJ035315.71+095633.81 (29.13), WDJ232029.82-175734.43 (34.06), each also blind top peak in Gaia G. WDJ2101+2935 already on Zenodo 23303713 (rejected as known).
- Listed: Zenodo 25558495 (blind sweep of 48,487 WDs, 23 Dec 2026) has rows for A,B,C in its metrics table; not singled out there. ZVAR API needs credentials: not done.
- FINAL LEADS (P from joint ZTF+Gaia DR4 fit, joint.py/joint.log; light curves lead_*.csv):
  A WDJ202252.04+374419.77 8.8579918(3) min; g 9.15 r 4.66 i 2.67 %, Gaia G 5.80; Zenodo 25558495 row has 0.00615138 d. Neighbour 1.38" G20.2 not variable at P.
  B WDJ035315.71+095633.81 29.13324(1) min (f/2 = 58.2665 min nearly as strong, probable full cycle); SDSS DC_VERYHOT; VSX "WD" no period; Zenodo sweep row 0.0194436 d = wrong alias.
  C WDJ162009.53+125646.75 24.405878(3) min; SDSS DA; Zenodo sweep row 23.22 min = alias.
  D (spare) WDJ232029.82-175734.43 34.05567(1) min, strong 2f harmonic; VSX "WD" no period.
- Flashes (first-pass file; magnitudes unaffected by the time bug): 482 stars with one bright point, 117 with another exposure within 0.1 d. Best 4.2 mag, 1 exposure, Gaia DR3 3165749063065909504, MJD 58827.36292, normal 2 min later: satellite glint/cosmic ray likely; no images checked. SkyBoT: 12 asked, 5 no asteroid, 1 faint asteroid only, 6 failed.
- NOT DONE: TESS, ZVAR (login), IRSA images/centroids, SCoPe catalogue lookup, corrected re-run for all stars (stopped part-way, see stat.log).
