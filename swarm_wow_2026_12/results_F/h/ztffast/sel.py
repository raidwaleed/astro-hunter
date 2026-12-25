import pandas as pd,numpy as np,glob
L=[]
for f in sorted(glob.glob('gf_*.tsv')):
    try: x=pd.read_csv(f,sep='\t',comment='#',skiprows=0,dtype=str,on_bad_lines='skip').iloc[2:]
    except Exception as e: print(f,e); continue
    L.append(x)
d=pd.concat(L); d.columns=[c.strip() for c in d.columns]
sid=d.GaiaEDR3.str.strip(); d=d.apply(pd.to_numeric,errors='coerce'); d['source_id']=pd.to_numeric(sid,errors='coerce').astype('Int64'); d=d[d.source_id.notna()&d.Plx.gt(0)].drop_duplicates('source_id')
d['ra']=d.RA_ICRS;d['dec']=d.DE_ICRS;d['bprp']=d.BPmag-d.RPmag;d['MG']=d.Gmag+5*np.log10(d.Plx/100)
d['sc']=d.e_FG/d.FG*np.sqrt(d.o_Gmag)
b=np.round(d.Gmag*5)/5; ls=np.log10(d.sc); med=ls.groupby(b).transform('median'); mad=(ls-med).abs().groupby(b).transform('median')*1.4826
d['ex']=(ls-med)/mad; d['sint']=np.sqrt(np.clip(d.sc**2-(10**med)**2,0,None))
d.to_pickle('gf.pkl'); print(len(d)); print(d.groupby(np.floor(d.Gmag)).agg(n=('sc','size'),med=('sc','median'),x3=('ex',lambda v:(v>3).sum()),x5=('ex',lambda v:(v>5).sum())))
print('hot', ((d.ex>3)&(d.bprp<0.6)).sum(), 'sint>3%&ex>3',((d.ex>3)&(d.sint>0.03)).sum())
