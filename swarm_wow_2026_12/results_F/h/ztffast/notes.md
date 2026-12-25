# ztffast notes (started 07:21 UTC)
- IRSA nph_light_curves: times out/reset at start; using SNAD ZTF API (db.ztf.snad.space, latest DR) instead.
- Control: ZTF J1539+5027 recovered in g at 6.91299 min, in r at its +1/day alias (6.8799).
- Parent: 245,746 Gentile Fusillo+21 WD candidates (Dec>-28, G<20). Targets: 4279 with Pwd>0.3, bp-rp<0.5, G<19.6, EDR3 scatter excess >2 sigma. ZTF light curves via SNAD. Joint g+r period search 22-490 c/d (2.9-65 min); null = shuffled epochs for 1/3 of stars (search.py, runall.py, T_per.csv, T_fl.csv).
- Gaia DR4 vari_short_timescale frequencies pulled by id for targets + 8.9k hot-subdwarf candidates (gaia_st.csv).
- Direct Gaia joins on gaia_source rejected/timed out (failed).
- 07:41: 1920 stars searched; null (shuffled) >22: 2 of 215 vs 257 of 1146 real; ~50 known short-period CVs/AMs/AM CVns recovered (VSX), plus many ZZ Ceti-like pulsators.
- candidates under check: Gaia DR3 1846405001739893376 (35.66 min), 2058001302926573568 (8.969 min), 4463278341254993920 (24.40), 5125012679920173952 (40.21), 2405493294227579392 (33.27), 3061997947577041536 (6.92), 1824704383125363328 (12.73), 4220524281429040128 (18.28), 4565606963576569088 (29.59x2=59.2 CV)
