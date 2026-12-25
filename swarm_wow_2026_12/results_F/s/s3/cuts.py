import requests,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
A='https://api.lsst.fink-portal.org/api/v1/cutouts'
fig,ax=plt.subplots(3,6,figsize=(15,8)); 
d=pd.read_pickle('d_170587117094174806.pkl')
for j,v in enumerate([2026062500648,2026070800533,2026071100895,2026111000356,2026111300374,2026121400130]):
    s=d[d.visit==v].iloc[0]
    try:
        r=requests.post(A,json={'diaSourceId':str(s.diaSourceId),'kind':'All','output-format':'array'},timeout=40).json()
        r=r[0] if isinstance(r,list) else r
        for i,k in enumerate(('Science','Template','Difference')):
            kk=[x for x in r if k in x][0]; a=np.array(r[kk],float); a=a[0] if a.ndim==3 else a
            m=np.nanmedian(a); sd=1.48*np.nanmedian(abs(a-m)); ax[i,j].imshow(a,vmin=m-2*sd,vmax=m+8*sd,cmap='gray',origin='lower'); ax[i,j].set_title(f'{k} {s.band} {s.mjd:.0f}')
    except Exception as e: print(v,str(e)[:200],str(r)[:200])
plt.savefig('cuts.png',dpi=60)
