import numpy as np,measure as M,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from lc import load_star
O='/home/user/astro-hunter/swarm_tess_planets/wave6_hunt_2026_12/observing_request/'
P,T=3.233195,4528.0590;p0,t00,dur=3.233186,1.59232,.058256
INK,INK2='#191919','#666666';plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'text.color':INK,'axes.labelcolor':INK2,'xtick.color':INK2,'ytick.color':INK2,'axes.edgecolor':'#cccccc'})
m,s=load_star(276217653,[],'cache');c=M.clean_masked(s,'det',p0,t00,dur)
t,r=(np.concatenate([x[k] for x in c]) for k in(1,2));h=((t-T+P/2)%P-P/2)*24
def bins(h,r,w):
    e=np.arange(-4-w/2,4+w,w);X=[]
    for a in e[:-1]:
        j=(h>=a)&(h<a+w)
        if j.sum()>4:X.append((a+w/2,r[j].mean()*1e3,1.4826*np.median(abs(r[j]-np.median(r[j])))/np.sqrt(j.sum())*1e3))
    return np.array(X).T
o=[]
for sc in(11,38):
    z=np.load(f'ho_276217653_{sc}.npz');n=round(((1610 if sc==11 else 2347)-t00)/p0);o.append((z['h']+((t00+n*p0)-(T+(n-1400)*P))*24,z['r']*1e-6))
ho=np.concatenate([a for a,_ in o]);ro=np.concatenate([b for _,b in o])
f,ax=plt.subplots(1,2,figsize=(6.0,2.35),sharey=True)
for a,(hh,rr,w,ti,co) in zip(ax,((h,r,.25,'Sectors searched (65, 102, 103)','#257de0'),(ho,ro,.5,'Sectors not searched (11, 38)','#f47230'))):
    x,y,e=bins(hh,rr,w);y=y-np.median(y[abs(x)>1.2]);a.axhline(0,color='#dddddd',lw=.8,zorder=0);a.errorbar(x,y,e,fmt='o',ms=4,color=co,ecolor=co,elinewidth=1,mec='white',mew=.6)
    a.set_title(ti,loc='left',fontsize=8.5,color=INK);a.set_xlabel('Hours from predicted mid-transit');a.set_xlim(-4,4)
    for k in('top','right'):a.spines[k].set_visible(False)
ax[0].set_ylabel('Change in brightness (ppt)');f.tight_layout();f.savefig(O+'fold.svg');f.savefig('fold.png',dpi=130)
R=[]
for l in open('nb276.tsv'):
    p=l.rstrip('\n').split('\t')
    if len(p)>5 and p[1].strip().isdigit():R.append((float(p[0]),p[1],float(p[2]),float(p[3]),float(p[4]),p[5]))
R.sort();G0=R[0][4];ra0,de0=R[0][2],R[0][3];lim=G0-2.5*np.log10(.0045)
can=[q for q in R[1:] if q[4]<lim];print('candidates within 60":',len([q for q in can if q[0]<=60]),'lim',lim)
g,a=plt.subplots(figsize=(2.75,2.75))
for q in R:
    x=(q[2]-ra0)*np.cos(np.radians(de0))*3600;y=(q[3]-de0)*3600
    a.scatter(x,y,s=max(4,(21.5-q[4])**2*2.6),color='#257de0' if q is R[0] else ('#777777' if q[4]<lim else '#cccccc'),ec='white',lw=.6,zorder=3)
    if q is R[0]:a.annotate('target',(x,y),(x+5,y-9),fontsize=7.5)
    if 15<q[0]<16:a.annotate('G 18.3, 15.6"',(x,y),(x-4,y-3),fontsize=7);print('nearest at',x,y,q)
    if q[4]<13.5 and q[0]>1:a.annotate('G 13.2, 40"',(x,y),(x+4,y+4) if x<0 else (x+26,y+5),fontsize=7);print('bright',x,y)
a.set_xlim(62,-62);a.set_ylim(-62,62);a.set_aspect('equal');a.set_xlabel('East offset (arcsec)');a.set_ylabel('North offset (arcsec)')
for k in('top','right'):a.spines[k].set_visible(False)
g.tight_layout();g.savefig(O+'field.svg');g.savefig('field.png',dpi=130)
for q in can[:8]:print('%.1f G%.1f need %.0f%%'%(q[0],q[4],.45*10**(.4*(q[4]-G0))))
