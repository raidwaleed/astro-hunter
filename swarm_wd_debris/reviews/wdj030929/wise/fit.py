"""Fit native pixels. Angles in arcseconds on the plane tangent to the Gaia J2016 location."""
import numpy as np
import csv,sys,json
from pathlib import Path
from scipy.optimize import minimize
from collections import Counter
def readband(b):
    samples=[dict(np.load(f)) for f in sorted(Path('cache').glob('*-%d.npz'%b))]
    return {k:np.array([s[k] for s in samples]) for k in samples[0] if k!='refs'}
def colors():
    inp=[x for x in open('raw/A168.tsv') if x.strip() and not x.startswith('#')]
    k=next(i for i,x in enumerate(inp) if x.startswith('RA_ICRS'))
    vs=[]
    for row in csv.DictReader([inp[k]]+inp[k+3:],delimiter='\t'):
        try:
            if abs(float(row['Teff'])-10433)<600 and abs(float(row['logg'])-8.45)<.35:
                vs.append([float(row['Gmag'])-float(row['W%dmagMod'%b]) for b in (1,2)])
        except ValueError:pass
    return np.median(vs,axis=0)
def fractions():
    return 10**(-.4*((18.7386-colors())-np.array([16.394,15.918])))
class Fit:
    def __init__(self,d,width=1,beta=3,rad=5.6,register=True,neighbor=True):
        self.d=d
        self.ep, self.ix=np.unique(d['ep'],return_inverse=True)
        self.n=len(self.ep)
        self.m=d['mat']
        self.vel=np.stack((d['e'],d['n']),axis=1)
        self.x,self.y=d['x'],d['y']
        if not register:
            self.x=self.x+d['shift'][:,0,None]
            self.y=self.y+d['shift'][:,1,None]
        self.w=d['width'][:,None]*width*np.sqrt((2**(1/3)-1)/(2**(1/beta)-1))
        self.beta=beta
        keep=d['mask']&(self.x**2+self.y**2<rad**2)
        self.weight=keep/d['sig'][:,None]
        self.scale=10**(.4*(d['zp'][:,None]-16))
        back=[np.ones_like(self.x),self.x,self.y]
        if neighbor:back.append(self.psf(d['near']))
        design=np.stack(back,axis=2)*self.weight[:,:,None]
        self.Q=np.linalg.qr(design,mode='reduced')[0]
        self.obs=self.project(d['z'])
    def psf(self,r):
        r2=(self.x-r[:,0,None])**2+(self.y-r[:,1,None])**2
        return (self.beta-1)/(np.pi*self.w**2)*(1+r2/self.w**2)**(-self.beta)
    def project(self,z):
        a=z*self.weight
        v=np.einsum('ijk,ij->ik',self.Q,a)
        return a-np.einsum('ijk,ik->ij',self.Q,v)
    def plane(self,off):
        r=np.einsum('ijk,ik->ij',self.m,off+0*self.vel)
        return self.project(self.psf(r)*self.scale)
    def parts(self,p,frac,mode='mix'):
        if mode=='mix':
            base=self.plane([0.,0.])
            return frac*base+(1-frac)*self.plane(p[:2]-self.vel)
        if mode=='speed':return self.plane(p[:2]+(p[2]-1)*self.vel)
        return self.plane(p[:2]+(frac-1)*self.vel)
    def profile(self,z,obs=None,weights=1):
        if obs is None:obs=self.obs
        a=np.bincount(self.ix,(z*obs).sum(axis=1)*weights,minlength=self.n)
        b=np.bincount(self.ix,(z*z).sum(axis=1)*weights,minlength=self.n)
        f=np.maximum(a,0)/np.maximum(b,1.e-12)
        return f*a,f
    def optimize(self,frac,mode='mix',subset=None,obs=None,weights=1):
        if subset is None:subset=np.ones(self.n)
        def obj(p):
            z=self.parts(p,frac,mode)
            return -self.profile(z,obs,weights)[0]@subset
        p0=[0.,0.,1.] if mode=='speed' else [0.,0.]
        bounds=[(-2.5,2.5),(-2.5,2.5)]+([(-3.,4.)] if mode=='speed' else [])
        r=minimize(obj,p0,method='L-BFGS-B',bounds=bounds,options={'ftol':1.e-11})
        return r.x,-r.fun
    def gap(self,f):
        moving,sm=self.optimize(1.,'track')
        fixed,sf=self.optimize(f)
        return sm-sf,moving,fixed
    def cv(self,f):
        rows=[]
        for j,ep in enumerate(self.ep):
            mask=np.ones(self.n);mask[j]=0
            ps=[]
            for v,md in [(1.,'track'),(f,'mix')]:
                p,_=self.optimize(v,md,mask)
                ps.append(self.profile(self.parts(p,v,md))[0][j])
            rows.append((str(ep),int(sum(self.ix==j)),*ps,ps[0]-ps[1]))
        return rows
if __name__=='__main__':
    print('photospheric fractions',fractions())
    for b,f in enumerate(fractions(),1):
        d=readband(b)
        fit=Fit(d)
        print('Band',b,len(d['x']),Counter(d['ep']))
        print('gap, moving and stationary offsets',fit.gap(f))
        print('speed',fit.optimize(f,'speed'))
        print('scores and flux',fit.profile(fit.plane([0,0])))
        print('cv',np.round([r[-1] for r in fit.cv(f)],2))

