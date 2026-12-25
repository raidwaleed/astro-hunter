import sys,requests,re,json,pandas as pd
from astropy.io.votable import parse_single_table
import io
from fit import *
des=sys.argv[1];f=fit(load(des));X=cl(f,40,infl=False)
def track(jds):
    O,tt=obspos(np.array(jds),'W84');return np.array([np.array(predict(x,f['ep'],O,tt)) for x in X])
al=[]
yrs=[float(y) for y in sys.argv[2].split(',')]
for y in yrs:
    for m in (0.12,0.29,0.42):
        jd=Time(y+m,format='jyear').jd;P=track([jd]);ra,de=P[0,0,0],P[0,1,0]
        for k in range(3):
            try:
                r=requests.get('https://datalab.noirlab.edu/sia/calibrated_all',params={'POS':f'{ra:.4f},{de:.4f}','SIZE':'0.35','VERB':'2','FORMAT':'ALL'},timeout=40);break
            except Exception as ex: r=None
        if r is None or r.status_code!=200: print('fail',y,m);continue
        T=parse_single_table(io.BytesIO(r.content)).to_table(use_names_over_ids=True).to_pandas()
        T['nq']=f'{y+m:.2f}';al.append(T);print(y+m,len(T),flush=True)
pd.concat(al).to_pickle(f'raw_{sys.argv[2]}.pkl')
d=pd.concat(al).drop_duplicates('access_url')
for c_ in ('mjd_obs','exptime','s_ra','s_dec'): d[c_]=pd.to_numeric(d[c_],errors='coerce')
d=d[(d.mjd_obs>50000)&(d.exptime.astype(float)>=30)&d.prodtype.astype(str).str.contains('image')].reset_index(drop=True)
d["mjd_obs"]=np.where(d.mjd_obs>2400000,d.mjd_obs-2400000.5,d.mjd_obs);print("mjd range",d.mjd_obs.min(),d.mjd_obs.max(),flush=True);d=d[(d.mjd_obs>51000)&(d.mjd_obs<61500)].reset_index(drop=True)
P=track(d.mjd_obs.values.astype(float)+2400000.5)
c=np.cos(np.radians(d.s_dec.astype(float)))
d['sep']=np.hypot((np.median(P[:,0],0)-d.s_ra.astype(float))*c,np.median(P[:,1],0)-d.s_dec.astype(float))
d['pra'],d['pde']=P[0,0],P[0,1];d['sig']=np.hypot(P[:,0].std(0)*c,P[:,1].std(0))*3600
d.to_pickle(f'sia_{des.replace(" ","")}.pkl')
z=d[d.sep<1.1].sort_values('mjd_obs');print(len(d),len(z));print(z[['date_obs','instrument_name','obs_bandpass','exptime','proctype','s_ra','s_dec','s_fov','sep','sig','pra','pde']].drop_duplicates(['date_obs']).to_string(index=False)[:7000])
