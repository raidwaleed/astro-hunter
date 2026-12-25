from sim import *
def lam(z):
    r=z[:,1:4];v=z[:,4:7];mu=GMS;R=np.linalg.norm(r,axis=1);h=np.cross(r,v);ev=np.cross(v,h)/mu-r/R[:,None]
    a=1/(2/R-(v**2).sum(1)/mu);e=np.linalg.norm(ev,axis=1);H=np.linalg.norm(h,axis=1);i=np.arccos(h[:,2]/H);Om=np.arctan2(h[:,0],-h[:,1])
    n=np.stack([np.cos(Om),np.sin(Om),0*Om],1);w=np.arctan2(np.einsum('ij,ij->i',np.cross(n,ev),h)/H,(n*ev).sum(1));f=np.arctan2(np.einsum('ij,ij->i',np.cross(ev,r),h)/H,(ev*r).sum(1))
    E=2*np.arctan(np.sqrt((1-e)/(1+e))*np.tan(f/2));return np.degrees(Om+w+E-e*np.sin(E))%360,a
for d in ['2025 ON9','2024 WA14']:
    try:
        o=hz('DES=%s;'%d,2305500.5,2633000.5,'3652d');m=hz('499',2305500.5,2633000.5,'3652d')
        l,a=lam(o);lm,_=lam(m);th=(l-lm)%360;yr=2000+(o[:,0]-2451545)/365.25;print(d,len(o));print([(int(y),round(float(t),1),round(float(x),5)) for y,t,x in zip(yr,th,a)][::5]);np.savez('hz_%s.npz'%d.replace(' ',''),jd=o[:,0],th=th,a=a)
        for f,t0 in((('F_gr_p.npz','F_gr_m.npz'),2460891.5),) if d=='2025 ON9' else ((('W_gr_p.npz','W_gr_m.npz'),2460645.5),):
            for g in f:
                if os.path.exists(g):
                    q=np.load(g);J=t0+q['T']*365.25;s=np.argsort(J);u=np.degrees(np.unwrap(np.radians(q['th'][s,0])));k=(o[:,0]>J.min())&(o[:,0]<J.max());x=np.interp(o[k,0],J[s],u);dd=(x-th[k]+180)%360-180;print(g,'compared',k.sum(),'max diff deg',abs(dd).max().round(2),'rms',dd.std().round(3))
    except Exception as e: print(d,repr(e)[-500:])
