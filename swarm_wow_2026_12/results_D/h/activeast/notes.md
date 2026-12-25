activeast notes: bulk parquet at gaia-dr4.eu-1.cdn77-storage.com / cdn.gea.esac.esa.int (Solar_system/SsoObservation, 80 files); read columns by HTTP range; collapse to one row per transit.
phase_angle in sso_observation is in RADIANS (docs say deg).
NULL: rate of bright apparitions (exc>.5, clear) is 2.6e-4 near perihelion (f<.25) vs 4.8e-4 near aphelion => no perihelion excess; population = lightcurve/pole aspect. Next: check top list vs MPC obs mags (ATLAS/PS1/CSS). top so far 2001 SD75,2002 YB8,2001 CK31,2001 XY216,2003 YG62
MPC-mag check done on 169 cand/150 ctrl (mpc_check.csv): median near-epoch excess .13 vs -.01 ctrl. Now: aspect test - brightness must repeat at same ecliptic longitude; residual from longitude harmonics (asp.py)
