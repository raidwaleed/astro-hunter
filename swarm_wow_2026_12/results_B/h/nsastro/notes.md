nsastro notes
- MS primaries: covered by GAMS (2612.15890, tap.gams-triage.org), many zenodo lists. WD primaries: covered by 2612.22381. sdB: PG0812+482 paper 2612.41210 (Dec 24).
- gams.csv = GAMS rows gamma>0.7,signif>5 (14409). Best gap = hot subdwarfs with status no_m1 (GAMS gives no triage).
- top: 4128534564505282816 (f=.753+-.071), 6458289756891994240 (f=.68+-.04,gof 6.4), 252329740960393984, 27378015625892864, 5706523278679082752, 6683726955263012864
- sdB population (sd.csv, 134 good blue orbits): f peaks .05-.25, gap .25-.35, tail 0.4-0.83. Best: J1709-1926 (4128534564505282816), J2132-5920 (6458289756891994240), J0431+4259 (252329740960393984). Geier+23 star 3649963989549165440 & PG0812 recovered.
- sdB leads are already on GitHub (slopdealer AS-014/AS-040, skydex PR 671); checking which remain; Zenodo 25296014 = sdB DR4 orbits
- fit.py = own refit of DR4 epoch astrometry; reproduces official orbits of the 5 sdBs (red chi2 .6-1; removes 99% vs null max 19-46%).
- 27378015625892864 (GALEX J025533.2+103723) = UV-bright + IR excess (sdB+F composite?) yet f=.63: photocentre too large for sdB+F alone; check RVs, SED
