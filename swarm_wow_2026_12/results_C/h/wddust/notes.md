wddust notes
- Sample: Gentile Fusillo 2021 EDR3 WDs Pwd>0.75 G<19.6 (140440) -> gaiadr4.vari_summary by id. Known: 20 systems in arXiv:2609.08923 (+cand). Niche: dec<-30 (no ZTF).
- ESA log10(negative) kills queries; ARI TAP mirror slow.
- 25739 of 140440 WDs are in vari_summary. Cut (sel.py): outlier>10, sn>2.8, dip>1.4 rise, skew>.3, corr G-BP & G-RP>.45 -> 45 objects, 10 of 12 known debris WDs recovered.
- LEADS from epoch photometry (ep_all.pkl, p1.png): 
  4685207753933299968 G16.23 (3.266,-75.311) 123pc single smooth 12% dip, ~1 yr long, min ~TCB 2365 (Jul 2016)
  4841120770494891520 G16.11 (63.916,-40.376) hot, two sudden ~8-10% drops with slow recovery (2355, 3250)
  2998557775919008384 G18.56 (87.811,-12.508) up to 56% dip at start of Gaia (1720-1900), flat after
  5421775884784078976 G17.15 (151.772,-38.521) M_G 7.4 so maybe CV/sdB, 15% low state 1.8 yr
- PRIOR ART: 4685207753933299968 & 1188363918331170048 = github YourKey/gaia-dr4-anomalies; 4841120770494891520 = skydex mct-0413-4029; 5266565932888683904 = CraigVG, carson-olaf; 2998557775919008384 = skydex wdj0551-1230; 5477544518994531584, 5559706663549662080 = CraigVG "lead" table (L3,L6); 5421775884784078976 CraigVG automated survivor only.
- BEST LEAD: 1306197930941817984 WDJ165538.91+253346.61 G16.99, 36.5 pc, DA; smooth single ~8% dip min day ~2777 (Aug 2017), ~150-200 d. Not singled out in repos (only bulk lists). Need ZTF/ATLAS/DECam check.
- 371910770169171200 WDJ011544.82+401428.95 hot G17.21: 8% fade starts between day 3330-3450 (late 2019), still faint at end. CraigVG automated survivor row only. ZTF should confirm.
- 371910770169171200 IS ZTF J0115+4014 (van Roestel 2026) -> known. ZTF shows sudden 0.1 mag drop ~MJD 58550-58620 and slow recovery (sz.py).
- 1306...: ZTF (SNAD DR) 2018.2-2025 flat to <0.01 mag, tail +0.017 g at MJD 58200 decaying.
- 1306... = WD J1655+2533, ultramassive DA 1.27 Msun 11060K (Jewett+24; Kilic). arXiv 2510.09802 discuss 3223/5162 s peaks. ATLAS images via CATCH api being measured (atl/).
- ATLAS (CATCH images, my aperture photometry ana2.py) CONFIRMS 1306... dip: o 0.938+-0.007 (MJD 57940-57965), 0.951+-0.006, c 0.944+-0.011 vs controls 1.00+-0.01. dr4_lists: none.
- final: one lead 1306... figure lead1306.png; near miss 5243792336959921920 5% fade at end of DR4
