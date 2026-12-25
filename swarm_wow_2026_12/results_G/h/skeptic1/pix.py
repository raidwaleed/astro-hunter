from a import *; import zipfile,io
from astropy.wcs import WCS
tic,s,ra,dec,f0,NH=int(sys.argv[1]),int(sys.argv[2]),*map(float,sys.argv[3:6]),int(sys.argv[6])
fo,T0=np.load(f'orb_{tic}.npy'); z=zipfile.ZipFile(f'lc/cut_{tic}_{s}.zip')
for nm in z.namelist()[:1]:
    h=fits.open(io.BytesIO(z.read(nm))); d=h[1].data; g=(d['QUALITY']==0)&(np.nansum(d['FLUX'],axis=(1,2))>0); t=np.array(d['TIME'][g],float); F=np.array(d['FLUX'][g],float)
    F-=np.sort(F.reshape(len(F),-1),axis=1)[:,:25].mean(1)[:,None,None]
    w=WCS(h[2].header); x0,y0=w.all_world2pix(ra,dec,0); n=F.shape[1]
    fl=[f0+k*fo for k in (-1,0,1)]; A=design(t,list(fo*np.arange(1,NH+1))+fl,6); C=np.linalg.lstsq(A,F.reshape(len(F),-1),rcond=None)[0]
    m=F.mean(0); i=6+2*NH+2
    # reference phase from the target pixel sum
    yy,xx=np.mgrid[:n,:n]; ap=(np.hypot(xx-x0,yy-y0)<2).ravel(); c0=C[i,ap].sum()+1j*C[i+1,ap].sum(); p=(C[i]+1j*C[i+1])*np.conj(c0)/abs(c0); p=p.real
    o=C[6+2]+1j*C[6+3]; oo=o[ap].sum(); q=(o*np.conj(oo)/abs(oo)).real
    m0=(m-np.median(m)).ravel()
    def cen(v,r=2.6):
        gg=(np.hypot(xx-x0,yy-y0)<r).ravel(); v=v*gg; return (v*xx.ravel()).sum()/v.sum(),(v*yy.ravel()).sum()/v.sum()
    print(nm,'target pix %.2f %.2f'%(x0,y0),'centroids flux',np.round(cen(m0),2),'puls',np.round(cen(p),2),'orbital 2forb',np.round(cen(q),2),'amp/flux %.2f mmag'%(abs(c0)/m0[ap].sum()*1e3))
    e=np.abs((C[i]+1j*C[i+1])*np.conj(c0)/abs(c0)).reshape(n,n)
    print(np.round(p.reshape(n,n)[3:10,3:10],1))
    # bootstrap centroid: off-frequency noise
    N=[]
    for df in (0.31,0.37,0.43,-.29,-.41,.53):
        a2=np.exp(-2j*np.pi*(f0+df)*(t-t[0])); R=F.reshape(len(F),-1)-A@C; N.append(2*(R.T@a2).real/len(t))
    N=np.array(N); print('centroid scatter from noise',np.std([cen(p+v) for v in N],axis=0).round(2))
