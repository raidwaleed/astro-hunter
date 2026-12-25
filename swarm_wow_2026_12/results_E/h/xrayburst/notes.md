# xrayburst notes
- NXSA TAP xsa.v_epic_source_cat = 5XMM (3.40M rows, to Oct 2024). Rows chi2prob<1e-5: 7055 detections, 5275 sources (var.pkl, varm.pkl).
- Plan: clean flags, point-like, own Gaia cone via NOIRLab, then PPS light curves, burst shape, null.
- Gaia via IRSA TAP upload (gaia_dr3_source), 8" cone. 4396 clean point-like variable sources; 617 have no Gaia DR3 source within max(2.5",3 sigma+0.5"). nog.pkl. Fetching PPS light curves (f.py -> lc/).
- LSXPS transient list saved (lsx.pkl): 51 "Needs follow-up", 73 confirmed.
