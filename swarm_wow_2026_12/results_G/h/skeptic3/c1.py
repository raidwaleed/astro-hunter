from ph import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
P=141.94208616;T0=2457936.875-40.96276463554961-2457000
R=(190.24826,-31.73811)
fig,ax=plt.subplots(4,2,figsize=(15,14))
for i,s in enumerate((10,37,64,101)):
    t,F,x,y,h=load(f'cut/C_{s}.fits',*R)
    k=np.round((np.median(t)-T0)/P);c=T0+k*P
    print(s,h[0].header['CAMERA'],h[0].header['CCD'],t[0],t[-1],'nearest periastron',c,'k',k, 'err',np.hypot(.041,k*.0077))
    for j,r in enumerate((2.0,3.5,5)):
        f,bg,raw,m,b=phot(F,x,y,r,.3); tb,fb,_=binn(t,f/np.median(f),1/24); ax[i,0].plot(tb,fb-j*.006,'.',ms=3); print('   r',r,np.median(f))
    ax[i,0].axvline(c);ax[i,0].set_xlim(t[0],t[-1]);ax[i,0].set_ylim(.98,1.008);ax[i,0].set_title(s)
    tb,rb,_=binn(t,raw/np.median(raw),1/24);ax[i,1].plot(tb,rb,'k.',ms=3);a=ax[i,1].twinx();tb,bb,_=binn(t,bg,1/24);a.plot(tb,bb,'r.',ms=2);ax[i,1].axvline(c);ax[i,1].set_xlim(t[0],t[-1])
plt.tight_layout();plt.savefig('c1.png',dpi=55)
