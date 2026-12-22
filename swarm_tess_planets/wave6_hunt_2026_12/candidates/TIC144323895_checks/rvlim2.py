"""Heaviest companion on the transit orbit allowed by Gaia DR4's velocity scatter.  P Mstar err n like.csv"""
import numpy as np,csv,sys
P,Ms,obs=map(float,sys.argv[1:4]);n=int(sys.argv[4]);rng=np.random.default_rng(3)
r=[x for x in csv.DictReader(open(sys.argv[5])) if x['radial_velocity_error'] and x['rv_nb_transits']];e=np.array([[float(x['radial_velocity_error']),float(x['rv_nb_transits'])] for x in r]);s=e[:,0]*np.sqrt(e[:,1]*2/np.pi)
print('like stars',len(e),'error quartiles',np.percentile(e[:,0],[5,25,50,75,95]).round(2),'per-visit scatter: star %.2f, like stars median %.2f'%(obs*np.sqrt(n*2/np.pi),np.median(s)))
s=s[s<np.percentile(s,90)];N=30000
for m in(2,5,8,10,13,15,20,25,30,40,60,80):
    q=m*9.543e-4;K=212.9*q*P**(-1/3)*(Ms+q)**(-2/3);v=rng.normal(size=(N,n))*rng.choice(s,N)[:,None]+K*np.sin(rng.uniform(0,2*np.pi,(N,n)))
    print(m,'MJup K %.2f km/s P(scatter this small) %.4f'%(K,(np.sqrt(np.pi/2)*v.std(1,ddof=1)/np.sqrt(n)<=obs).mean()))
