import pandas as pd,numpy as np
d=pd.read_parquet('sd_00.parquet');T=1734533812483812736;o=[];bad=0
for i,g in d.groupby('source_id'):
    r=[i,g.g_mag.median()]
    for c in('g_mag','bp_mag','rp_mag'):
        t=g.g_obs_time.values.astype(float)/365.25-7.4;m=g[c].values.astype(float);k=np.isfinite(t)&np.isfinite(m);t,m=t[k],m[k]
        for _ in range(4):
            if len(t)<12: break
            x=m-np.polyval(np.polyfit(t,m,1),t);x-=np.median(x);s=1.4826*np.median(abs(x));q=abs(x)<=4*s+1e-4;t,m=t[q],m[q]
        if len(t)<12: r+=[np.nan,np.nan];continue
        p,C=np.polyfit(t,m,1,cov=True);r+=[1e3*p[0],1e3*C[0,0]**.5]
    o.append(r+[len(t)])
o=pd.DataFrame(o,columns='id G sg eg sb eb sr er n'.split());x=o[o.id!=T].dropna();print(o[o.id==T].round(2).to_string());print('comparison stars',len(x),'dropped',len(o)-1-len(x))
for c in('sg','sb','sr'): v=x[c];a=o[o.id==T][c].iloc[0];print(c,'median %.2f robust sigma %.2f'%(v.median(),1.4826*(v-v.median()).abs().median()),'n>=target',(v>=a).sum(),'n<=-target',(v<=-a).sum(),np.sort(v)[-6:].round(1))
