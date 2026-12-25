import numpy as np,pandas as pd,sys
nm=sys.argv[1]; me=int(sys.argv[2]); D=pd.read_pickle(f'cmp_{nm}.pkl'); nb=pd.read_csv(f'nb_{nm}.csv').set_index('source_id')
T=[float(x) for x in sys.argv[3].split(',')]; thr=float(sys.argv[4])
rows=[]; ev=[]; nt=0; sing=[]; ns=0
for s,d in D.items():
    d=d.assign(t=d.g_obs_time-1802.5).sort_values('t'); 
    for b in ('g','bp','rp'): m=np.nanmedian(d[b+'_flux']); d['d'+b]=(d[b+'_flux']/m-1)*100; d['e'+b]=d[b+'_flux_error']/m*100
    sc=1.48*np.nanmedian(abs(d.dg))
    r=[]
    for x in T:
        j=np.argmin(abs(d.t.values-x)); q=d.iloc[j]; r+= [q.dg,q.drp,q.dbp] if abs(q.t-x)<.01 else [np.nan]*3
    rows.append((s,nb.gmag[s],nb.r[s],sc,*r))
    if s==me: continue
    ns+=1; d=d[(d.eg<.4)]; nt+=len(d); t=d.t.values; g=d.dg.values; rp=d.drp.values
    low=(g<-thr)&(rp<-thr*.75)&(g>-60); sing+= [(s,round(a,3),round(b,2),round(c,2)) for a,b,c in zip(t[low],g[low],rp[low])]
    for i in range(len(t)-1):
        if low[i] and low[i+1] and t[i+1]-t[i]<.3: ev.append((s,round(nb.gmag[s],1),round(sc,2),round(t[i],3),round(g[i],2),round(g[i+1],2),round(rp[i],2),round(rp[i+1],2)))
r=pd.DataFrame(rows,columns=['id','G','r','sc']+[f'{b}{k}' for k in range(len(T)) for b in ('g','rp','bp')])
o=r[r.id!=me]; print('target',r[r.id==me].round(2).to_string())
for c in r.columns[4:]: v=o[c].dropna(); print(c,'n',len(v),'median %.2f mad %.2f min %.2f max %.2f'%(v.median(),1.48*np.median(abs(v-v.median())),v.min(),v.max()),'n below -1.2%:',(v<-1.2).sum())
print('stars',ns,'visits',nt,'single low visits (G and RP)',len(sing),'on',len(set(a[0] for a in sing)),'stars'); print('low pairs',len(ev),'on',len(set(a[0] for a in ev)),'stars'); print(*ev[:40],sep='\n')
