import pandas as pd,numpy as np,glob,os
pd.set_option('display.width',250)
r=pd.concat([pd.read_pickle(f) for f in glob.glob('res1/r?.pkl')])
b=pd.read_pickle('sample.pkl').rename(columns={'TICID':'tic'});v=pd.read_pickle('vsx.pkl')[['tic','vname','vtype','vper']]
r=r.merge(b[['tic','Name','GaiaEDR3','SpClass','Plx','G','GMAG','BP-RP','known']],on='tic',how='left').merge(v,on='tic',how='left')
for k,n in(('eb','frequency'),('nss','period')):
    f=f'dr4_{k}.csv'
    if os.path.exists(f):
        d=pd.read_csv(f).drop_duplicates('source_id');d['GaiaEDR3']=d.source_id.astype(str);r=r.merge(d[['GaiaEDR3',n]].rename(columns={n:f'{k}_{n}'}),on='GaiaEDR3',how='left')
L=[l.rstrip('\n').split('\t') for l in open('dl/k_ApJ_928_20.tsv')]
L=[l for l in L if len(l)==8 and l[0].strip().isdigit()]
q=pd.DataFrame([[int(l[0]),float(l[3] or 'nan') if l[3].strip() else np.nan,l[4].strip()] for l in L],columns=['tic','bper','btype']).drop_duplicates('tic')
r=r.merge(q,on='tic',how='left')
r['sdip']=r.dip/r.esc
r.to_pickle('ranked.pkl')
C=['tic','Name','SpClass','G','BP-RP','GMAG','crowd','nsec','ps','p_ps','a1','a2','dip','sdip','bump','dz','dn','ddep','vtype','vper','btype']
if __name__=='__main__':
    print(len(r),'ps>20:',(r.ps>20).sum())
    c=r[r.vtype.fillna('').str.contains('EA/HW')];print('HW ctrl',len(c),(c.ps>20).sum());print(c[C].head(12).round(3).to_string())
