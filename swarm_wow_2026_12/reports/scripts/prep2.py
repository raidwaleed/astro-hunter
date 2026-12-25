# numbers for figures 2 and 4
import numpy as np,json,sys
exec(open('../puls_an.py').read().split("for o in('11232','11801')")[0])
O={}
for o in('11232','11801'):
    hd,d,r,x0,y0=load(o);E=d['energy'];g=(E>500)&(E<8000); s=g&(r<7); near=g&(abs(d['x']-x0)*.492<30)&(abs(d['y']-y0)*.492<30)
    O[o]=dict(dx=(-(d['x'][near]-x0)*.492).tolist(),dy=((d['y'][near]-y0)*.492).tolist(),n=int(s.sum()),date=hd['DATE-OBS'],exp=float(hd['EXPOSURE']))
    if o=='11232':
        t=np.sort(d['time'][s]); tt=t-t.min(); T=tt.max(); f=np.arange(1/2000,1/6.5,1/(4*T)); z=z2(tt,f); k=z.argmax(); P=1/f[k]; ph=(tt/P)%1
        h=np.histogram(ph,10,(0,1))[0]; O['P']=float(P);O['Z']=float(z[k]);O['prof']=h.tolist(); np.savez('out/puls.npz',f=f,z=z); b=g&(r>12)&(r<30); O['bkg']=float(b.sum()*49/(900-144)); O['far']=float(z[abs(f-f[k])>3/T].max())
        rngs=[z2(np.sort(rng.uniform(0,T,len(tt))),f).max() for _ in range(20)]; O['null']=float(max(rngs))
json.dump(O,open('out/puls.json','w')); print({k:v for k,v in O.items() if not isinstance(v,dict)},{k:(v['n'],v['date'],v['exp']) for k,v in O.items() if isinstance(v,dict)})
