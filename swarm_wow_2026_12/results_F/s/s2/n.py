from a2 import *
for n,ra,dec,lo,hi in [('K216',251.20439,-28.06797,12,15.3),('I08',120.66962,-24.0785,11.5,15)]:
    c=cat(ra,dec,600,'atlas');c['r']=3600*np.hypot((c.ra_deg-ra)*np.cos(np.radians(dec)),c.dec_deg-dec)
    c=c[c.stdmag.between(lo,hi)&(c.r>30)].sort_values('r')
    c=c.iloc[::max(1,len(c)//24)].head(24);R=[]
    for r in c.itertuples():
        try: d,g=prep(raw(r.gsc_bin_index,r.ref_number,'atlas'))
        except Exception as e: continue
        g=g[(g.yr>1910)&(g.yr<1956)&(g.depth>.5)&(g.magcal_local_rms<.6)];s=slope(g)
        e=g.m[g.yr<1930];l=g.m[(g.yr>1940)]
        R.append((r.stdmag,r.color,round(r.r),s[2],s[0],s[1],e.median()-r.stdmag if len(e)>3 else np.nan,l.median()-r.stdmag if len(l)>3 else np.nan))
    R=pd.DataFrame(R,columns=['std','col','r','n','s','es','early','late']);R=R[R.n>20];print(n,len(R));print(R.describe().loc[['50%','std','min','max']].round(4).to_string(),flush=True)
