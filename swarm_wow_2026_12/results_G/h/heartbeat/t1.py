from scan import *
import re
c=pd.read_csv('lit/2611.37910v1/ancillary_file/heartbeat_full_catalog.csv')
print(c[['tic_id','P_days','e','omega_deg','i_deg','T0','sector']].describe().to_string())
c=c[(c.P_days>8)&(c.e>.45)].head(4)
for r in c.itertuples():
    s=requests.get('https://mast.stsci.edu/api/v0/invoke',params={'request':json.dumps({"service":"Mast.Catalogs.Filtered.Tic","format":"json","params":{"columns":"ID,ra,dec,Tmag,GAIA","filters":[{"paramName":"ID","values":[str(r.tic_id)]}]}})}).json()['data'][0]
    sec=sectors(s['ra'],s['dec']);m,g=load(int(r.tic_id),sec,4);p=prep(g)
    ph,d,co,rc=scan(p,r.P_days,r.e,r.T0%r.P_days+2000//r.P_days*r.P_days)
    k=d.argmax();print(r.tic_id,s['Tmag'],r.P_days,r.e,r.T0,r.omega_deg,sec,[x['sector'] for x in g],'best',d[k],ph[k],'med',np.median(d),rc,co[k])
