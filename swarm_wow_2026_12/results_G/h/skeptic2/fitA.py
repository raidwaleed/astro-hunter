import numpy as np,pandas as pd,ast,re
from scipy.optimize import least_squares
from astropy.time import Time; from astropy.coordinates import SkyCoord,EarthLocation; import astropy.units as u
e=pd.read_csv('ea.bin')
def arr(s): return np.array([{'true':1.,'false':0.,'null':np.nan,'':np.nan,'NaN':np.nan}.get(x.strip(),None) if x.strip() in('true','false','null','','NaN') else float(x) for x in s.strip('()').split(',')])
R=[]
for r in e.itertuples():
    t,x,s,a,ok=[arr(getattr(r,c)) for c in('obs_time_tcb','centroid_pos_al','centroid_pos_error_al','scan_pos_angle','used_by_agis_al')]
    g=(ok==1)&np.isfinite(x+s+a)
    if g.sum()<3: continue
    x_,s_=x[g],s[g]; m=np.median(x_); k=abs(x_-m)<4*max(.08,1.48*np.median(abs(x_-m))); w=1/(s_[k]**2+.02**2)
    R.append((t[g][k].mean()/86400e9+55197-2457936.875+2400000.5, (w*x_[k]).sum()/w.sum(), max(w.sum()**-.5,x_[k].std()/k.sum()**.5), np.radians(a[g][k].mean()), r.parallax_factor_al, k.sum()))
A=np.array(R); t,x,s,a,pf,_=A.T; 
if t.mean()<-1e5: raise SystemExit(t)
print('transits',len(t),'t range d rel J2017.5',t.min(),t.max(),'median err',np.median(s))
yr=t/365.25; B=np.c_[np.sin(a),np.cos(a),yr*np.sin(a),yr*np.cos(a),pf]
def lin(M,s): 
    c=np.linalg.lstsq(M/s[:,None],x/s,rcond=None)[0]; return c,np.sum(((x-M@c)/s)**2)
s0=np.hypot(s,.02)
print('5p chi2',lin(B,s0)[1],'plx',lin(B,s0)[0][4])
P=1/np.linspace(1/1500,1/3,60000); 
def cc(p): z=2*np.pi*t/p; return lin(np.c_[B,np.c_[np.cos(z),np.sin(z)].repeat(2,1)*np.c_[np.sin(a),np.cos(a),np.sin(a),np.cos(a)]],s0)[1]
ch=np.array([cc(p) for p in P]); o=np.argsort(ch); pk=[]
for i in o:
    if all(abs(P[i]/P[j]-1)>.02 for j in pk): pk.append(i)
    if len(pk)==5: break
print('blind astrometric peaks (3-1500 d)',[(round(P[i],2),round(ch[i],1)) for i in pk])
# RVs from catalogue: LASP zero-pt corrected (rv_b1, rv_r1) per night
l=pd.read_csv('lam_A_1.csv'); l=l[l.gaia_source_id.astype(str).str.contains('120581932685904128')]
print('LAMOST rows',len(l),l.coadd.value_counts().to_dict(),'dup obsid',l.obsid.nunique())
l=l[l.coadd==0]; l=l.replace(-9999,np.nan)
loc=EarthLocation.from_geodetic(117.57,40.39,960); sc=SkyCoord(52.01533*u.deg,29.47381*u.deg)
tm=Time(l.lmjm/1440-8/24,format='mjd',scale='utc',location=loc); l['b']=(tm.tdb+tm.light_travel_time(sc)).mjd-(2457936.875-2400000.5)
V=[]
for n,q in l.groupby('mjd'):
    bl,re_=q.rv_b1.dropna(),q.rv_r1.dropna(); v=np.r_[bl,re_]; vv=[np.median(z) for z in(bl,re_) if len(z)]
    if not vv: continue
    V.append((q.b.mean(),np.mean(vv),max(.7,np.ptp(vv)/2 if len(vv)>1 else 1),np.median(bl) if len(bl) else np.nan,np.median(re_) if len(re_) else np.nan,len(q)))
V=np.array(V); print(np.round(V,2)); tv,v,sv=V.T[:3]
def kep(t,P,e,tp):
    M=np.mod(2*np.pi*(t-tp)/P,2*np.pi); E=M+e*np.sin(M)
    for _ in range(30): E-= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def rvp(p):
    h,k=0,0; z=2*np.pi*tv/p; M=np.c_[np.ones(len(tv)),np.cos(z),np.sin(z)]/sv[:,None]; c=np.linalg.lstsq(M,v/sv,rcond=None)[0]; return np.sum((v/sv-M@c)**2)
