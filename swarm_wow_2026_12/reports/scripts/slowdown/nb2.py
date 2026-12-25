import numpy as np,pandas as pd,os
L=pd.read_csv('nb/list.csv'); 
for b,tf in(('g','ztf_fade.csv'),('r','ztf_fader.csv')):
    S=[]; Y={}
    for i in range(len(L)):
        f=f'nb/{i}_{b}.csv'
        if not os.path.exists(f) or os.path.getsize(f)<500: continue
        tgt=np.hypot(L.ra[i]-313.25433,L.dec[i]-4.17639)*3600<3; d=pd.read_csv(f); d=d[(d.catflags==0)&(d.magerr<.05)]
        if len(d)<100: continue
        d=d[d.oid==d.oid.value_counts().index[0]]; y=2018+(d.mjd-58119)/365.25; k=abs(d.mag-d.mag.median())<.12; s,c=np.polyfit(y[k]-2022,d.mag[k],1,cov=True)
        yr=d.mag[k].groupby(np.floor(y[k])).median(); yr=yr-yr.median()
        if tgt: T=(1e3*s[0],1e3*np.sqrt(c[0,0]),d.oid.iloc[0],yr); continue
        S.append((1e3*s[0],1e3*np.sqrt(c[0,0]),L.bp_rp[i],d.mag.median(),k.sum(),d.oid.iloc[0])); Y[i]=yr
    S=np.array(S,float); md=np.median(S[:,0]); print(b,'target %.1f+-%.1f | %d neighbours median %.1f, scatter %.1f, range %.1f to %.1f mmag/yr; colours %.2f-%.2f'%(T[0],T[1],len(S),md,1.4826*np.median(abs(S[:,0]-md)),S[:,0].min(),S[:,0].max(),S[:,2].min(),S[:,2].max()))
    com=pd.DataFrame(Y).median(axis=1); q=(T[3]-com); s,c=np.polyfit(q.index.values-2022,q.values,1,cov=True); print('  yearly, neighbours removed:',' '.join('%d:%+.3f'%a for a in q.items()),' slope %.1f+-%.1f'%(1e3*s[0],1e3*np.sqrt(c[0,0])))
