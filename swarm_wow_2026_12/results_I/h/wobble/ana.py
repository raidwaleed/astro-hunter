import pandas as pd,glob,numpy as np
d=pd.concat([pd.read_csv(f) for f in glob.glob('dl/res_*.csv')]).drop_duplicates('num'); 
det=pd.read_csv('astrometric_satellite_detections.csv'); offi=set(det.number_mp)
d['off']=d.num.isin(offi); d['gap']=d.lp2-d.lp
print('objects',len(d),'max num',d.num.max(),'official',d.off.sum())
s=d[(d.num>1000)]
for c in (-6,-7,-8,-9,-10,-11,-12,-14): print(c,'real',(s.lp<c).sum(),'window-null',(s.nw_lp<c).sum(),'of',s.nw_lp.notna().sum(),'shuffle-null',(s.ns_lp<c).sum(),'of',(s.ns_lp<0).sum(), 'real&P>5',((s.lp<c)&(s.P>5)).sum(),'null&P>5',((s.nw_lp<c)&(s.nw_P>5)).sum(),'official',(s.off&(s.lp<c)).sum())
d['opd']=d.num.map(det.sort_values('p_value').groupby('number_mp').wobble_period.first()/24)

d.to_parquet('all.parquet')
import re
def nums(fn,sep): 
    o={}
    for l in open(fn,errors='ignore'):
        m=re.match(r'\s*(\d+)\s*'+sep+r'\s*([-\d.]+)',l)
        if m: o.setdefault(int(m[1]),[]).append(m[2])
    return o
L24=nums('dl/lib24.tsv','\t'); F343=nums('dl/fpr343.csv',','); TR=nums('dl/fprtrend.csv',',')
J=set(int(x) for x in re.findall(r'\((\d+)\)',open('dl/j_astmoontable.html.txt').read())); JQ=set(int(x) for x in re.findall(r'\((\d+)\)',open('dl/j_asteroidmoonsq.html.txt').read()))
DR4T={271,317,641,930,1509,4417,5256,6314,9086,9356,10359,12331,18362,19610,19639,22278,26469,28598,32953,33774,77865,78188,99097,109422,123384}
def tag(n): return '|'.join(k for k,s in dict(L24=L24,F343=F343,FTR=TR,DR4T=DR4T,JOHN=J,JQ=JQ,DR4=offi).items() if n in s)
d['tag']=d.num.map(tag)
sb=pd.read_parquet('../../shared/sbdb.parquet',columns=['pdes','full_name','class','diameter','rot_per']); sb=sb[sb.pdes.isin(d.num.astype(str))].drop_duplicates('pdes'); sb.index=sb.pdes.astype(int)
for c in ('diameter','rot_per','class','full_name'): d[c]=d.num.map(sb[c])
s=d[d.num>1000].sort_values('lp')
print('list sizes',len(L24),len(F343),len(TR),len(J),len(JQ))

print('--- shortlist num>1000, lp<-7.5')
def phys(r):
    D=r.diameter if r.diameter>0 else np.nan; 
    GM=6.674e-11*2000*np.pi/6*(D*1e3)**3; a=(GM*(r.P*86400)**2/39.478)**(1/3)/1e3
    return a,max(r.A,r.B)/a
q=s[(s.lp<-7.5)].copy()
if len(q):
    z=q.apply(phys,axis=1,result_type='expand'); q['a_kep']=z[0]; q['fshift']=z[1]
    print(q[['num','full_name','N','nw','P','lp','gap','R','P2','nw_lp','A','B','kph','rchi','g','diameter','rot_per','opd','a_kep','fshift','tag']].round(3).to_string())
print('--- new small')
q=s[(s.lp<-6.5)&(s.gap>1.2)&(s.tag=='')&~((s.kph.abs()>6))].copy()
z=q.apply(phys,axis=1,result_type='expand'); q['a_kep']=z[0]; q['fshift']=z[1]
print(q[['num','full_name','N','nw','P','lp','gap','R','P2','nw_lp','A','B','kph','rchi','g','diameter','rot_per','fshift']].round(3).to_string())
n0=d[d.nw_lp.notna()&(d.num>1000)]; print('N with null',len(n0))
q.num.to_csv('new.txt',index=False,header=False)
