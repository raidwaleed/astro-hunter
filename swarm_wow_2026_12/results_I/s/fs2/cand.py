import pandas as pd,glob,numpy as np,sys
r=pd.concat([pd.read_csv(f,on_bad_lines='warn') for f in glob.glob('out_*.csv')]).drop_duplicates('num'); r=r[pd.to_numeric(r.b1,errors='coerce').notna()].astype(float)
al=lambda f,g:np.min([abs(abs(f-g)-k) for k in (0,1.0027,2.0055,3.008)],0)<.03
r['ind']=np.where(al(r.f1,r.f2),np.where(al(r.f1,r.f3),-7.5,r.b3),r.b2)   # best peak that is not a daily alias
r['P']=48/r.f1; S=pd.read_csv('../h/fastspin/sample.csv').set_index('number_mp'); r['H']=r.num.map(S.H)
print('searched',len(r),'nulls',r.nb.notna().sum(),'null quantiles b1',r.nb.quantile([0,.001,.01,.05,.5]).round(1).tolist())
for c in(-9,-10,-11,-12,-14,-16,-20): print('b1<',c,'real',(r.b1<c).sum(),'null',(r.nb<c).sum(),'scaled',round((r.nb<c).sum()*len(r)/max(1,r.nb.notna().sum()),1))
c=r[(r.b1<-10)].sort_values('b1'); pd.set_option('display.width',200)
print(c[['num','H','nm','sig','b1','P','f1','a1','b2','f2','b3','f3','ng','g1','gb','tm','tg','tf']].round(3).head(int(sys.argv[1]) if len(sys.argv)>1 else 45).to_string(index=False)); c.to_csv('cand.csv',index=False)
