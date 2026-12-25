# s1 skeptic notes, started Fri Dec 25 07:45:04 UTC 2026
A: PS1 DR2 refetched, own code: all 48 detections same objID 178990290975703047, offsets <0.16", last faint 55904.36 (z 19.11), first bright 56173.57 (z 16.39): jump 2.72 mag z; i 19.9->16.67 = 3.25. psfQfPerfect ~1. REPRODUCED. DR4: ruwe 1.009, plx .373+-.097.
ZTF yearly medians refetched: r 18.618(2018)->19.699(2025), g 19.98->21.43 REPRODUCED.
ZTF neighbours (55"): 147 with >=4 yr: slope std 0.006 mag/yr, max .032; lead zr +0.162, zg +0.206 mag/yr. Trend real.
IPHAS DR2: r 21.16+-.20 i 19.55+-.09 Ha 20.67+-.18 = quiescent. r-Ha .49, r-i 1.6: no Ha excess. ALeRCE YSO/stochastic. Not on Mukai list, TOCP. VSX web 403, SIMBAD 404, CDS vizier 404, IRSA/noirlab flaky.
Zenodo/GitHub code: no hit for id/ZTF name.
unWISE (2010+2014-17 coadd): W1=15.19 W2=14.94, W1-W2 ~.25: no strong IR excess. PTF objects: none within 2". SPHEREx nova paper 2602.07129: different objects. OYCAT text: no match by coordinates.
B: own TESScut 45x45 s97 downloaded, binned b_bin.npz.
B: SN foot +1.19 e/s raw(r1.8), decorr -1.64..+1.94 depending on model; 10 similar galaxies/stars raw -0.41..+1.33 (1 of 10 bigger), decorr scatter MAD 7; diff image = dipole/ring, template amp 0.070+-0.040 of late SN, corr 0.15. REFUTED as evidence.
C: own aperture flux rises 0 -> 43 e/s from BTJD ~4330 to 4345. arXiv/Zenodo 2026afrp 0 hits.
A nature: at 2.3 kpc, E(B-V)~.7: outburst M_r 3.6, colours ~F/A 2013; quiescent M_r 7.9 (late K/early M). Nova peak would be r~6-7: hard to miss.
NEW (skeptic's own): ZTF zr residuals about running median show coherent P=5.184 d (f=.19291), LS pow .19 (749 pts), best peak independently in 2020-21, 2021-23 and near in 2023-25; first season best = 2f (2.591 d). Scatter also above neighbours. Checking neighbour control.
CONFIRMED in Gaia DR4 own refetch (109 transits 2014-20, resolved photometry): blind best peak P=5.180 d power .47; ZTF r best 5.1833 (2-term). 33 neighbours max power .077, at this freq <.014.
Phases per season (P 5.1833): ZTF r mid-2019..2025 all .29-.36; Gaia 2017-20 .29 after correcting time zero to 55197.0 (coh.py uses 55196.5), Gaia 2014-17 .45+-.03 (offset). ZTF 2018 season shows only 2nd harmonic. Period: orbit or long-lived spots. Nova with 5.18 d orbit needs subgiant donor; progenitor M_i~7 too faint for that.
C: PSF fit position 0.2 px from SN; forced flux flat to BTJD 4331, then 0->22 e/s. Real.
FINISHED. Not done: spectra (SDSS/LAMOST), X-ray/radio, NEOWISE curve, PTF 2012 lightcurves, SIMBAD, live VSX, reading Schaefer list, OYCAT candidate online table.


# BATCH 2 (brightonce) started Fri Dec 25 07:59:57 UTC 2026
B2: Own epochs (bulk): all 9 brightenings reproduced (in-out dG -37..-88 mmag; BP>RP in all); 599 stars incl ~60 field comps each (G+-.8, colour+-.35, <1deg): simultaneous-transit medians within 0.3 mmag, sig 1-1.7: NOT calibration. Flags same in/out.
TESS raw counts 4803: S5-S32 -58, S6-S33 -61/-35, S7-S33 -36/-47 mmag vs 7-9 comps (scatter 10-20): brightness excess confirmed independently.
Juenemann Zenodo 25384688 (18 Dec 2026) file 15 lists 4803.. and 5495.. as class 'brightening'; 2177.. as dip TIER_B.
!! 4803.. ALREADY PUBLISHED: Zenodo 25581101 (23 Dec 2026, dip catalogue v2) stars.csv row 1145: "brightened by about 8 to 9 percent, then faded slowly as its quick rhythm vanished". 5495.. row 13067 (listed, not examined), 2177.. row 1713 (described as dust crossing).
TESS own reduction 4803: rms 2.86/2.64/2.37 in S5/6/7 vs .45/.44 S32/33, peaks .8-1.4 c/d.
Zenodo 25581101 all_reports/01145.md: full analysis of 4803 (outburst 5-8%, TESS oscillation vanished 0.31->0.05%, ASAS-SN + NEOWISE W1 +2% confirm, peak ~8-9%). LEAD B2-1 = ALREADY KNOWN. Star 324 (5364049290948350464, F, G13.6) there = same phenomenon. V1129 Cen (Bruch 2017) F2+WD dwarf nova = possible class.
Blind (vari_summary, G12.5-13.7, never used by hunter; mirrored cuts, no EB): box .42<BP-RP<.80,2.4<MG<3.3: 209 up/145 dip = 1.44; neighbours: MG1.4-2.4 71/135; MG3.3-4.2 127/165; redder 151/428. Fetching epochs for one-run test.
NEOWISE W1 (mine): 4803 -22+-9,-13+-4; 5495 -15+-3 (58036), -14+-3 (58192); 5630/3021 no signal(+-15).  ASAS-3 2001-2009: no other clear event for 4803 (>40 mmag, 60-d bins, sig 16).
Blind one-run test (own code, 5-600x epochs): F box brightenings 8 vs 1 dip; all other boxes 13 up vs 22 dip (Fisher .007) at 2400 stars; see runs.csv. New same-type stars: 1887459528970229504 5282525485903107200 5589703436703063296 3436096638506327168 5598401844995304064 (unvetted).
FINAL blind test all 2951 stars [[F up,other up],[F dip,other dip]]=[[8, 16], [1, 22]] p=0.0134. BATCH 2 DONE.
