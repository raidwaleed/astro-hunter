from classify import *
import sys
def state(phi):
    """1:1 angle on a short window (samples) -> type"""
    g,c=gap(phi); 
    if g<20: return 'circ'
    lo=np.degrees(np.mod(phi,2*np.pi))
    has180=(np.abs(lo-180)<12).any(); has0=(np.minimum(lo,360-lo)<12).any()
    if has180 and has0: return 'circ'
    if has0: return 'QS' if (np.minimum(lo,360-lo)<60).mean()>.6 else 'QS-ish'
    if has180: return 'HS'
    return 'L4' if np.median(lo)<180 else 'L5'
if __name__=='__main__':
    # +-T windows round today
    XF,d=load('proF'); XB,_=load('proB'); rows=[]
    for tagp,W in (('S',5000),('U',20000),('N',30000)):
        P=PL[tagp]; res=[]
        for X in (XB,XF):
            c,M=bary(X); a,e,i,O,w,Ma=elems(X,c[:,None],M); L=O+w+Ma; phi=L-L[:,[P]]
            res.append((a,phi,a[:,[P]]))
        phi=np.concatenate([res[0][1][::-1],res[1][1][1:]]); a=np.concatenate([res[0][0][::-1],res[1][0][1:]])
        nn=len(XF)-1; dt=50
        for j in range(5,a.shape[1]):
            r=d.iloc[j-5]
            if not np.isfinite(a[:,j]).all(): continue
            # half window: libration half-periods; test several windows containing today
            am=np.median(a[nn-200:nn+201,j]); a0=np.median(a[:,P])
            if abs(am-a0)>1.2: continue
            out=[]
            # longest interval around today keeping a >=20 deg empty arc
            lo=hi=nn
            full=False
            step=int(500/dt)
            ph=phi[:,j]
            go=True; L_=R_=nn
            while go:
                go=False
                for side in (1,-1):
                    l,rr=(L_,min(R_+step,2*nn)) if side==1 else (max(L_-step,0),R_)
                    if (l,rr)!=(L_,R_) and gap(ph[l:rr+1])[0]>=20: L_,R_=l,rr; go=True
            ty=state(ph[L_:R_+1]); amp=360-gap(ph[L_:R_+1])[0]
            rows.append((tagp,r.full_name.strip(),r['class'],round(r.a,3),round(r.e,3),round(r.i,1),r.sigma_a/r.a,r.data_arc,r.condition_code,(nn-L_)*dt/1000,(R_-nn)*dt/1000,ty,round(amp),round(am-a0,3),round(np.degrees(ph[nn])%360)))
    o=pd.DataFrame(rows,columns='pl name cl a e i rsig arc cc back_kyr fwd_kyr type span da phi0'.split()); o.to_csv('pro_cls.csv',index=False)
    o['tot']=o.back_kyr+o.fwd_kyr
    pd.set_option('display.width',220); print(o.sort_values(['pl','tot'],ascending=[True,False]).to_string())
