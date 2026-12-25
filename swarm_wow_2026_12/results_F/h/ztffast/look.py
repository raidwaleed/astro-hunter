import sys,search;from search import *
search.F0,search.F1=1.0,300.; search.OS=3
sid,ra,dec=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
js=json.load(gzip.open(f'lc/{sid}.json.gz'));r={b:v for b,v in prep(js,ra,dec).items() if b in('zg','zr') and len(v[0])>30}
F,S,per=specs(r); X=S.copy(); print(sid,{b:len(v[0]) for b,v in r.items()},{b:round(float(np.std(v[1])),3) for b,v in r.items()})
for i in range(14):
    j=int(X.argmax()); print(f'f={F[j]:.5f} P={1440/F[j]:.5f}min S={X[j]:.1f}',{b:round(float(p[j]),1) for b,p in per.items()}); X[abs(F-F[j])<0.02]=0
for b,p in per.items(): j=p.argmax(); print(b,'own peak',1440/F[j],F[j],p[j])
print('nights>15',{b:int((np.unique(np.floor(v[0]),return_counts=True)[1]>15).sum()) for b,v in r.items()})
if len(sys.argv)>4:
    f=float(sys.argv[4])
    for b,(t,y,e) in r.items():
        ph=(t*f)%1; print(b,[(round(float(np.median(y[(ph>=k/12)&(ph<(k+1)/12)])),3),round(float(1.25*np.std(y[(ph>=k/12)&(ph<(k+1)/12)])/np.sqrt(((ph>=k/12)&(ph<(k+1)/12)).sum())),3)) for k in range(12)])
