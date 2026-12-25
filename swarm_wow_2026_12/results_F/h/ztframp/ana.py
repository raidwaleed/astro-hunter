import sys,os,numpy as np,pandas as pd
from scipy.stats import spearmanr
rng=np.random.default_rng(1)
def stats(t,m):
    """yearly-ish (120 d) medians; linear fit"""
    b=np.floor((t-58150)/60).astype(int); u=[k for k in np.unique(b) if (b==k).sum()>=2]
    if len(u)<8: return None
    T=np.array([np.median(t[b==k]) for k in u]); M=np.array([np.median(m[b==k]) for k in u])
    if T[-1]-T[0]<1000: return None
    p=np.polyfit(T,M,1); r=M-np.polyval(p,T)
    return dict(ch=p[0]*(T[-1]-T[0]),rho=spearmanr(T,M)[0],rs=r.std(),r2=1-r.var()/M.var(),nb=len(u),first=np.median(M[:3]),last=np.median(M[-3:]),span=T[-1]-T[0])
def one(x):
    o={}
    for f in ('zg','zr','zi'):
        y=x[(x.filt==f)&(x.err<0.25)]
        s=stats(y.mjd.values,y.mag.values) if len(y)>15 else None
        if s:
            for k,v in s.items(): o[f+'_'+k]=v
            s2=stats(y.mjd.values,rng.permutation(y.mag.values)); o[f+'_nch']=s2['ch'] if s2 else np.nan; o[f+'_nrho']=s2['rho'] if s2 else np.nan
    return o
def cut(d,ch='ch',rho='rho'):
    g=(d['zg_'+ch].abs()>1)&(d['zg_'+rho].abs()>.85); r=(d['zr_'+ch].abs()>0.8)&(d['zr_'+rho].abs()>.85)
    return g&r&(np.sign(d['zg_'+ch])==np.sign(d['zr_'+ch]))
if __name__=='__main__':
    d=pd.read_csv(sys.argv[1]); R=[]
    for s in d.source_id:
        f=f'ztf/{s}.csv'
        if os.path.exists(f):
            o=one(pd.read_csv(f)); o['source_id']=s; R.append(o)
    r=pd.DataFrame(R).merge(d,on='source_id'); r.to_csv(sys.argv[2],index=False)
    two=r.zg_ch.notna()&r.zr_ch.notna(); print('files',len(r),'two-band',two.sum(),'pass',cut(r).sum(),'null shuffled',cut(r,'nch','nrho').sum())
    pd.set_option('display.width',250)
    c='source_id ra dec b gmed tr bp_rp parallax parallax_error pm ruwe zg_ch zg_rho zg_r2 zr_ch zr_rho zr_r2 zr_first zr_last zr_nb cls'.split()
    print(r[cut(r)].sort_values('zr_r2',ascending=False)[c].round(3).to_string())
