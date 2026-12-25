import numpy as np,pandas as pd
def binv(d):
    q=(d.qual_frame.values>0)&(d.qi_fact.values>0)&(d.saa_sep.values>0)&np.isin(d.moon_masked.astype(str).values,['0','00'])
    if q.sum()<30: return None
    mj=d.mjd.values[q]; o=np.argsort(mj); I=np.where(q)[0][o]; mj=mj[o]
    cc=d.cc_flags.astype(str).str.zfill(4).values[I].astype('U4'); A=np.array([[c[0]=='0',c[1]=='0'] for c in cc])
    M=[d[b+'mpro'].values.astype(float)[I] for b in ('w1','w2')]; S=[d[b+'sigmpro'].values.astype(float)[I] for b in ('w1','w2')]
    ra,de=d.ra.values[I],d.dec.values[I]; e=np.r_[0,np.where(np.diff(mj)>60)[0]+1,len(mj)]
    out=[]
    for a,b in zip(e[:-1],e[1:]):
        r=[np.median(mj[a:b]),np.median(ra[a:b]),np.median(de[a:b])]
        for i in (0,1):
            m=M[i][a:b]; s=S[i][a:b]; g=A[a:b,i]&np.isfinite(m)&np.isfinite(s); m=m[g]; n=len(m)
            if n>2:
                md=np.median(m); r+=[md,1.25*max(1.4826*np.median(np.abs(m-md)),.7*np.median(s[g]))/np.sqrt(n),n]
            else: r+=[np.nan,np.nan,n]
        out.append(r)
    return pd.DataFrame(out,columns=['mjd','ra','dec','w1','w1e','w1n','w2','w2e','w2n'])
