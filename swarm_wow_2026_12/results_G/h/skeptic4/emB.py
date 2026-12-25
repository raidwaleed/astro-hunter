import numpy as np,glob
from astropy.io import fits
from scipy.optimize import curve_fit
c=299792.458
def m(x,a,mu,s,d1,s1,b,k):return a*np.exp(-.5*((x-mu)/s)**2)-d1/(1+(x/s1)**2)+b+k*x
for f in sorted(glob.glob('spec/full-spec-10[04][1-5]*.fits')):
    if '109074' in f: continue
    h=fits.open(f);print(f.split('/')[-1])
    for e in list(h[5:])+[h[1]]:
        d=e.data;w=10**d['LOGLAM'];o=[]
        for w0 in(6564.61,4862.68,4341.68):
            q=(abs(w-w0)<90)&(d['IVAR']>0);y=d['FLUX'][q]/np.median(d['FLUX'][q])
            try:
                p,C=curve_fit(m,w[q]-w0,y,[.4,0,3,.3,20,1,0],sigma=1/np.sqrt(d['IVAR'][q])/np.median(d['FLUX'][q]),absolute_sigma=True,bounds=([-1,-12,1,0,5,0,-1],[5,12,9,2,80,3,1]));o.append((round(p[1]/w0*c),round(C[1,1]**.5/w0*c),'amp',round(p[0],2),'+-',round(C[0,0]**.5,2)))
            except Exception as z:o.append('x')
        print('  ',e.name,round(e.header['TAI-BEG']/86400,4) if 'TAI-BEG' in e.header else '',o)
