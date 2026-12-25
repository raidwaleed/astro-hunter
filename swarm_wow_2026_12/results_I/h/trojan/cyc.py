from unw import *
XF,d=load('retF');XB,_=load('retB'); X=np.concatenate([XB[::-1],XF[1:]]); nn=len(X)//2; dt=50; cb,Mb=bary(X); H=elems(X,X[:,[0]],MSUN); B=elems(X,cb[:,None],Mb)
def go(det,show=False):
    R=[]
    for j in range(5,X.shape[1]):
        ra=d.a[j-5]; use=B if ra>8 else H; M_=Mb if ra>8 else MSUN; am=np.median(use[0][nn-40:nn+41,j])
        if not am>0: continue
        for tag,P in PL.items():
            aP=np.median(B[0][:,P]); ratio=np.sqrt((am/aP)**3*Mb/M_)
            for q in range(1,10):
                for p in range(1,10):
                    if gcd(p,q)>1 or p+q>12 or abs(p/q/ratio-1)>0.03: continue
                    t=(np.arange(len(X))-nn)*dt
                    for k,ph in enumerate(angles(X,j,ra,P,p,q,H,B)):
                        ph=ph+det*q*2*np.pi/aP**1.5*t; ph=np.where(np.isfinite(ph),ph,2.*np.arange(len(ph)))
                        l,r=nowin(ph,nn,np.radians(320)); c=cycles(ph,l,r)
                        z=abs(np.exp(1j*ph[l:r+1]).mean())
                        if (r-l)*dt>=4000 and c>=4 and z>.35: R.append((d.full_name[j-5].strip(),round(am,2),d.e[j-5],round(d.i[j-5],1),d.condition_code[j-5],f'{tag} {p}/-{q}',k,(nn-l)*dt,(r-nn)*dt,c,round(z,2)))
    return pd.DataFrame(R,columns='name a e i cc res k back fwd turns R'.split())
o=go(0); print(o.to_string()); o.to_csv('ret_cyc.csv')
for s in (.003,-.003,.006,-.006): n=go(s); print('NULL',s,len(n),n.name.nunique())
print('REAL',len(o),o.name.nunique())
print('turns>=20: REAL',o[o.turns>=20].name.nunique(),sorted(set(o[o.turns>=20].name+' '+o[o.turns>=20].res)))
for s in (.003,-.003,.006,-.006,.01,-.01): n=go(s); m=n[n.turns>=20]; print('NULL',s,m.name.nunique(),sorted(set(m.name+' '+m.res)), m.R.max() if len(m) else '')
