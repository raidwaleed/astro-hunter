from phot import *
z=np.load('cubes/SN2025ztn_s97.npz');t=z['t']-1000;f=np.nan_to_num(z['f'].astype(float));x,y=float(z['x']),float(z['y']);off=57999.5;m=t+off
yy,xx=np.mgrid[:21,:21];R=np.hypot(xx-x,yy-y)
good=((t>2936.5)&(t<2946.3))|((t>2950)&(t<2960.2))
ref=np.median(f[(t>2950.5)&(t<2956)],0);d=f-ref
gy,gx=np.gradient(ref);O=(R>4.2)&(xx>0)&(yy>0)&(xx<20)&(yy<20)
A=np.c_[np.ones(O.sum()),xx[O]-x,yy[O]-y,(xx[O]-x)**2/50,(yy[O]-y)**2/50,gx[O],gy[O]];c=np.linalg.lstsq(A,d[:,O].T,rcond=None)[0]
bg=c[0][:,None,None]+c[1][:,None,None]*(xx-x)+c[2][:,None,None]*(yy-y)+c[3][:,None,None]*(xx-x)**2/50+c[4][:,None,None]*(yy-y)**2/50
D=d-bg;dx,dy=c[5],c[6]
print('dy ranges: train',[np.round(np.percentile(q[(t>a)&(t<b)],[2,50,98]),4).tolist() for q in(dx,dy) for a,b in((2936.5,2946.3),(2950,2957),(2957.9,2959.55))])
tr=good&(t<2957.0);ft=(m>60957.5)&(m<60959.05);base=(m>60955)&(m<60957)
out={}
for nm,mask in [('r<1.5',R<1.5),('r<2.2',R<2.2),('r<3',R<3)]:
  g=D[:,mask].sum(1)
  for deg in (1,2):
    X=[np.ones_like(t),dx,dy]+([dx**2,dy**2,dx*dy] if deg==2 else []);X=np.array(X).T;sc=abs(X[good]).max(0);X=X/sc
    for lab,tt in (('all',tr),('orb2',tr&(t>2950))):
      r=g-X@np.linalg.lstsq(X[tt],g[tt],rcond=None)[0]
      print(nm,'deg',deg,lab,'foot %.2f'%np.median(r[ft]),'base %.2f'%np.median(r[base]),'after %.2f'%np.median(r[(m>60959.3)&(m<60959.7)]),'ramp by .5d',[round(float(np.median(r[(m>q)&(m<=q+.5)])),1) for q in np.arange(60955,60960,.5)])
      out[f'{nm}_{deg}_{lab}']=r
# pointing-matched image difference: foot frames vs pre frames with nearest dx,dy
idx=np.where(ft)[0];pool=np.where(tr)[0];ims=[];dist=[]
for i in idx:
    q=np.hypot(dx[pool]-dx[i],dy[pool]-dy[i]);k=np.argsort(q)[:8];dist.append(q[k].mean());ims.append(D[i]-D[pool[k]].mean(0))
im=np.median(ims,0);print('match dist',np.median(dist),'pointing drift',np.hypot(dx[ft].mean()-dx[base].mean(),dy[ft].mean()-dy[base].mean()));iy,ix=int(round(y)),int(round(x));print(np.round(im[iy-4:iy+5,ix-4:ix+5],1))
print('late SN');print(np.round(np.median(D[(m>60966)&(m<60967)],0)[iy-4:iy+5,ix-4:ix+5],1))
pd.DataFrame(dict(btjd=t+1000,mjd=m,dx=dx,dy=dy,**out)).to_csv('SN2025ztn_pointing_corrected.csv',index=False)
