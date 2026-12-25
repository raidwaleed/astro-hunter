import numpy as np,sys,os,glob
def state(th,T):
    # continuous unwrapped angle; horseshoe: never crosses 0, passes 180, spans L3,L4,L5 with turning points on both sides
    u=np.degrees(np.unwrap(np.radians(th),axis=0)); return u
for f in sys.argv[1:]:
    if not os.path.exists(f): continue
    z=np.load(f);T=z['T'];th=z['th'];u=state(th,T);n=th.shape[1]
    w=np.floor(u/360)-np.floor(u[0]/360)     # nonzero => crossed 0 deg
    cross=np.where((w!=0).any(0),np.abs(T)[np.argmax(w!=0,axis=0)],np.inf)
    lo=[];hi=[];per=[];nt=[]
    for k in range(n):
        m=np.abs(T)<cross[k];x=th[m,k];lo.append(x.min());hi.append(x.max())
        s=np.sign(x-180);c=np.where(np.diff(s)!=0)[0];t=np.abs(T[m][c]);
        if len(t)>1:
            t=t[np.r_[True,np.diff(t)>200]];nt.append(len(t))
            if len(t)>2: per.append(2*np.mean(np.diff(t)))
        else: nt.append(len(t))
    print(f,'n',n,'span',T[-1]);print('  never cross 0deg in span:',np.isinf(cross).sum(),'; for >1000/2000/4000 yr:',[(cross>v).sum() for v in(1000,2000,4000)],' median exit',np.median(cross))
    print('  nominal cross',cross[0],'lo/hi %.1f %.1f'%(lo[0],hi[0]),' lo range %.1f-%.1f med %.1f hi med %.1f'%(min(lo),max(lo),np.median(lo),np.median(hi)),' L3 crossings med',np.median(nt),'min',min(nt),' period med %.0f (%.0f-%.0f)'%((np.median(per),min(per),max(per)) if per else (0,0,0)))
    if 'yark' in f:
        for d in np.unique(z['da']): k=z['da']==d;print('   da/dt %+.0e: exits'%d,cross[k],'lo',np.round(np.array(lo)[k],1))
    if 'W_' in f:
        v=(th+180)%360-180;ex=np.array([np.abs(T)[np.argmax(np.abs(v[:,k])>90)] if (np.abs(v[:,k])>90).any() else np.inf for k in range(n)]);print('  QS: |dl|<90 lasts: median',np.median(ex),'>200:',(ex>200).sum(),'>1000:',(ex>1000).sum(),'whole:',np.isinf(ex).sum(),' at t0',v[0,:5].round(1),' first 1000yr nominal',v[:100:10,0].round(0))
