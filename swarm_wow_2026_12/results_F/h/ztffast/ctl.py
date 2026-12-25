from per import *; import time
js=json.load(open('j1539.json')); r=prep(js,234.884,50.4609)
for b,(t,f,e) in r.items():
    a=time.time(); F,P=ls(t,f,e); i=P.argmax(); print(b,len(t),1440/F[i],P[i]*len(t)/2,'dt',time.time()-a,len(F))
    # flash clusters / cadence nights
    n,c=np.unique(np.floor(t),return_counts=True); print('max/night',c.max(),(c>20).sum())
