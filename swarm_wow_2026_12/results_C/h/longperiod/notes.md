# longperiod notes
Plan: (1) 28 published LPT / unexplained radio transient positions -> DR4 all_source tables (2.8e9, deeper than gaia_source), lpt.py -> lpt_all.csv
(2) 45 periodic Chandra sources of CATS@BAR (1608.00077; many unidentified) -> DR4 gaia_source, xm.py -> cats_gaia.csv; then DR4 epoch photometry folded at the X-ray period
Null: shifted positions, scrambled epochs. Other lists: 2612.04510 (LPT table), skydex PR 2868 (Dec 21 2026, five X-ray periods, none new)
RESULT 1: ASKAP J1745-5051 (LPT/CV, P~81 min): DR4 5946454415417964032 (G19.56, amp .51, abbe .16 = the CV) and 5946454411127231488 (G19.39, constant) ~1" apart with similar pm (1.22,5.76)/(0.68,5.69) and plx 2.06+-.40 / 1.38+-.30 -> wide companion (triple)? CHECK papers 2606.04232 2606.28993 2606.05842 2611.00581
RESULT 2: CATS@BAR counterparts with large G scatter: J112347.4 (1526 s) 5339172187529797504 G20.1 amp .43; J163855.1 (5684 s) 5942604127566621312; J153539.8 (12334 s) 5889484697913278848; J111133.7 5337639983719745408
LEAD: J1745-5051. Knigge+ 2606.28993 sec 2 calls the 0.9" neighbour "unrelated" because DR3 PMs "irreconcilable" ((2.98,3.77) vs (-1.72,8.43)). DR4 PMs AGREE ((1.22+-.19,5.76+-.16) vs (0.68+-.16,5.69+-.13)). => wide companion, triple. Doing: field PM chance, null on close pairs, DR4 pair tables.
