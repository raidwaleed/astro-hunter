# final test on new images: (1) simple fundamental, (2) full 2018-2025 pulse shape (fundamental, 2nd harmonic, orbital sidebands) slid in phase
import sys,io,contextlib,numpy as np
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/more/test.py').read().split("P=pul(f,fd); c0=")[0]
exec(src)
Xm=np.average(tt[keep]); c0=fit(none,keep,ss)[2]; wr=lambda d:(d+.5)%1-.5
def basis(X,shift,f,fd): p=2*np.pi*(f*X+.5*fd*X*X-shift); q=2*np.pi*X/Po; return np.array([np.cos(p),np.sin(p)]+[np.cos(p+k*q) for k in(-2,-1,1,2)]+[np.sin(p+k*q) for k in(-2,-1,1,2)]+[np.cos(2*p),np.sin(2*p)])
yr=2018+(d.t.values-58119)/365.25
Bx=lambda c:((pb-pa)+(f-fc)*Xm+.5*fd*Xm*Xm)
def run(k,lab):
    G=np.arange(0,1,.01); out=[]
    for g in G: v,V,c,_=fit((co[nC:]@basis(tt,g,f,fd))[None,:],k,ss); out.append((c,v[-1],np.sqrt(V[-1,-1])))
    out=np.array(out); base=fit(none,k,ss)[2]; pos=np.where(out[:,1]>0,out[:,0],9e9); i=pos.argmin(); ok=G[pos<pos[i]+1]; ok=wr(ok-G[i])
    a=out[0]; b=out[int(round((Bx(0)%1)*100))%100]; print('%-14s N=%d best shift %+.2f (%.2f..%.2f) scale %.2f gain %.1f | slowdown clock: scale %.2f +- %.2f gain %.1f | constant clock: scale %.2f +- %.2f gain %.1f'%(lab,k.sum(),wr(G[i]),ok.min(),ok.max(),out[i,1],base-pos[i],a[1],a[2],base-a[0],b[1],b[2],base-b[0]))
print('scale 1 = average pulse of 2018-2025'); run(keep,'all new'); md=np.median(tt[keep])
run(keep&(tt<md),'first half'); run(keep&(tt>=md),'second half')
BB=B
for b in 'gri':
    B=BB[['gri'.index(b)]]; run(keep&(n.flt==b).values,b)
B=BB
# same measure for each old year, for scale
T_,N_,R_,S_,K_,F_=tt,n,r,ss,keep,B
q=y-co[:nC]@C
for a in range(2018,2026):
    m=(yr>=a)&(yr<a+1); tm=co[nC:]@A; b_=d.filtercode.values; Q=np.array([(b_==c)*1. for c in('zg','zr','zi') if ((b_==c)&m).any()]+[tm])[:,m]/s[m]; V=np.linalg.inv(Q@Q.T); v=V@(Q@(q[m]/s[m])); print(a,'scale %.2f +- %.2f'%(v[-1],np.sqrt(V[-1,-1])),end='; ')
print()

import json
Y_=[];V_=[];E_=[]
for a in range(2018,2026):
    m=(yr>=a)&(yr<a+1); tm=co[nC:]@A; b_=d.filtercode.values; Q=np.array([(b_==c)*1. for c in('zg','zr','zi') if ((b_==c)&m).any()]+[tm])[:,m]/s[m]; V=np.linalg.inv(Q@Q.T); w=V@(Q@(q[m]/s[m])); Y_.append(float(yr[m].mean())); V_.append(float(w[-1])); E_.append(float(np.sqrt(V[-1,-1])))
w,V,c,_=fit((co[nC:]@basis(tt,0,f,fd))[None,:],keep,ss); Y_.append(float(2018+(Xm+T0-58119)/365.25)); V_.append(float(w[-1])); E_.append(float(np.sqrt(V[-1,-1])))
json.dump(dict(yr=Y_,v=V_,e=E_),open(D+'strength.json','w')); print('2026 strength %.2f +- %.2f'%(V_[-1],E_[-1]))
G_=np.arange(-.5,.5,.01); o_=[]
for g_ in G_: v,V,c,_=fit((co[nC:]@basis(tt,g_,f,fd))[None,:],keep,ss); o_.append((c if v[-1]>0 else 9e9))
o_=np.array(o_); i_=o_.argmin(); ok_=G_[(o_<o_[i_]+1)&(abs(G_-G_[i_])<.15)]
v,V,c,_=fit((co[nC:]@basis(tt,Bx(0)%1,f,fd))[None,:],keep,ss); allp=pd.read_csv(D+'phot.csv'); allp=allp[np.isfinite(allp.mag)]
json.dump(dict(N=int(keep.sum()),Nall=len(allp),s=V_[-1],e=E_[-1],g=float(c0-min(o_)),shift=float(round(G_[i_],2)),sl=[float(ok_.min()),float(ok_.max())],cs=float(v[-1]),ce=float(np.sqrt(V[-1,-1]))),open(D+'result.json','w')); print(open(D+'result.json').read())
allp.assign(mjd_tdb_bary=allp.t.map('{:.7f}'.format),mag=allp.mag.round(4),magerr=allp.magerr.round(4),band=allp.flt,ztf_pid=allp.pid,seeing=allp.see.round(2),burst=(abs(allp.t-61269.265)<.2).astype(int),blurred=(allp.see>=4).astype(int),source='ZTF images, this work').sort_values('mjd_tdb_bary')[['mjd_tdb_bary','mag','magerr','band','ztf_pid','seeing','burst','blurred','source']].to_csv('/home/user/astro-hunter/swarm_wow_2026_12/slowdown_note/points_2025_2026.csv',index=False)
