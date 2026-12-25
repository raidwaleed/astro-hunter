# notes desigal
07:35 Data: desi_dr1.agngal/emfit via noirlab TAP. SPARCL blocked; spectra by HTTP range from data.desi.lbl.gov coadds.
Cuts: off_agngal.csv (|broad Ha vshift|>1200, SNR>15) 684; nev.csv ([NeV]>0.7[OIII], SNR>8) 16199 (mostly OIII not covered)
07:42 WOW-ish: nevsel #22 TARGETID 39627715002764037 = z~3.94 LoBAL quasar labelled GALAXY z=0.755 by DESI; check known
07:47 nevsel #36 TARGETID 39627588729048779 = extreme overlapping-trough FeLoBAL z~2.5, DESI says GALAXY z=0.627. New search: bad chi2 in zpix for GALAXY/zwarn
Known-list warning: GitHub macrogrants/skydex PR #1168 (Dec 2026) claims 5 misclassified DESI DR1 FeLoBAL/BAL quasars at z(DESI)=0.30-1.65. GitHub repo not enabled for this session (403-type refusal); IDs not compared. Only WebSearch used.
chi2/npix for my two: 11.0 and 9.6 -> chi2 is a clean selector
Offset/double-peaked broad Ha: 508 spectra fetched; top 14 are normal disk emitters, no lead pursued. Milliquas v8 (control 3C273 OK): neither F (165.2769-8.2745) nor B (164.1309-2.9973) listed.
07:57 chi2/npix>2.2 QSO-target GALAXY misfits harvest running (chi.csv, ~4000 expected; spectra for >3). Weird: 39628041487384812 (17:11:47 +10:23) forest of emission-like peaks
08:05 LEAD A: 39628041487384812 = Gaia DR4 4539916260215448832 (257.94514,+10.39564) G=19.0 VARIABLE pm=0. Emission forest consistent with FeII/CrII/TiII/NiII/MgII at z~1.81 (MgII 7865). Not in Milliquas v8.
LEAD B: 39627588729048779 overlapping-trough FeLoBAL z~2.50. LEAD C: 39627715002764037 LoBAL z~3.94.
Eyeballed 107 of chi2/npix>3.5 set: a few bad-flux artefacts, WD+M, SNe-less; mostly ordinary BAL/narrow-absorber QSOs.
08:15 A resembles SDSS J1535+0903 class (Wang+2016, 4 objects: J1005+4934 J2125+0044 J1632+3405). Crude line-list z test inconclusive (null p=0.125). Next: template xcorr with J1535 spectrum
FINAL: A reproduced on 2 tiles/fibres/spectrographs (r=0.983), B on 2 tiles (r=0.846), C single exposure only. A z~2.04 weak (null p=0.078; crude other list p=0.125). chi2 harvest covered 12 of 20 random_id slices (2522 objs), ~165 looked at from it. VizieR lists (Milliquas v8, CatNorth, Ye24, Gaia qsocand) empty for B,C; A only a row in Gaia DR3 qso candidates. skydex PR#1168 overlap unchecked.
