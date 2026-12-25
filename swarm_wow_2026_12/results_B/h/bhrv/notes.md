bhrv notes
- 1479 orbits with f>2, K>10 pulled (nss 726, supp 6, LIA 747). LIA high-f: huge K errors, MLI ~0.04 = mostly SB2/noise.
- nss_masses flux ratio (where astrometry exists) kills most: 0.2-0.46 (mass-gainer companions). Near zero: 2029696648129291904 (0.044+-0.03), 2165577215661667840 (0.048+-0.035) but B-star companion of a supergiant gives just that.
- To test w/ epoch data: 2020131304964980992, 4070010004408140928, 5612228783523327872, 4261978068875543552
- INCIDENT: my 'pkill -f vz.py' (05:27 UTC) matched by name and probably also killed multiorb's vz.py run. Report it.
- Epoch RVs (rvfit.py): 2020131304964980992 P2212 K28.2 f4.01 clean 62 epochs chi2 29; 4070010004408140928 P768 K38.4 f3.9 clean 23 ep; 4261978068875543552 noisy, orbit not unique -> drop.
- next: fit epoch astrometry on the RV orbit -> photocentre a0 vs a1(K): is companion dark?
- 4070010004408140928 most promising: SED giant MK-4, MG0~-0.5; a 6 Msun B star would be as bright in G. Epoch astrometry pending.
- *** 2020131304964980992: my joint epoch RV+epoch astrometry fit: chi2 14938 (single) -> 1176 (4 TI at fixed RV orbit), inc 99, photocentre a0/a1(K)=1.24+-0.16 => companion dark in G (F2/F1<~0.05, 2sigma). M2 6-11 for M1 1-7. plx 0.234+-0.029. No NSS astrometric solution. Missed by DR4 BH paper since FLAME M1=9.2 -> fails M2>2M1.
- scripts: rvfit.py, astfit.py. Next: 4070010004408140928, control sample, SED/XP blue check, neighbours, literature
