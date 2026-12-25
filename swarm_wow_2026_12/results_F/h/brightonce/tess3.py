# field-star control + pixel localisation of the 0.7-1.7 c/d signal
import sys,io,zipfile,requests,numpy as np,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits
from scipy.ndimage import median_filter
ra,dec,tag=sys.argv[1:4]
for s in sys.argv[4].split(','):
    r=requests.get(f'https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={ra}&dec={dec}&x=31&y=31&units=px&sector={s}',timeout=100)
    z=zipfile.ZipFile(io.BytesIO(r.content)); h=fits.open(io.BytesIO(z.read([n for n in z.namelist() if n.endswith('.fits')][0]))); d=h[1].data
    ok=(d['QUALITY']==0)&(np.nansum(d['FLUX'],axis=(1,2))!=0); f=d['FLUX'][ok].astype(float); t=d['TIME'][ok]+56999.5
    f=f-np.nanpercentile(f.reshape(len(f),-1),15,axis=1)[:,None,None]
    k=round(1/24/np.median(np.diff(t))) or 1; n=len(f)//k*k; f=np.nanmean(f[:n].reshape(-1,k,31,31),1); m0=np.nanmedian(f,0)
    def lc(y,x,w=1):
        T=np.nansum(f[:,y-w:y+w+1,x-w:x+w+1],axis=(1,2)); T=1000*(T/median_filter(T,49)-1); return T
    rob=lambda q:1.4826*np.median(abs(q-np.median(q)))
    T=lc(15,15); C=[]
    for y in range(3,28):
        for x in range(3,28):
            if max(abs(y-15),abs(x-15))>4 and m0[y,x]==m0[y-2:y+3,x-2:x+3].max() and m0[y,x]>.04*m0[15,15]:
                c=lc(y,x); g=(abs(T)<30)&(abs(c)<60); C.append((round(m0[y,x]/m0[15,15],2),round(rob(c),2),round(np.corrcoef(T[g],c[g])[0,1],2)))
    # difference image amplitude
    g=abs(T)<30; D=np.array([[np.dot(T[g]-T[g].mean(),f[g,y,x]-median_filter(f[:,y,x],49)[g])/np.dot(T[g],T[g])*1000 for x in range(11,20)] for y in range(11,20)])
    yy,xx=np.mgrid[11:20,11:20]; P=np.clip(D,0,None); M=np.clip(m0[11:20,11:20],0,None)
    core=(abs(yy-15)<=2)&(abs(xx-15)<=2)
    print('S',s,'target rms',round(rob(T),2),'field (rel flux,rms,corr)',C[:8],'signal centroid',round((P*yy)[core].sum()/P[core].sum(),2),round((P*xx)[core].sum()/P[core].sum(),2),'star',round((M*yy)[core].sum()/M[core].sum(),2),round((M*xx)[core].sum()/M[core].sum(),2),flush=True)
