from classify import *
import sys,itertools
from math import gcd
def allang(X,P,c,M):
    a,e,i,O,w,Ma=elems(X,c,M); return a,e,i,O,w,Ma
def scan(tB,tF,dt=50,mults=(1,),mingap=40,shift=0.0,maxq=9):
    XF,d=load(tF); XB,_=load(tB); X=np.concatenate([XB[::-1],XF[1:]]); nn=len(XB)-1
    cb,Mb=bary(X); H=elems(X,X[:,[0]],MSUN); B=elems(X,cb[:,None],Mb); rows=[]
    for j in range(5,X.shape[1]):
        r=d.iloc[j-5]
        for tag,P in PL.items():
            use=B if r.a>8 else H
            a,O,w,Ma=use[0][:,j],use[3][:,j],use[4][:,j],use[5][:,j]
            if not np.isfinite(X[:,j]).all(): continue
            lamP=B[3][:,P]+B[4][:,P]+B[5][:,P]; 
            aP=np.median(B[0][:,P]); M_=Mb if r.a>8 else MSUN
            am=np.median(a[max(nn-60,0):nn+61]); 
            # n ratio with the kepler law, planet mean motion from its own a
            ratio=np.sqrt((am/aP)**3*Mb/M_)*(1+shift)   # n'/n  = p/q  with p*lam* - q*lam'
            for q in range(1,maxq+1):
              for p in range(1,maxq+1):
                if gcd(p,q)>1: continue
                if abs(p/q/ratio-1)>0.03: continue
                ws=w-O
                lam_=ws+Ma; best=None
                n=p+q
                for k in range(0,n//2+1):
                    ph=p*lam_-q*lamP-(n-2*k)*ws+2*k*O      # Omega*=-Omega
                    L_=R_=nn; go=True; st=max(1,int(500/dt))
                    while go:
                        go=False
                        for s in (1,-1):
                            l,rr=(L_,min(R_+st,2*nn)) if s==1 else (max(L_-st,0),R_)
                            if (l,rr)!=(L_,R_) and gap(ph[l:rr+1])[0]>=mingap: L_,R_=l,rr; go=True
                    tot=(R_-L_)*dt/1000
                    if best is None or tot>best[0]: 
                        g,c=gap(ph[L_:R_+1]); best=(tot,k,round(360-g),round(c),(nn-L_)*dt/1000,(R_-nn)*dt/1000)
                rows.append((r.full_name.strip(),r['class'],round(am,3),round(r.e,3),round(r.i,1),r.sigma_a/r.a,r.condition_code,r.data_arc,f'{tag} {p}/-{q}',n,*best))
    return pd.DataFrame(rows,columns='name cl a e i rsig cc arc res order tot k span cen back fwd'.split())
