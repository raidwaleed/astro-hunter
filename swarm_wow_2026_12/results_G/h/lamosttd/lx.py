import pickle,numpy as np,pandas as pd
D=pd.read_csv('lrs_sum.csv.gz');V=pickle.load(open('lrs_v.pkl','rb'))
print(D.src.value_counts().to_dict())
q=D[(D.dv>130)&(D.nn>=3)]
R=[]
for r in q.itertuples():
    t,x,o=V[r.uid];y=np.sort(x);d2=np.ptp(np.delete(x,abs(x-np.median(x)).argmax()))
    R.append(d2)
q=q.assign(dv2=R).sort_values('dv2',ascending=False);q.to_csv('lrs_big.csv',index=False)
print(len(q),(q.dv2>80).sum())
for r in q[q.dv2>80].head(75).itertuples():
    t,x,o=V[r.uid];print(r.uid,r.gp,round(r.ra,3),round(r.dec,3),r.src,r.teff,r.logg,list(zip(np.round(t-55000,2).tolist(),x.round().astype(int).tolist()))[:14])
