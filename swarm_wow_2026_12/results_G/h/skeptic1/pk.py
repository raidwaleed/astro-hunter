import numpy as np
z=np.load('ps_2442382.npz'); f,S=z['f'],z['S']; df=f[1]; D,Ep=np.load('dn.npy'); nm=220.5
def sm(x,w): n=max(1,int(round(w/df))); n+=1-n%2; return np.convolve(x,np.ones(n)/n,'same')
s=sm(S,.05); g=(f>175)&(f<262); th=4.2
P=[]; x=np.where(g,s,0).copy()
while x.max()>th:
    i=x.argmax(); P.append((f[i],s[i])); x[np.abs(f-f[i])<.45]=0
P=np.array(sorted(P)); n0=nm/D-Ep
u=P[:,0]/D-Ep; n=np.rint(u-.004*(u-n0)**2); e=u-.004*(u-n0)**2-n
l02=((np.abs(e)<.035)|(np.abs(e+.125)<.035)); 
print('peaks',[(round(a,2),round(b,1),round(c,2)) for (a,b),c in zip(P,e)])
Q=P[~l02]; print('dipole candidates',len(Q),Q[:,0].round(2)); np.save('q.npy',Q)
v=np.arange(170,268,.01)
def modes(dpi,q,eg,d1,al=.004):
    x=v/D-Ep; n=x-al*(x-n0)**2; tp=np.pi*(n-.5-d1); tg=np.pi*(1e6/v/dpi-eg)
    F=np.sin(tp)*np.cos(tg)-q*np.cos(tp)*np.sin(tg); i=np.where(F[:-1]*F[1:]<0)[0]; return v[i]-F[i]*.01/(F[i+1]-F[i])
dp=np.arange(70,120,.25); out=[]
for d in dp:
    b=(9e9,)
    for eg in np.arange(0,1,.04):
        for d1 in np.arange(-.06,.061,.02):
            for q in (.11,.15,.19):
                m=modes(d,q,eg,d1); r=np.abs(Q[:,0][:,None]-m).min(1); c=np.minimum(r,.5)**2; c=np.sqrt(c.mean())
                if c<b[0]: b=(c,d,q,eg,d1,(r<.15).sum())
    out.append(b)
O=np.array(out); o=O[O[:,0].argsort()]
print('rms(uHz, capped .5) dpi q eg d01 n<0.15'); print(o[:8].round(3)); 
for a,b in ((72,76),(80,84),(84,87),(87,90),(90,94),(94,96),(96,99),(99,103),(103,110)):
    k=O[(O[:,1]>=a)&(O[:,1]<b)]; print(a,b,k[k[:,0].argmin()].round(3))
# refine best
from scipy.optimize import minimize
b=o[0]; r=minimize(lambda p:np.mean(np.minimum(np.abs(Q[:,0][:,None]-modes(*p)).min(1),.4)**2),b[1:5],method='Nelder-Mead',options=dict(initial_simplex=[b[1:5]+np.array(x) for x in ((0,0,0,0),(.2,0,0,0),(0,.03,0,0),(0,0,.05,0),(0,0,0,.02))]))
m=modes(*r.x); print('refined',r.x.round(3),'rms',r.fun**.5); print('resid',[ (round(a,2),round(float((a-m)[np.abs(a-m).argmin()]),2)) for a in Q[:,0]])
