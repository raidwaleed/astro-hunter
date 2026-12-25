import sys,io,zipfile,requests,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
ra,dec,tag=sys.argv[1:4]
u=f'https://mast.stsci.edu/tesscut/api/v0.1/'
print([s['sector'] for s in requests.get(u+f'sector?ra={ra}&dec={dec}',timeout=40).json()['results']],flush=True)
for s in sys.argv[4].split(','):
    r=requests.get(u+f'astrocut?ra={ra}&dec={dec}&x=31&y=31&units=px&sector={s}',timeout=100)
    z=zipfile.ZipFile(io.BytesIO(r.content))
    h=fits.open(io.BytesIO(z.read([n for n in z.namelist() if n.endswith('.fits')][0]))); d=h[1].data
    ok=(d['QUALITY']==0)&(np.nansum(d['FLUX'],axis=(1,2))!=0); f=d['FLUX'][ok].astype(float); t=d['TIME'][ok]+56999.5
    bg=np.nanpercentile(f.reshape(len(f),-1),15,axis=1); f=f-bg[:,None,None]; m=np.nanmedian(f,0)
    def ap(y,x,k=2): return np.nansum(f[:,y-k:y+k+1,x-k:x+k+1],axis=(1,2))
    T=ap(15,15); C=[]
    # comparison: local maxima, >5 px from target
    for y in range(3,28):
        for x in range(3,28):
            if max(abs(y-15),abs(x-15))>5 and m[y,x]==m[y-2:y+3,x-2:x+3].max() and m[y,x]>.05*m[15,15]: C.append(ap(y,x))
    n=8; e=np.linspace(t[0],t[-1]+.01,n+1); b=lambda q:np.array([np.nanmedian(q[(t>=e[i])&(t<e[i+1])]) if ((t>=e[i])&(t<e[i+1])).sum()>5 else np.nan for i in range(n)])
    r=lambda q:-2.5*np.log10(b(q)/np.nanmedian(q))*1000
    sl=lambda q:np.polyfit(t-t.mean(),-2500*np.log10(np.clip(q/np.nanmedian(q),.1,10)),1)[0]
    print('S',s,'MJD',round(t[0],1),round(t[-1],1),'targ flux',round(np.median(T)),'ratio/comps',round(np.median(T/np.sum(C,0)),4) if C else None); print('  targ mmag',r(T).round(1),'slope mmag/d',round(sl(T),3)); print('  comp slopes',[round(sl(c),2) for c in C][:14],flush=True)
