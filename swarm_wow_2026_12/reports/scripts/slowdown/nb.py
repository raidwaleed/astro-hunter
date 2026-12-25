import requests,io,numpy as np,pandas as pd,os
from concurrent.futures import ThreadPoolExecutor as T
if not os.path.exists('nb/list.csv'):
    q="select top 14 source_id,ra,dec,phot_g_mean_mag,bp_rp from gaiadr3.gaia_source where ra between 313.09 and 313.42 and dec between 4.01 and 4.34 and phot_bp_mean_mag between 13.7 and 14.7 and ruwe<1.2 order by bp_rp"
    r=requests.get("https://gea.esac.esa.int/tap-server/tap/sync",params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=45); open('nb/list.csv','w').write(r.text)
L=pd.read_csv('nb/list.csv')
def g(a):
    i,b,ra,de=a; f=f'nb/{i}_{b}.csv'
    if not os.path.exists(f) or os.path.getsize(f)<500:
        try: r=requests.get(f"https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE {ra} {de} 0.0004&BANDNAME={b}&FORMAT=csv",timeout=90); open(f,'w').write(r.text if r.ok else '')
        except Exception as e: open(f,'w').write('')
    return f
J=[(i,b,ra,de) for i,(ra,de) in enumerate(zip(L.ra,L.dec)) for b in 'gr']
with T(2) as p: F=list(p.map(g,J))
for b in 'gr':
    S=[]
    for i in range(len(L)):
        f=f'nb/{i}_{b}.csv'
        if os.path.getsize(f)<500: continue
        d=pd.read_csv(f); d=d[(d.catflags==0)&(d.magerr<.05)]; 
        if len(d)<100: continue
        d=d[d.oid==d.oid.value_counts().index[0]]; y=2018+(d.mjd-58119)/365.25; k=abs(d.mag-d.mag.median())<.12; s,c=np.polyfit(y[k]-2022,d.mag[k],1,cov=True); S.append((1e3*s[0],1e3*np.sqrt(c[0,0]),L.bp_rp[i],d.mag.median(),k.sum()))
    S=np.array(S); print(b,len(S),'neighbours: median slope %.1f, scatter %.1f mmag/yr'%(np.median(S[:,0]),1.4826*np.median(abs(S[:,0]-np.median(S[:,0])))),'all:',np.round(S[:,0],1))
