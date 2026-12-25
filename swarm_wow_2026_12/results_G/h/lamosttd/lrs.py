import pickle,numpy as np,pandas as pd
N,o=pickle.load(open('lrs_3plus.pkl','rb'));ix={n:i for i,n in enumerate(N)}
P=lambda s:np.array([float(x) if x not in('','null') else -9999. for x in s.split(';')]) if s else np.array([])
rows=[];V={}
for r in o:
    t,v,z,te,lg=[P(r[ix[k]]) for k in('t','rv','z','teff','logg')]
    if not(len(t)==len(v)==len(z)): continue
    zz=z*299792.458
    use=np.where((v>-900)&(abs(v)<700),v,np.nan); ok=np.isfinite(use)
    okz=(z>-0.0024)&(z<0.0024)
    if ok.sum()>=3: k=ok;x=v[ok];src='rv'
    elif okz.sum()>=3 and ok.sum()==0: k=okz;x=zz[okz];src='z'
    else: continue
    tt=t[k]/1440.; g=te>0
    rows.append((r[0],r[1],r[2],r[3],len(x),len(set(np.round(tt-.17))),src,np.median(te[g]) if g.any() else np.nan,np.median(lg[g]) if g.any() else np.nan,np.median(x),x.min(),x.max(),np.ptp(x),1.4826*np.median(abs(x-np.median(x))),x.std(),np.ptp(tt)))
    if np.ptp(x)>40:V[r[0]]=(tt,x,np.array(r[ix['obsid']].split(';')))
D=pd.DataFrame(rows,columns='uid ra dec gp n nn src teff logg vmed vmin vmax dv mad sd span'.split())
D.to_csv('lrs_sum.csv.gz',index=False);pickle.dump(V,open('lrs_v.pkl','wb'))
for s,q in D.groupby('src'):
    print(s,len(q),np.percentile(q.dv,[25,50,75,90,95,99,99.9]),[(k,(q.dv>k).sum()) for k in(40,60,100,200,300)])
