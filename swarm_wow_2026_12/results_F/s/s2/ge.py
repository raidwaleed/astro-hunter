import zipfile,io,glob,pandas as pd,numpy as np
b=pd.read_csv('blue.csv');m=pd.read_csv('map.csv');mm=dict(zip(m.source_id,m.dr3_source_id));b=b.set_index('source_id')
from a2 import *
R=[]
for f in glob.glob('ep_*.bin'):
    r=open(f,'rb').read()
    fs=[(n,zipfile.ZipFile(io.BytesIO(r)).read(n)) for n in zipfile.ZipFile(io.BytesIO(r)).namelist()] if r[:2]==b'PK' else [('x',r)]
    for n,x in fs:
        D=pd.read_csv(io.BytesIO(x),comment='#',low_memory=False)
        for sid,d in D.groupby('source_id'):
            o=dict(id=sid)
            for c in('g','bp','rp'):
                t=2010+d[c+'_obs_time']/365.25;v=d[c+'_mag'];k=v.notna()&t.notna()&(d[c+'_flux_over_error']>20)
                t,v=t[k].values,v[k].values
                if len(t)<15: continue
                q=abs(v-np.median(v))<max(5*1.483*np.median(abs(v-np.median(v))),.02)
                t,v=t[q],v[q];p,cv=np.polyfit(t-2017,v,1,cov=True);o[c]=p[1];o['s'+c]=p[0]*1000;o['e'+c]=cv[0,0]**.5*1000;o['rms'+c]=np.std(v-np.polyval(p,t-2017))*1000;o['n'+c]=len(t);o['t0']=t.min();o['t1']=t.max()
            R.append(o)
R=pd.DataFrame(R).drop_duplicates('id');R['bprp']=R.bp-R.rp;R.to_csv('gaia_trend.csv',index=False)
T=1734533812483812736;S=[T,6033785806546839936,5698817012142459136]
print(R[R.id.isin(S)].round(3).T.to_string())
c=R[~R.id.isin(S)];t=R[R.id==T].iloc[0]
for k in('sg','sbp','srp','rmsg'):
    x=c[k].dropna();print(k,'target %.2f'%t[k],'comp N',len(x),'med %.2f sig %.2f'%(x.median(),1.483*np.median(abs(x-x.median()))),'n>=target',(x>=t[k]).sum(),'n|x|>=',(abs(x)>=abs(t[k])).sum())
print(c.sort_values('sg').iloc[-8:].round(2)[['id','g','bprp','sg','eg','sbp','srp','rmsg']].to_string())
