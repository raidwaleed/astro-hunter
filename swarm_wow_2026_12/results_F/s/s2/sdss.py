import pandas as pd,numpy as np,requests,io,time
b=pd.read_csv('blue.csv');T=1734533812483812736
c=b[b.g.between(13.9,14.7)&(b.bp_rp<-.25)&(b.dec>-15)];c=pd.concat([b[b.source_id==T],c[c.source_id!=T].sample(min(160,len(c)),random_state=1)])
R=[]
for k in range(0,len(c),20):
    for r in c.iloc[k:k+20].itertuples():
        d=.0006
        q=f"select top 1 p.mjd,p.psfmag_u u,p.psfmag_g g,p.psfmag_r r from photoobjall p where p.mode=1 and p.ra between {r.ra-d/np.cos(np.radians(r.dec))} and {r.ra+d/np.cos(np.radians(r.dec))} and p.dec between {r.dec-d} and {r.dec+d}"
        try:
            t=requests.get('https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch',params=dict(cmd=q,format='csv'),timeout=30).text.split('\n')
            v=[float(x) for x in t[2].split(',')]
        except Exception: continue
        try:
            p=requests.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv',params=dict(ra=r.ra,dec=r.dec,radius=.0008,columns='[gMeanPSFMag,rMeanPSFMag,nDetections]'),timeout=30);P=pd.read_csv(io.StringIO(p.text)).sort_values('nDetections').iloc[-1]
        except Exception: continue
        R.append(dict(id=r.source_id,bprp=r.bp_rp,G=r.g,mjd=v[0],su=v[1],sg=v[2],sr=v[3],pg=P.gMeanPSFMag,pr=P.rMeanPSFMag));pd.DataFrame(R).to_csv('sdss.csv',index=False)
print('done')
