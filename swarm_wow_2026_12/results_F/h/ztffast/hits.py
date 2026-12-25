import sys,search; from search import *; import pandas as pd
search.F0,search.F1=0.3,300.
D=pd.concat([pd.read_csv(f) for f in('A_per.csv','T_per.csv')]); t=pd.concat([pd.read_csv('targets.csv')]);D=D.merge(t,left_on='sid',right_on='source_id')
D=D[(D.S>21.5)|((D.nb==1)&(D.S>18))]
old=pd.read_csv('hits.csv') if os.path.exists('hits.csv') else None
O=[] if old is None else old.to_dict('records'); done={o['sid'] for o in O}
for r in D.itertuples():
    if r.sid in done: continue
    x={b:v for b,v in prep(json.load(gzip.open(f'lc/{r.sid}.json.gz')),r.ra,r.dec).items() if b in('zg','zr') and len(v[0])>=60}
    F,S,per=specs(x); S[abs(F-np.round(F*0.99726957)/0.99726957)<0.004]=0; j=int(S.argmax()); hi=F>22; k=int(np.where(hi,S,0).argmax())
    O.append(dict(sid=r.sid,ra=r.ra,dec=r.dec,G=r.Gmag,bprp=r.bprp,MG=r.MG,ex=r.ex,Ptop=1440/F[j],Stop=float(S[j]),Phi=1440/F[k],Shi=float(S[k]),Pg=float(per['zg'][k]) if 'zg' in per else np.nan,Pr=float(per['zr'][k]) if 'zr' in per else np.nan))
    pd.DataFrame(O).to_csv('hits.csv',index=False)
h=pd.DataFrame(O); g=pd.read_csv('gaia_st.csv').drop_duplicates('source_id'); h=h.merge(g[['source_id','frequency']],left_on='sid',right_on='source_id',how='left'); h['Pgaia']=1440/h.frequency
k=h[(h.Shi>0.8*h.Stop)]; print(len(h),len(k)); print(k.drop(columns=['source_id','frequency']).round(3).sort_values('Shi').to_string())