cr=np.array([rvp(p) for p in P]); o=np.argsort(cr); pk=[]
for i in o:
    if all(abs(P[i]/P[j]-1)>.02 for j in pk): pk.append(i)
    if len(pk)==5: break
print('RV circular peaks',[(round(P[i],2),round(cr[i],1)) for i in pk],'const chi2',rvp(1e9))
def res(p,full=False,ja=.02):
    P_,ec,tp,w,ci,Om,a1,al,plx,g,x0,y0,mx,my=p; si=np.sqrt(1-ci**2); E=kep(t,P_,ec,tp); X=np.cos(E)-ec;Y=np.sqrt(1-ec*ec)*np.sin(E); r=a1*al*plx
    Am=r*(np.cos(w)*np.cos(Om)-np.sin(w)*np.sin(Om)*ci);Bm=r*(np.cos(w)*np.sin(Om)+np.sin(w)*np.cos(Om)*ci);F=r*(-np.sin(w)*np.cos(Om)-np.cos(w)*np.sin(Om)*ci);G=r*(-np.sin(w)*np.sin(Om)+np.cos(w)*np.cos(Om)*ci)
    m=(x0+mx*yr+Bm*X+G*Y)*np.sin(a)+(y0+my*yr+Am*X+F*Y)*np.cos(a)+plx*pf
    E=kep(tv,P_,ec,tp); nu=2*np.arctan2(np.sqrt(1+ec)*np.sin(E/2),np.sqrt(1-ec)*np.cos(E/2)); K=a1*149597870.7*2*np.pi/(P_*86400)*si/np.sqrt(1-ec*ec)
    mv=g+K*(np.cos(nu+w)+ec*np.cos(w))
    if full: return x-m,v-mv,K
    return np.r_[(x-m)/np.hypot(s,ja),(v-mv)/sv]
best=None; c5=lin(B,s0)[0]
for tp in np.arange(0,130,26):
  for w in(0,2.1,4.2):
    for ci in(.6,-.6):
      for Om in(0,1.6,3.1,4.7):
        try: q=least_squares(res,[129.8,.1,tp,w,ci,Om,.38,1,c5[4],-57,*c5[:4]],x_scale=[.1,.05,5,.2,.1,.1,.03,.05,.03,1,.05,.05,.05,.05],bounds=([110,0,-300,-20,-1,-20,.01,-3,.1,-200]+[-99]*4,[150,.8,400,20,1,20,3,4,5,99]+[99]*4),max_nfev=150)
        except Exception as E_: continue
        if best is None or q.cost<best.cost: best=q
p=best.x; ra,rv,K=res(p,True); print('joint chi2 ast',np.sum((ra/np.hypot(s,.02))**2),'rv',np.sum((rv/sv)**2),'rms ast mas',ra.std(),'rv',rv.std(),'K',K)
C=np.linalg.pinv(best.jac.T@best.jac)*max(1,2*best.cost/(len(t)+len(tv)-14))
for n,q,z in zip('P e tp w cosi Om a1AU alpha plx gam'.split(),p,np.sqrt(np.diag(C))): print(n,round(q,4),'+-',round(z,4))
S=np.random.default_rng(1).multivariate_normal(p,C,5000); f=S[:,6]**3/(S[:,0]/365.25)**2; print('RV a1 mass function (true a1)',np.median(f),f.std())
fp=(S[:,6]*S[:,7]*S[:,8]/(S[:,8]+.0648))**3/(S[:,0]/365.25)**2; print('photocentre with bias-corrected plx',np.median(fp),fp.std(),'alpha corrected',np.median(S[:,7]*S[:,8]/(S[:,8]+.0648)))
y=np.geomspace(.2,10,4000)
for nm,F in(('RV',f),('phot',fp)):
    print(nm,{m:'%.2f [%.2f,%.2f]'%tuple(np.percentile(np.interp(F,y**3/(y+m)**2,y),[50,2.5,97.5])) for m in(.3,.8,1,1.2,1.5,2)})
i=np.argsort(ra); np.save('ast.npy',np.c_[t,x,ra])
