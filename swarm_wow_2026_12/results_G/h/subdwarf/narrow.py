# narrow dip (or, null: narrow brightening) in the fold after a 3-harmonic model
import pandas as pd,numpy as np
r=pd.read_pickle('ranked2.pkl')
def f(p,sg,esc):
    p=np.array(p,float);n=len(p);x=np.arange(n)/n;A=np.column_stack([np.ones(n)]+[g(2*np.pi*k*x) for k in(1,2,3) for g in(np.sin,np.cos)]);ok=np.isfinite(p)
    if ok.sum()<15:return 0,0,0
    w=ok.copy()
    for _ in range(4):
        c=np.linalg.lstsq(A[w],p[w],rcond=None)[0];e=sg*(p-A@c);s=1.4826*np.median(abs(e[ok]-np.median(e[ok])));w=ok&(e>-3*s)&(e<4*s)
    b=(-(e+np.roll(e,1))/2);j=np.nanargmax(b);return b[j]/s*1.41,b[j],-np.nanmin(e)
for sg,t in((1,'d'),(-1,'u')):
    q=np.array([f(p,sg,e) for p,e in zip(r.prof,r.esc)]);r[t+'n']=q[:,0];r[t+'a']=q[:,1]
r.to_pickle('ranked3.pkl')
for th in(8,10,12,15,20):print(th,'dips',((r.dn_ if 'dn_' in r else r.dn*0+0)>1e9).sum() if 0 else (r['dn'].iloc[0]*0+ (r['dn']*0+r[('d'+'n')]>th).sum()),'brightenings',(r.un>th).sum())
kn=r.vtype.fillna('').str.contains('^E|CV|NL|UG|RR|WD|EW|HW')|r.btype.fillna('').str.contains('HW Vir|ecl|Ecl|EB|CV')
print('controls EA/HW dn>8:',(r[r.vtype.fillna('').str.contains('EA/HW')]['dn']>8).sum())
c=r[~kn&(r['dn']>8)&(r.da<.08)].sort_values('dn',ascending=False)
print(len(c));print(c[['tic','Name','SpClass','G','BP-RP','GMAG','crowd','ps','p_ps','a1','a2','da','dn','un','vtype','vper']].head(60).round(4).to_string())
