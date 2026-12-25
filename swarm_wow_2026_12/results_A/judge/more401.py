import numpy as np,pandas as pd
D=pd.read_pickle('cmp_401.pkl'); me=6160407798952103936
N={}
for s,d in D.items():
    d=d.assign(t=d.g_obs_time-1802.5).sort_values('t').reset_index(drop=True)
    for b in ('g','bp','rp'): m=np.nanmedian(d[b+'_flux']); d['d'+b]=(d[b+'_flux']/m-1)*100; d['e'+b]=d[b+'_flux_error']/m*100
    N[s]=d
d=N[me]; print(d[['t','dg','eg','dbp','drp','g_n_obs']].round(2).to_string())
# fast recoveries: change >=1.3% in G and RP between consecutive visits <0.2 d
q=[]; n=0; nst=0
for s,x in N.items():
    if s==me: continue
    sc=1.48*np.nanmedian(abs(x.dg)); 
    if sc>.5: continue
    nst+=1; x=x[x.eg<.4]; t=x.t.values; g=x.dg.values; r=x.drp.values
    for i in range(len(t)-1):
        if t[i+1]-t[i]<.2:
            n+=1
            if abs(g[i+1]-g[i])>1.2 and abs(r[i+1]-r[i])>.8 and (g[i+1]-g[i])*(r[i+1]-r[i])>0: q.append((s,round(sc,2),round(t[i],3),round(g[i],2),round(g[i+1],2),round(r[i],2),round(r[i+1],2)))
print('quiet stars',nst,'close visit pairs',n,'fast G+RP jumps like the target',len(q)); print(*q,sep='\n')
# comparison medians at the target's other low times
for T in (21.187,48.677,48.751,72.427,72.501):
    v=[x.dg.values[np.argmin(abs(x.t.values-T))] for s,x in N.items() if s!=me and min(abs(x.t.values-T))<.01]; print(T,'comparison n',len(v),'median %.2f'%np.nanmedian(v) if v else '')
