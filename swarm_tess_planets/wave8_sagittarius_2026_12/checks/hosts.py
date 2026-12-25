import pandas as pd,re,requests,json,numpy as np,concurrent.futures as cf,io
m=pd.read_pickle('w8/final.pkl');R=[]
for r in m[m.px.isin(['NEB','INCONCLUSIVE'])].itertuples():
    q=re.search(r'but ([\d.]+)" from Gaia (\d+) \(dG=([+-][\d.]+), ([\d.]+)"',str(r.px_detail))
    if q and float(q[1])<6: R.append(dict(tic=r.tic,p=round(r.p,4),t0=r.t0,dur=r.dur,depth=round(r.depth_ppm),snr=round(r.snr_red,1),off=float(q[1]),host=q[2],dG=float(q[3]),sep=float(q[4]),G=round(r.phot_g_mean_mag+float(q[3]),2),ra0=r.ra,dec0=r.dec,lists=len(r.lists)))
d=pd.DataFrame(R).sort_values('dG');print(len(d),'neighbours; brighter than or close to the searched star:',(d.dG<1).sum());d=d[d.dG<1].copy()
def f(r):
    try:
        x=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':'IV/39/tic82','-c':f'{r.ra0:.6f} {r.dec0:+.6f}','-c.rs':'75','-out.max':'2000','-out':'TIC,RAJ2000,DEJ2000,GAIA,Tmag,Rad,Teff,Plx,LClass'},timeout=40).text
        L=[a for a in x.split('\n') if a and a[0]!='#'];t=pd.read_csv(io.StringIO('\n'.join([L[0]]+L[3:])),sep='\t',dtype=str);t.columns=[c.strip() for c in t.columns]
        g=requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',params={'-source':'I/355/gaiadr3','Source':r.host,'-out':'RAJ2000,DEJ2000,Gmag,BP-RP,Plx,RUWE,Teff'},timeout=40).text
        G=[a for a in g.split('\n') if a and a[0]!='#'][3].split('\t');ra,de=float(G[0]),float(G[1])
        for c in('RAJ2000','DEJ2000','Tmag'):t[c]=pd.to_numeric(t[c],errors='coerce')
        s=3600*np.hypot((t.RAJ2000-ra)*np.cos(np.radians(de)),t.DEJ2000-de);i=s.idxmin();o=t.loc[i]
        return dict(hTIC=o.TIC.strip(),hT=o.Tmag,hR=str(o.Rad).strip(),hTeff=str(o.Teff).strip(),ds=round(s[i],1),ra=ra,dec=de,bprp=G[3].strip(),plx=G[4].strip(),ruwe=G[5].strip())
    except Exception as e:return dict(hTIC='?'+repr(e)[:60])
with cf.ThreadPoolExecutor(6) as e:T=list(e.map(f,d.itertuples()))
d=pd.concat([d.reset_index(drop=True),pd.DataFrame(T)],axis=1);d.to_pickle('w8/hosts.pkl');print(d.drop(columns=['ra0','dec0','ra','dec','t0','dur','host']).to_string())
