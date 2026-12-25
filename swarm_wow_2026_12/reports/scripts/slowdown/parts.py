import io,contextlib,numpy as np
src=open('/tmp/claude-0/s/692694774942/scratchpad/deep/more/final.py').read().split("print('scale 1 = average")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
cp=co[nC:]; grp={'main tone':[0,1],'orbital sidebands':[2,3,4,5,6,7,8,9],'half-period tone':[10,11],'everything':list(range(12))}
print('template amplitudes 2018-2025 (mag): main %.3f half-period %.3f sidebands %s'%(np.hypot(*cp[:2]),np.hypot(*cp[10:12]),np.round(np.hypot(cp[2:6],cp[6:10]),3)))
for n_,ix in grp.items():
    for lab,g in(('slowdown',0.),('constant',Bx(0)%1)):
        M=(cp[ix]@basis(tt,g,f,fd)[ix])[None,:]; v,V,c,_=fit(M,keep,ss); print('%-18s %-9s scale %.2f +- %.2f'%(n_,lab,v[-1],np.sqrt(V[-1,-1])),end=' | ')
    print()
p=2*np.pi*(f*tt+.5*fd*tt*tt)
v,V,c,_=fit(np.array([np.cos(2*p),np.sin(2*p)]),keep,ss); ph=(np.arctan2(-v[-1],-v[-2])/2/np.pi)%1; amp=np.hypot(v[-1],v[-2]); ref=(np.arctan2(-cp[11],-cp[10])/2/np.pi)%1
print('half-period tone alone: amp %.3f, improvement %.1f, phase %.3f +- %.3f of its own cycle; slowdown predicts %.3f, constant %.3f'%(amp,c0-c,ph,np.sqrt(np.trace(V[-2:,-2:])/2)/amp/2/np.pi,ref,(ref+2*Bx(0))%1))
