# how deep is the dip on the neighbour itself?  flux lost in a 3x3 pixel box round it, over the flux its magnitude predicts
import sys,numpy as np,pandas as pd,concurrent.futures as cf
import pixels,multisector_tce_rescue as H
q=pd.read_pickle('w7/pass_lists.pkl').set_index('tic').loc[290365679];h=pd.read_pickle('w7/hosts.pkl').set_index('tic').loc[290365679]
def f(s):
    try:
        t,c,w=H._read_ffi_cutout(H.make_session(),q.ra,q.dec,s);x,y=[int(round(float(v))) for v in w.all_world2pix(h.ra,h.dec,0)]
        ap=c[:,y-1:y+2,x-1:x+2].sum((1,2));ph=(t-q.t0+q.p/2)%q.p-q.p/2;D=[]
        for n in np.unique(np.round((t-q.t0)/q.p)):
            k=np.round((t-q.t0)/q.p)==n;i=k&(abs(ph)<q.dur*.4);o=k&(abs(ph)>q.dur*.7)&(abs(ph)<q.dur*2.5)
            if i.sum()>2 and o.sum()>5:D.append(np.nanmedian(ap[o])-np.nanmean(ap[i]))
        return s,len(D),np.mean(D),np.std(D)/max(1,len(D)-1)**.5
    except Exception as e:return s,0,repr(e)[:80],0
F=10**((20.44-h.hT)/2.5);S=list(pd.read_pickle('w7/targets.pkl').set_index('tic').sec[290365679])[-4:]
with cf.ThreadPoolExecutor(4) as e:
    for s,n,d,er in e.map(f,S):print(s,n,'dips', d if isinstance(d,str) else 'flux lost %.1f +- %.1f e/s = %.1f%% of the neighbour (about 60-70%% of the light falls in the box)'%(d,er,100*d/F))
