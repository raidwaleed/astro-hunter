import pandas as pd,sys
z=pd.read_csv('real_ztf.csv');s=pd.read_csv('real_lsst.csv')
for o in sys.argv[1:]:
    if o[0]=='Z':
        g=z[z.oid==o].sort_values('mjd');print(o);print(' '.join(f"{a.mjd-60000:.1f}{'?gri'[int(a.fid)]}{'' if a.isdiffpos==1 else '-'}{a.magpsf:.2f}({a.distnr:.1f})" for a in g.itertuples()))
    else:
        g=s[s.oid==int(o)].sort_values('mjd');print(o);print(' '.join(f"{a.mjd-61000:.1f}{'ugrizy'[int(a.band) if a.band<6 else 0]}{a.psfflux:.0f}/{a.psffluxerr:.0f}" for a in g.itertuples()),'rel',g.reliability.median(),'ext',g.extendedness.median(),'sci',g.scienceflux.median())
