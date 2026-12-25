# x_rcb notes (interim)
- Gaia fades reproduced. A 12.78-14.80 (2 fades, 2014-15 and 2019). B 14.43-20.54, drops 15.55->19.28 in 28 d. C 15.34-20.10, 15.98->19.89 in 34 d.
- SkyMapper A: r=17.68 flags 0 (fwhm 7.7, img_qual 2) MJD 58988.5; supported by i 13.62/z 12.47 on 58673, r 15.88 i 13.99 z 12.74 on 59097 (normal i 12.2-12.4 z 11.2-11.3). z=16.93 on 58920 has flags 27: do not use.
- B is DR3 class RCB (0.649) + DR4 RCB, used_in_training; C DR4 OvrCv RCB 0.978 used_in_training; A DR4 RCB 0.937 not training. Not in Tisserand HdC v1.0.0 core.
- RVS control (9 bright C-rich LPVs + DY Per): A vs C*2610 0.956, EROS2-CG-RCB-6 0.953, C LPVs 0.84-0.885, DY Per 0.874; outside Ca II gap shrinks (0.947/0.946 vs 0.84-0.935). B (snr 5) vs C*2610 0.903, DY Per 0.836, C LPV <=0.790. C has no RVS. The hunter's 0.62 control was a low-snr star.
- XP: A nearest matches mix RCBs and C LPVs (rms .037 vs .041): not decisive. B snr 1.3, C snr 2.2: useless.
- C training label is probably LPV (Ovr trained: lpv .94; OvrCv held out: rcb .978), B label probably DR3 RCB class. So "literature list" worry unproven.
- ASAS-SN V (web DB) covers 2016-03..2018-09 only: A flat 14.7-15.1, C 15.9-16.4; misses the deep fades. Sky Patrol v2 refused; ATLAS needs account; VSX API 504; SIMBAD offline; GDS LCs 404.
- Not in HdC catalogue (v1.0.0 and current GitHub, 236 rows), Karambelkar 2024 classifications (453) or ToI table (2194 rows), Crawford 2025 HdC list (205), Zenodo/GitHub names.
VERDICT: A survives (cool RCB or DY Per type), B survives but RCB class already published in DR3, C survives weaker.
