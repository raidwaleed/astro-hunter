x_nuclear notes, started 07:23
- TNS: honest curl gives 403 -> FAILED check (not spoofing a browser UA; refute_C1's lead-A TNS result was obtained that way).
- NEOWISE refetched from S3 parquet (neo2.log): all four reproduced. A jump is between MJD 57977 and 58137 (W1 14.21->12.44). B: no echo 2015-20, then slow W2 +0.35 from 2020.9 onward. C, D echoes reproduced.
- Images: A,C,D extended/compact galaxies in LS DR10; B extended red galaxy in PS1.
- Gaia epochs refetched (lc.log): all four flares reproduced. A photo-z .15-.22 (GLADE+ .153, LS8 .178, LS10 .216, DR4 UGC .16). D DR4 UGC .21, QSOC .130, LS10 .286. C spec .060.
- !! EPOCH_SPECTRUM_XP difference spectra (ds.png, line.py): A strong line at 736.4 nm (25.55+-.09 px) with BP bump at Hb place -> Ha z~0.122; D line at 747.2 nm -> z~0.138 (DR4 QSOC says .130). B, C no line. 
- ev.py: A Ha amp .8+-.9 before flare, 22-32 after (constant to end 2019), rest EW ~200 A; D -0.6+-.6 before, 5-9.5 after. split halves agree. z(A)=.122 z(D)=.138 (+-~.01). E_W2: A 1e52, D 3.4e51, C 1.6e51 erg. M_G A -21.2, D -20.3, C -18.6, B -21.2/-21.7(dered, photo-z).
- arXiv 2606.31926: 485 unpublished WTP candidates cross-matched to GLADE+ (A, B, C are in GLADE+): possible unpublished overlap. 2601.22309 table of 99: none.
- Offsets redone (off2.py): A -3.0+-2.6,+0.3+-3.7; B .8+-1.1,1.6+-1.8; C 1.5+-1.4,1.5+-1.2; D -1.4+-1.7,2.5+-2.5 mas.
- D: AllWISE 2010 W2=15.97+-.15 so W1-W2=-0.31+-.15; NEOWISE pre-flare W2 only 44/97 detections SNR 2.7 -> biased bright; "W1-W2=0.6" is wrong/unsafe.
- B: PS1 2010-14 g,r stable ~.1-.2 mag (no earlier outburst). E(B-V)=.174.
- FAILED: TNS(403), ASAS-SN LC, ATLAS forced, XMM/Chandra/Swift partly (4XMM IX/68,70 no row), MILLIQUAS answered none, SIMBAD, DR3 id map, C PS1 (empty reply).
VERDICTS: A survives (turn-on AGN/ambiguous nuclear transient), B survives, C survives, D survives (upgraded: Ha + z).
