import sys; sys.path.insert(0,'fwd')
from lib import *
for f in ['dl/1004137.json','dl/1004014.json']:
    d=load(f); print(d['name'],d['ep'],d['el'],d['lab'],{x['name']:x.get('sigma') for x in d['o']['elements']},d['o'].get('data_arc'),d['o'].get('last_obs'),d['o'].get('first_obs'))
    rng=np.random.default_rng(3); ng=[d['ng'][k] for k in K]
    # encounter epoch
    y=state(d['el'],d['ep'])+sun(d['ep']); best=(9,0); t=d['ep']-2000; y,_=goy(y,d['ep'],ng,dir=-1,tstop=t)
    for tt in np.arange(t+2,t+6000,2.):
        y,_=goy(y,tt-2,ng,dir=1,tstop=tt); k=int((tt-T0)/DT); s=(tt-T0)/DT-k; J=TAB[k,4,:3]*(1-s)+TAB[k+1,4,:3]*s; r=np.linalg.norm(y[:3]-J)
        if r<best[0]: best=(r,tt,np.linalg.norm(y[:3]))
    print(' Jupiter min',best, 'year',2000+(best[1]-2451545)/365.25)
    A=[];B=[];M=[]
    for el,n in clones(d,200,rng):
        nn=[n[k] for k in K]; y,t=go(el,d['ep'],nn); A.append(invA(y)*1e6); y,t,m=go(el,d['ep'],nn,dir=1,rmax=100.,mind=True); B.append(invA(y)*1e6); M.append(m[4])
    A=np.array(A);B=np.array(B); print(' orig %.1f+-%.1f fut %.1f+-%.1f open_future %.3f vinf %.3f dJ %.4f+-%.4f'%(A.mean(),A.std(),B.mean(),B.std(),(B<0).mean(),29.7847*(-B.mean()*1e-6)**.5,np.mean(M),np.std(M)))
    for a1,a2 in [(1e-8,0),(1e-7,0),(1e-8,3e-9),(3e-8,-1e-8)]:
        y,t=go(d['el'],d['ep'],[a1,a2,0]+[G0,4.6142,2.15,5.093,2.808,0],dir=1,rmax=100.); print('  NG',a1,a2,'fut %.1f'%(invA(y)*1e6))
