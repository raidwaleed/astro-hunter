from classify import *
from math import gcd
def angles(X,j,r_a,P,p,q,H,B):
    use=B if r_a>8 else H
    O,w,Ma=use[3][:,j],use[4][:,j],use[5][:,j]; lp=B[3][:,P]+B[4][:,P]+B[5][:,P]; n=p+q; ws=w-O
    return [p*(ws+Ma)-q*lp-(n-2*k)*ws+2*k*O for k in range(n//2+1)]
def nowin(ph,nn,maxrange):
    ph=np.where(np.isfinite(ph),ph,2.0*np.arange(len(ph))); u=np.unwrap(ph); l=r=nn; go=True; st=10
    while go:
        go=False
        for s in (1,-1):
            l2,r2=(l,min(r+st,2*nn)) if s==1 else (max(l-st,0),r)
            if (l2,r2)!=(l,r) and np.ptp(u[l2:r2+1])<=maxrange: l,r=l2,r2; go=True
    return l,r
def scan(X,names,am_list,dt,maxrange=np.radians(345),detune=0.,maxq=9,maxord=12,js=None):
    nn=len(X)//2; cb,Mb=bary(X); H=elems(X,X[:,[0]],MSUN); B=elems(X,cb[:,None],Mb); rows=[]; t=(np.arange(len(X))-nn)*dt
    for j in (js if js is not None else range(5,X.shape[1])):
        if not np.isfinite(X[:,j]).all(): continue
        ra=am_list[j-5] ; use=B if ra>8 else H; M_=Mb if ra>8 else MSUN; am=np.median(use[0][nn-40:nn+41,j])
        for tag,P in PL.items():
            aP=np.median(B[0][:,P]); ratio=np.sqrt((am/aP)**3*Mb/M_)
            for q in range(1,maxq+1):
                for p in range(1,maxq+1):
                    if gcd(p,q)>1 or p+q>maxord or abs(p/q/ratio-1)>0.03: continue
                    best=None
                    for k,ph in enumerate(angles(X,j,ra,P,p,q,H,B)):
                        nP=2*np.pi/aP**1.5
                        ph=ph+detune*q*nP*t; ph=np.where(np.isfinite(ph),ph,2.0*np.arange(len(ph)))
                        l,r=nowin(ph,nn,maxrange)
                        if best is None or r-l>best[1]-best[0]:
                            z=np.exp(1j*ph[l:r+1]).mean(); best=(l,r,k,abs(z),np.degrees(np.angle(z))%360,np.degrees(np.ptp(np.unwrap(ph)[l:r+1])))
                    l,r,k,R,cen,rg=best
                    rows.append((names[j-5],round(am,3),f'{tag} {p}/-{q}',p+q,k,(nn-l)*dt/1e3,(r-nn)*dt/1e3,(r-l)*dt/1e3,round(R,2),round(cen),round(rg)))
    return pd.DataFrame(rows,columns='name a res ord k back fwd tot R cen range'.split())
def cycles(ph,l,r,h=np.radians(60)):
    u=np.unwrap(ph[l:r+1]); u=np.convolve(u,np.ones(3)/3,'valid') if len(u)>5 else u
    n=0; d=0; ref=u[0]
    for x in u:
        if d>=0:
            if x>ref: ref=x
            elif ref-x>h: d=-1; ref=x; n+=1
        else:
            if x<ref: ref=x
            elif x-ref>h: d=1; ref=x; n+=1
    return n
if __name__=='__main__':
    XF,d=load('retF');XB,_=load('retB'); X=np.concatenate([XB[::-1],XF[1:]]); d.full_name=d.full_name.str.strip(); nm=list(d.full_name)
    o=scan(X,nm,list(d.a),50).merge(d[['full_name','class','e','i','sigma_a','condition_code','data_arc']],left_on='name',right_on='full_name').drop(columns='full_name')
    o.to_csv('ret_unw.csv',index=False); print(len(o),o.name.nunique(),'>=20',(o.tot>=20).sum(),'>=99',(o.tot>=99).sum())
    print(o[(o.tot>=12)|o.name.str.contains('BZ509|SO218|BZ8|QY6')].sort_values('tot',ascending=False).drop_duplicates(['name','res']).head(45).to_string())
    for s in (0.003,-0.003,0.006,-0.006): 
        q=scan(X,nm,list(d.a),50,detune=s); print('NULL detune',s,'>=12:',(q.tot>=12).sum(),'>=20',(q.tot>=20).sum(),'>=50',(q.tot>=50).sum())
    print('REAL >=12',(o.tot>=12).sum(),'>=20',(o.tot>=20).sum(),'>=50',(o.tot>=50).sum())
