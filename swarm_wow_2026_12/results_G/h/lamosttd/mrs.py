import pickle,numpy as np,pandas as pd,time
N,o=pickle.load(open('mrs_3plus.pkl','rb'));ix={n:i for i,n in enumerate(N)}
P=lambda s:np.array([float(x) if x not in('','null') else -9999. for x in s.split(';')]) if s else np.array([])
ns=[];rows=[];V={}
for r in o:
    t,b,rr,br=[P(r[ix[k]]) for k in('t','b1','r1','br1')]
    if not(len(t)==len(b)==len(rr)==len(br)): ns.append(r[0]);continue
    ok=(b>-900)&(rr>-900)&(abs(b)<700)&(abs(b-rr)<12)
    if ok.sum()<3: continue
    t=t[ok]/1440.;v=(b[ok]+rr[ok])/2;d=(b-rr)[ok]
    nt=np.floor(t-0.2-8/24.+0.5).astype(int)  # night
    u,inv=np.unique(np.round(t-0.17).astype(int),return_inverse=True)
    n=len(u)
    if n<3: continue
    c=np.bincount(inv);m=np.array([np.median(v[inv==k]) for k in range(n)])
    s=np.array([v[inv==k].std() if c[k]>1 else np.nan for k in range(n)])
    dd=np.array([np.median(d[inv==k]) for k in range(n)])
    te=P(r[ix['teff']]);lg=P(r[ix['logg']]);fe=P(r[ix['feh']]);g=te>0
    rows.append((r[0],r[1],r[2],r[3],n,len(t),np.median(te[g]) if g.any() else np.nan,np.median(lg[g]) if g.any() else np.nan,np.median(fe[g]) if g.any() else np.nan,
      np.median(m),m.min(),m.max(),np.ptp(m),1.4826*np.median(abs(m-np.median(m))),m.std(),np.median(abs(dd-np.median(dd))),np.nanmedian(s) if (c>1).any() else np.nan,np.ptp(u)))
    V[r[0]]=(t,v,d)
D=pd.DataFrame(rows,columns='uid ra dec gp nn nexp teff logg feh vmed vmin vmax dv mad sd dmad intra span'.split())
print(len(o),len(ns),'mismatch',len(D));D.to_csv('mrs_sum.csv.gz',index=False);pickle.dump(V,open('mrs_v.pkl','wb'))
print(D.nn.describe());print(np.percentile(D.dv,[5,25,50,75,90,95,99,99.9]),np.percentile(D.sd,[5,25,50,75,90,95,99]))
for lo,hi in[(3,4),(5,8),(9,20),(21,99)]:
    q=D[D.nn.between(lo,hi)];print(lo,hi,len(q),[(k,(q.dv>k).sum()) for k in(20,40,60,100,150,200)])
