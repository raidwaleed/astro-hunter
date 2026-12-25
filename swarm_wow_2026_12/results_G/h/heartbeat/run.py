import sys
from scan import *
inp,out,maxs=sys.argv[1],sys.argv[2],int(sys.argv[3])
d=pd.read_csv(inp)
T0REF=2457936.875-TOFF
def one(r):
    try:
        sec=sectors(r.ra,r.dec)
        if not sec: return dict(tic=r.tic,err='nosector')
        m,g=load(int(r.tic),sec,maxs);p=prep(g)
        if not p: return dict(tic=r.tic,err='nolc')
        return r,sec,p
    except Exception as e: return dict(tic=r.tic,err=repr(e)[:80])
rows=[]
with ThreadPoolExecutor(5) as ex:
    for x in ex.map(one,d.itertuples()):
        if isinstance(x,dict): rows.append(x);continue
        r,sec,p=x
        n=int(np.clip(4/(1-r.eccentricity)**1.5*8,120,500))
        T0=T0REF+r.t_periastron
        tm=np.mean([q[1].mean() for q in p]);T0+=round((tm-T0)/r.period)*r.period
        ph,dd,co,rc=scan(p,r.period,r.eccentricity,T0,n)
        w=max(2/n,2.5*np.hypot(r.t_periastron_error,(tm-T0REF)/r.period*r.period_error)/r.period,.02)
        near=np.abs(ph)<=w;k=np.where(near)[0][dd[near].argmax()]
        c=co[k];amp=np.hypot(c[1],c[2])
        om=(np.degrees(np.arctan2(-c[2],c[1]))/2)%180   # cos2(v+w): coefs ~(cos2w,-sin2w)*const<0 or >0
        rows.append(dict(tic=r.tic,sid=r.source_id,P=r.period,e=r.eccentricity,pred=r.amp,dnear=dd[k],phn=ph[k],win=w,dmax=dd.max(),phm=ph[dd.argmax()],rank=(dd>dd[k]).mean(),med=np.median(dd),rchi=rc,a=c[0]*1e6,A2=amp*1e6,om=om,gom=r.arg_periastron%180,ns=len({q[0] for q in p}),nsec=len(sec),Tmag=r.Tmag,known=str(getattr(r,'known',''))))
        pd.DataFrame(rows).to_csv(out,index=False)
pd.DataFrame(rows).to_csv(out,index=False);print('done',len(rows))
