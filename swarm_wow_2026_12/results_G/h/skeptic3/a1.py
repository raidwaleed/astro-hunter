from ph import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
P=39.54105822;T0=2457936.875+4.7957101-2457000
R=(163.66887,-41.74887)
fig,ax=plt.subplots(8,2,figsize=(15,22));i=0
for s in (9,10,36,63,90,99,100,111):
    t,F,x,y,h=load(f'cut/A_{s}.fits',*R)
    f,bg,raw,m,b=phot(F,x,y); f1=phot(F,x,y,1.2)[0]
    k=np.round((np.median(t)-T0)/P); tp=T0+P*np.arange(k-1,k+2); tp=tp[(tp>t[0]-2)&(tp<t[-1]+2)]
    tb,fb,_=binn(t,f/np.median(f),1/24); _,rb,_=binn(t,raw/np.median(raw),1/24);_,bb,_=binn(t,bg,1/24); _,sb,_=binn(t,f1/np.median(f1),1/24)
    print(s,'cam',h[0].header['CAMERA'],h[0].header['CCD'],'range',t[0],t[-1],'periastron',tp,'flux',np.median(f),'near data',[np.sum(abs(tb-a)<0.5) for a in tp])
    ax[i,0].plot(tb,fb,'k.',ms=3);ax[i,0].plot(tb,sb-0.01,'b.',ms=2);ax[i,0].set_ylim(.98,1.02);ax[i,1].plot(tb,rb,'k.',ms=3);a2=ax[i,1].twinx();a2.plot(tb,bb,'r.',ms=2)
    for a in tp: ax[i,0].axvline(a);ax[i,1].axvline(a)
    ax[i,0].set_title(s); i+=1
plt.tight_layout();plt.savefig('a1.png',dpi=55)
