import pandas as pd,glob,zipfile,numpy as np
L=[]
for f in sorted(glob.glob('dl/snm/*.zip')):
    z=zipfile.ZipFile(f); n=[x for x in z.namelist() if x.lower().endswith('.csv')][0]
    c=pd.read_csv(z.open(n),usecols=lambda x:x.strip() in('_sol','_ID1','_ra_t','_dc_t','_vg','_q','_e','_peri','_node','_incl','_stream','_mjd','_Qo','_dv12%'),low_memory=False)
    c['yr']=int(n[3:7]) if n[3:7].isdigit() else int(f[-9:-5]); L.append(c)
d=pd.concat(L); d=d[d._ID1.astype(str).str.contains('UNIFIED')]
for k in d.columns:
    if k not in('_ID1','_stream'): d[k]=pd.to_numeric(d[k],errors='coerce')
e=np.radians(23.4392911);a,b=np.radians(d._ra_t),np.radians(d._dc_t);x,y,z=np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)
lam=np.degrees(np.arctan2(y*np.cos(e)+z*np.sin(e),x)); d['bet']=np.degrees(np.arcsin((-y*np.sin(e)+z*np.cos(e)).clip(-1,1))); d['scl']=(lam-d._sol)%360
d=d.rename(columns={'_sol':'sol','_vg':'vg'}).drop(columns='_ID1'); d['_stream']=d._stream.astype(str); d.to_parquet('snm.parquet'); print(len(d),d.groupby('yr').size().to_dict())
