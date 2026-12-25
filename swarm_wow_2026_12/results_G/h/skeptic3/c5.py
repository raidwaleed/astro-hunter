from ph import *
from numpy.linalg import lstsq
import pandas as pd
P=141.94208616;c=2315.3331;ecc=.7902
def nu_r(t):
    M=2*np.pi*t/P;E=M+0.
    for _ in range(60): E=E-(E-ecc*np.sin(E)-M)/(1-ecc*np.cos(E))
    return 2*np.arctan(np.sqrt((1+ecc)/(1-ecc))*np.tan(E/2)),1-ecc*np.cos(E)
def scan(tb,fb,ctr,a=5.8,b=3.9,offs=np.arange(-3.5,3.6,.1)):
    g=(tb>ctr-a)&(tb<ctr+b); tt,yy=tb[g],fb[g]
    if g.sum()<150: return None
    X=(tt-ctr)/5;Q=np.c_[np.ones_like(X),X,X**2]; fit=lambda B:(lambda co:(((yy-B@co)**2).sum(),co))(lstsq(B,yy,rcond=None)[0]); b0=fit(Q)[0];out=[]
    for o in offs:
        nu,rr=nu_r(tt-ctr-o); r3=1/rr**3; s,co=fit(np.c_[Q,r3,np.cos(2*nu)*r3,np.sin(2*nu)*r3]); pu=np.c_[r3,np.cos(2*nu)*r3,np.sin(2*nu)*r3]@co[3:]; out.append((1-s/b0,o,np.degrees(.5*np.arctan2(-co[5],co[4]))%180,np.ptp(pu)*1e6))
    out=np.array(out); return out[out[:,0].argmax()],out[abs(out[:,1]).argmin()]
def lc(f,ra,de,r=3.5):
    t,F,x,y,h=load(f,ra,de); fl=phot(F,x,y,r)[0]; tb,fb,_=binn(t,fl/np.median(fl),1/24); return tb,fb,h[0].header['CAMERA'],h[0].header['CCD']
tb,fb,ca,cc=lc('cut/C_37.fits',190.24826,-31.73811);print('TARGET',ca,cc,*[np.round(q,2) for q in scan(tb,fb,c)])
d=pd.read_csv('c_cmp.csv').set_index('source_id');import os
n=0;rows=[]
for f in sorted(os.listdir('ccmp')):
    r=d.loc[int(f[:-5])]
    try:
        tb,fb,a,b_=lc('ccmp/'+f,r.ra,r.dec); q=scan(tb,fb,c)
        if q is None: continue
        rows.append((r.g,r.bp_rp,r.sep,a,b_,*q[0],q[1][0],q[1][2],q[1][3]))
    except Exception as e: print(f,repr(e)[:80])
R=pd.DataFrame(rows,columns='g bprp sep cam ccd best off om pk ex0 om0 pk0'.split());pd.set_option('display.width',200);print(R.sort_values('pk0',ascending=False).round(2).head(22).to_string());print(len(R),'same ccd',((R.cam==1)&(R.ccd==1)).sum())
dm=abs((R.om0-27+90)%180-90); print('pass (ex0>.85, om within 20, pk0 1500-5000, off<.4):',((R.ex0>.85)&(dm<20)&R.pk0.between(1500,5000)&(abs(R.off)<.4)).sum())
print('median pk0',R.pk0.median())
k=0;K=[]
for s in (10,37,64,101):
    tb,fb,*_=lc(f'cut/C_{s}.fits',190.24826,-31.73811)
    for ctr in np.arange(tb[0]+4,tb[-1]-3,.5):
        if s==37 and abs(ctr-c)<4.5: continue
        q=scan(tb,fb,ctr,offs=np.arange(-.3,.31,.1))
        if q is not None: K.append((s,ctr,*q[0]))
K=np.array(K);dm=abs((K[:,4]-27+90)%180-90);print('own-star null windows',len(K),'pass',((K[:,2]>.85)&(dm<20)&(K[:,5]>1500)).sum())
