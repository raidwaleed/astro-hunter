import numpy as np,pandas as pd
# how often do ordinary quiet stars show two consecutive low visits in G and RP (>=1.2 %, >=0.9 %) within 0.3 d ?
for nm,me in (('401',6160407798952103936),('324',5815798864595126912),('253',6061439039372024320)):
    D=pd.read_pickle(f'judge_A/cmp_{nm}.pkl'); ns=nv=0; hit=[]
    for s,d in D.items():
        if s==me or d is None or len(d)<20: continue
        d=d.assign(t=d.g_obs_time-1802.5).sort_values('t'); g=(d.g_flux/np.nanmedian(d.g_flux)-1).values*100; r=(d.rp_flux/np.nanmedian(d.rp_flux)-1).values*100; e=(d.g_flux_error/d.g_flux).values*100
        if 1.48*np.nanmedian(abs(g))>.5: continue
        k=e<.4; t=d.t.values[k]; g=g[k]; r=r[k]; ns+=1; nv+=len(t)
        hit+=[(s,round(t[i],2),round(g[i],2),round(g[i+1],2)) for i in range(len(t)-1) if t[i+1]-t[i]<.3 and max(g[i],g[i+1])<-1.2 and max(r[i],r[i+1])<-.9]
    print(nm,'quiet stars',ns,'visits',nv,'low pairs',len(hit),hit[:6])
