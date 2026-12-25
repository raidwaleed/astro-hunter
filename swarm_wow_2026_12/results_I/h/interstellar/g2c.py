from refit import *
d=load('dl/1003926.json'); o=parse('C/1951 G2')
for lab,s in [('5/2/1.5',[5]*3+[2]*3+[1.5]*3),('8/3/2',[8]*3+[3]*3+[2]*3),('10/3/3',[10]*3+[3]*3+[3]*3),('eq1.2',[1.2]*9)]:
    s=np.array(s,float); F=fit(d,o,'grav',s); a,e,fo=orig(d,F,200); print(lab,'chi2 %.2f dof %d orig %.0f +- %.0f open %.3f'%(F['chi2'],F['dof'],a,e,fo),flush=True)
    # forced: project along covariance to target t, re-evaluate true chi2
    f=lambda p:invA(go(p[:6],d['ep'],F['ngt'](p[6:]))[0])*1e6
    C=F['C']; sd=np.sqrt(np.diag(C)); g=np.array([(f(F['p']+np.eye(6)[k]*sd[k]*.01)-f(F['p']-np.eye(6)[k]*sd[k]*.01))/(.02*sd[k]) for k in range(6)])
    for t in (0,40,100,300):
        p=F['p'].copy()
        for _ in range(4): p=p+C@g/(g@C@g)*(t-f(p))
        r=model(p,d['ep'],o,F['ngt']); print('   forced',round(f(p),1),'chi2 %.2f'%(((r/np.r_[s,s])**2).sum()),np.round(r.reshape(2,-1),1).tolist(),flush=True)
