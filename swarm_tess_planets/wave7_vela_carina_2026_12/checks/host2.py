import pixels
import numpy as np,pandas as pd,concurrent.futures as cf,multisector_tce_rescue as H,pickle
q=pd.read_pickle('w7/pass_lists.pkl').set_index('tic').loc[290365679];h=pd.read_pickle('w7/hosts.pkl').set_index('tic').loc[290365679];F=10**((20.44-h.hT)/2.5)
S=list(pd.read_pickle('w7/targets.pkl').set_index('tic').sec[290365679])
def f(s):
    for k in range(2):
        try:
            t,c,w=H._read_ffi_cutout(H.make_session(),q.ra,q.dec,s);x,y=[int(round(float(v))) for v in w.all_world2pix(h.ra,h.dec,0)]
            return s,t,c[:,y-1:y+2,x-1:x+2].sum((1,2))
        except Exception as e:z=repr(e)
    return s,None,z
def dips(t,a,P,T):
    D=[]
    n=np.round((t-T)/P);ph=t-T-n*P
    for m in np.unique(n):
        k=n==m;i=k&(abs(ph)<q.dur*.4);o=k&(abs(ph)>q.dur*.7)&(abs(ph)<q.dur*3)
        if i.sum()>=2 and (o&(ph<0)).sum()>2 and (o&(ph>0)).sum()>2:
            c=np.polyfit(ph[o],a[o],1);r=a-np.polyval(c,ph);s=1.4826*np.nanmedian(abs(r[o]));D.append((m,-np.nanmean(r[i]),max(s,1e-3)/i.sum()**.5*1.4))
    return D
with cf.ThreadPoolExecutor(7) as e:L=list(e.map(f,S))
pickle.dump(L,open('w7/host_lc.pkl','wb'));A={}
for tag,T in(('dip',q.t0),('half way',q.t0+q.p/2)):
    al=[]
    for s,t,a in L:
        if t is None:print(s,a[:80]);continue
        g=np.isfinite(t)&np.isfinite(a);d=dips(t[g],a[g],q.p,T);al+=d
        if d and tag=='dip':d=np.array(d);w=1/d[:,2]**2;print('  S%d %d dips %.2f%% +- %.2f%%'%(s,len(d),100*(d[:,1]*w).sum()/w.sum()/F,100*w.sum()**-.5/F))
    d=np.array(al)
    for nm,k in(('all',d[:,0]==d[:,0]),('odd',d[:,0]%2==1),('even',d[:,0]%2==0)):
        w=1/d[k,2]**2;print(tag,nm,k.sum(),'%.2f%% +- %.2f%%'%(100*(d[k,1]*w).sum()/w.sum()/F,100*w.sum()**-.5/F))
