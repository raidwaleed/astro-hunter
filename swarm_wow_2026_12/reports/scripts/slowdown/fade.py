import numpy as np,pandas as pd,re,os
for b,f in(('g','ztf_fade.csv'),('r','ztf_fader.csv')):
    if not os.path.exists(f) or os.path.getsize(f)<500: print(b,'missing'); continue
    d=pd.read_csv(f); d=d[(d.catflags==0)&(d.magerr<.05)]; d['yr']=2018+(d.mjd-58119)/365.25
    for o,q in d.groupby('oid'):
        if len(q)<40: continue
        m=q.mag.median(); q=q[abs(q.mag-m)<.12]; yb=q.groupby(np.floor(q.yr)).mag.agg(['median','count']); p,cv=np.polyfit(q.yr-2022,q.mag,1,cov=True); print('ZTF',b,o,len(q),'slope %.1f +- %.1f mmag/yr'%(1e3*p[0],1e3*np.sqrt(cv[0,0])),' yearly:',' '.join('%d:%.3f'%(a,v) for a,v in yb['median'].items()))
rows=[]; ds=0
for l in open('asas3.txt'):
    if l.startswith('#'): 
        if 'dataset' in l and '=' in l: ds+=1
        continue
    p=l.split()
    if len(p)>10:
        try: rows.append((ds,float(p[0])+2450000,float(p[1]),float(p[6]),p[11],p[2],p[7]))
        except Exception as e: pass
a=pd.DataFrame(rows,columns='ds hjd m1 e1 g m2 e2'.split()); print('ASAS rows',len(a),a.g.value_counts().to_dict())
q=a[a.g.isin(['A','B'])&(a.m1<20)]; q=q.assign(yr=2000+(q.hjd-2451544.5)/365.25)
if len(q)>10:
    for y,z in q.groupby(np.floor(q.yr)): print('ASAS V',int(y),len(z),'%.3f +- %.3f'%(z.m1.median(),1.25*z.m1.std()/np.sqrt(len(z))))
