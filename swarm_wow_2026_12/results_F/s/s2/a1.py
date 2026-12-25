from d import *
for n,ra,dec in [('sdB',313.25433,4.17639),('K216',251.20439,-28.06797),('I08',120.66962,-24.0785)]:
  for ref in ('apass','atlas'):
    c=cat(ra,dec,8,ref);print(n,ref);print(c.T.to_string())
    for _,r in c.iterrows():
        d=raw(r.gsc_bin_index,r.ref_number,ref);print(d.shape,d.magcal_magdep.notna().sum());d.to_csv(f'{n}_{ref}_{int(r.ref_number)}.csv',index=False)
print(d.iloc[0].to_string())
