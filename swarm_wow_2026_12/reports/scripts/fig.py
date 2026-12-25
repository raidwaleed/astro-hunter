import numpy as np,pandas as pd,json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from astropy.io import fits; from astropy.wcs import WCS
for w in ('Regular','Bold'): fm.fontManager.addfont(f'/usr/share/fonts/truetype/liberation/LiberationSans-{w}.ttf')
INK,INK2,GRID,AX,B,O,GR='#191919','#666666','#e7e7e7','#c2c2c2','#257de0','#f47230','#c9c9c9'
plt.rcParams.update({'font.family':'Liberation Sans','font.size':8,'text.color':INK,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'axes.edgecolor':AX,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,'xtick.major.size':0,'ytick.major.size':0,'axes.titlesize':8.5,'axes.titlelocation':'left','axes.titleweight':'bold','pdf.fonttype':42})
W=7.0
def grid(a,ax='y'): a.grid(axis=ax,color=GRID,lw=.6); a.set_axisbelow(True)
# 1 radio
f=plt.figure(figsize=(W,2.75)); g=f.add_gridspec(2,2,wspace=.06,hspace=.2,left=.005,right=.375,top=.935,bottom=.01)
for k,(n,t) in enumerate((('nvss','NVSS 1.4 GHz, 1990s'),('sumss','SUMSS 0.84 GHz, ~2000'),('racslow','RACS 0.89 GHz, 2019'),('racsmid','RACS 1.37 GHz, 2021'))):
    a=f.add_subplot(g[k//2,k%2]); h=fits.open(f'raw/{n}.fits')[0]; d=np.squeeze(h.data).astype(float)*1e3; w=WCS(h.header).celestial; x,y=w.world_to_pixel_values(224.60141,-37.50304)
    a.imshow(d,origin='lower',cmap='Blues',vmin=0,vmax=10,interpolation='nearest'); a.add_patch(plt.Circle((x,y),32,fc='none',ec=O,lw=1.3)); a.set_xticks([]);a.set_yticks([]); a.set_title(t,fontsize=7,fontweight='normal',pad=3)
    for s in a.spines.values(): s.set_visible(True)
    if k==2: a.plot([20,80],[22,22],color=INK,lw=1.2); a.text(50,32,"1′",ha='center',fontsize=7)
a=f.add_axes([.475,.09,.505,.80])
L=[(1990.4,0,88,14,'PMN 4.85 GHz',0,(1,-10)),(1994.5,1.5,77.8,2.4,'NVSS 1.4 GHz',1,(2,9)),(2002,5,19.1,1.5,'SUMSS 0.84 GHz',0,(2,9)),(2019.33,0,1.58,.32,'RACS 0.89 GHz',0,(-7,2)),(2021.07,0,.94,.16,'RACS 1.37 GHz',1,(-7,-6))]
for x,ex,y,e,t,s,o in L:
    a.errorbar(x,y,yerr=e,xerr=ex or None,fmt='o',ms=7,color=B if s else INK2,mfc=B if s else 'white',mew=1.4,elinewidth=1.2); a.annotate(t,(x,y),xytext=o,textcoords='offset points',fontsize=7.5,color=INK,ha='left' if o[0]>0 else 'right',va='center' if abs(o[1])<5 else ('bottom' if o[1]>0 else 'top'))
a.set_yscale('log'); a.set_ylim(.5,150); a.set_xlim(1988,2025); a.set_yticks([1,10,100]); a.set_yticklabels(['1','10','100']); a.minorticks_off(); grid(a); a.set_title('Brightness in mJy (log scale)'); f.savefig('out/f1.pdf'); f.savefig('out/f1.png',dpi=300)
# 2 xray
j=json.load(open('out/puls.json')); z=np.load('out/puls.npz'); f=plt.figure(figsize=(W,2.35)); g=f.add_gridspec(1,4,width_ratios=[1.9,1.35,.9,.9],wspace=.28,left=.045,right=.995,top=.88,bottom=.17)
a=f.add_subplot(g[0]); per=1/z['f']; a.plot(per,z['z'],color=B,lw=.5); a.set_xscale('log'); a.set_xticks([10,100,1000]);a.set_xticklabels(['10','100','1,000']);a.minorticks_off(); a.set_xlim(6.4,2000);a.set_ylim(0,62); a.axhline(j['null'],color=INK2,lw=.9,ls=(0,(4,3))); a.text(1900,j['null']+1.3,'highest of 20 random sets',ha='right',fontsize=7,color=INK2); a.annotate('8.967 s',(j['P'],j['Z']),xytext=(5,0),textcoords='offset points',va='center',fontsize=8); a.set_title('Pulse strength (Z²) by period'); a.set_xlabel('Period (s)'); grid(a)
a=f.add_subplot(g[1]); pr=np.array(j['prof']); k=int(np.argmax(pr)); q=np.roll(pr,5-k); a.bar(np.arange(20)/10+.05,np.r_[q,q],width=.082,color=B); a.axhline(j['bkg']/10,color=INK2,lw=.9,ls=(0,(4,3))); a.set_ylim(0,25); a.text(1.98,23.2,'dashed: background',ha='right',fontsize=7,color=INK2); a.set_xlim(0,2);a.set_xticks([0,1,2]); a.set_title('Photons per tenth of a pulse'); a.set_xlabel('Pulse phase (two cycles)'); grid(a)
for k,(o,t) in enumerate((('11232','Aug 2009: 86'),('11801','June 2010: 5'))):
    a=f.add_subplot(g[2+k]); a.scatter(j[o]['dx'],j[o]['dy'],s=2.2,color=B,lw=0); a.add_patch(plt.Circle((0,0),7,fc='none',ec=O,lw=1.2)); a.set_xlim(-22,22);a.set_ylim(-22,22);a.set_aspect('equal');a.set_xticks([]);a.set_yticks([]);a.set_title(t,fontsize=8); a.set_xlabel('photons, 44″ wide',fontsize=7)
    for s in a.spines.values(): s.set_visible(True)
f.savefig('out/f2.pdf'); f.savefig('out/f2.png',dpi=300)
# 3 subdwarf
j=json.load(open('out/plates.json')); f=plt.figure(figsize=(W,2.55)); g=f.add_gridspec(1,2,width_ratios=[2.1,1],wspace=.2,left=.052,right=.99,top=.89,bottom=.1); a=f.add_subplot(g[0]); cat=j['cat']
x=np.array(sorted(map(int,j['C']))); c=np.array([j['C'][str(k)] for k in x]); a.fill_between(x,cat+c[:,1],cat+c[:,2],color='#e3e3e3',lw=0); a.plot(x,cat+c[:,0],color='#8a8a8a',lw=1.6)
x=np.array(sorted(map(int,j['t']))); t=np.array([j['t'][str(k)] for k in x]); a.errorbar(x,cat+t[:,0],yerr=t[:,1],fmt='o-',color=B,ms=6,lw=1.8,elinewidth=1.2); a.plot([2011],[cat],'D',color=B,ms=6.5,mfc='white',mew=1.5)
a.set_ylim(14.45,12.75); a.set_xlim(1882,2020); a.set_yticks([13,13.5,14]); a.text(1893,13.16,'this star',color=INK,fontsize=8); a.text(1893,14.2,'27 similar stars, shifted to the same magnitude today',color=INK2,fontsize=7.5,va='top'); a.text(2013,cat-.08,'today',ha='center',fontsize=7.5); a.set_title('B magnitude on Harvard plates, by decade'); grid(a)
a=f.add_subplot(g[1]); d=pd.read_csv('out/gaia20.csv'); a.plot(d.y,d.m,'o',ms=3.4,color=B,alpha=.75,mew=0); p=np.polyfit(d.y,d.m,1); u=np.array([d.y.min(),d.y.max()]); a.plot(u,np.polyval(p,u),color=INK,lw=1.2); a.set_ylim(14.285,14.225); a.set_yticks([14.23,14.25,14.27]); a.set_xticks([2015,2017,2019]); a.set_title('Magnitude in Gaia (G)'); grid(a); f.savefig('out/f3.pdf'); f.savefig('out/f3.png',dpi=300)
# 4 pulse timing, strength, burst
z=np.load('../deep/pd.npz'); F0,FD,T0=float(z['f']),float(z['fd']),float(z['T0']); f=plt.figure(figsize=(W,2.45)); g=f.add_gridspec(1,3,width_ratios=[1.45,1,1.15],wspace=.24,left=.05,right=.995,top=.88,bottom=.11)
YR=lambda m:2018+(m-58119)/365.25
r=pd.read_csv('out/ztf.csv'); yy=YR(r.t); S=[(2018,.829,.025),(2019,.735,.013),(2020,.660,.014),(2021,.623,.010),(2022,.622,.009),(2023,.664,.011),(2024,.750,.018),(2025,.940,.035)]; P=86400/F0; ref=.611
a=f.add_subplot(g[0]); u=np.linspace(2014.9,2026.1,300); cur=lambda U:-.5*FD*U**2*P; a.plot(u,cur((u-YR(T0))*365.25),color=INK,lw=1.2); a.axhline(0,color=INK2,lw=.9,ls=(0,(4,3)))
X=np.array([yy[np.floor(yy)==k[0]].mean() for k in S]); a.errorbar(X,[(k[1]-ref)*P for k in S],yerr=[k[2]*P for k in S],fmt='o',ms=4.6,color=B,elinewidth=1.2)
xg=2017.1; a.errorbar([xg],[cur((xg-YR(T0))*365.25)+(.533-ref)*P],yerr=[.039*P],fmt='D',ms=5,mfc='white',mec=B,mew=1.4,color=B,elinewidth=1.2)
xk=YR(57197.); a.errorbar([xk],[cur((xk-YR(T0))*365.25)+(.980-1.105)*P],yerr=[.024*P],fmt='s',ms=5,mfc='white',mec=B,mew=1.4,color=B,elinewidth=1.2); a.annotate('SkyMapper (not used in fit)',(xk+.15,226),xytext=(2017.4,226),textcoords='data',fontsize=7,color=INK2,va='center',arrowprops=dict(arrowstyle='-',color=INK2,lw=.6))
a.annotate('Gaia (not used in fit)',(xg+.1,127),xytext=(2019.0,150),textcoords='data',fontsize=7,color=INK2,va='center',arrowprops=dict(arrowstyle='-',color=INK2,lw=.6)); a.text(2020.75,72,'steady slowdown',fontsize=7,color=INK); a.text(2026.0,-17,'if the period were constant',fontsize=7,color=INK2,ha='right')
a.set_xlim(2014.9,2026.1); a.set_ylim(-32,285); a.set_yticks([0,100,200]); a.set_xticks([2016,2018,2020,2022,2024,2026]); a.set_title('Pulse delay (seconds)'); grid(a)
a=f.add_subplot(g[1]); q=json.load(open('../deep/more/strength.json')); a.errorbar(q['yr'],q['v'],yerr=q['e'],fmt='o-',ms=4.6,lw=1.2,color=B,elinewidth=1.2); a.set_ylim(0,1.4); a.set_yticks([0,.5,1]); a.set_xlim(2017.4,2027.2); a.set_xticks([2018,2020,2022,2024,2026]); a.tick_params(axis='x',pad=5); a.set_title('Pulse strength (average = 1)'); grid(a)
a=f.add_subplot(g[2]); b=pd.read_csv('../deep/more/burst.csv'); k=b.d.abs()<.1; a.axhline(0,color=INK2,lw=.9,ls=(0,(4,3))); a.plot(b.d[~k],b.ex[~k],'o',ms=4.2,color=GR,mew=0); a.plot(b.d[k],b.ex[k],'o',ms=5,color=O,mew=0); a.annotate('three filters\nin 90 minutes',(0,1.47),xytext=(9,-3),textcoords='offset points',fontsize=7,color=INK,va='center'); a.set_xlim(-12.5,12.5); a.set_ylim(-1.1,1.8); a.set_yticks([-1,0,1]); a.set_xticks([-10,0,10]); a.set_xticklabels(['7 Aug','17 Aug 2026','27 Aug']); a.set_title('Magnitudes above usual'); grid(a); f.savefig('out/f4.pdf'); f.savefig('out/f4.png',dpi=300)
