import pandas as pd,math
pd.set_option('display.width',240)
d=pd.read_parquet('tno.parquet')
d['yr']=d.full_name.str.extract(r'\(((?:19|20)\d\d) ')[0].fillna(d.pdes.str[:4]).astype(float)
def res(a):
    b=[]
    for q in range(1,6):
        for p in range(q+1,q*14):
            if math.gcd(p,q)>1: continue
            if abs(a-30.0699*(p/q)**(2/3))<.004*a: b.append(f'{p}:{q}')
    return ' '.join(b[:4])
d['res']=d.ab.map(res);d['rel']=d.sigma_a/d.a
s=['pdes','ab','qb','ib','omb','wb','varpi','r','H','condition_code','data_arc','first_obs','last_obs','n_obs_used','sigma_a','res']
n=d[d.yr>=2024];print('2024+',len(n),'arc>200',(n.data_arc>200).sum(),'arc>90',(n.data_arc>90).sum(),'rel<.05',(n.rel<.05).sum())
m=(d.yr>=2019)&(d.rel<.1)&(d.data_arc>90)&(((d.ab>49)&(d.qb>40))|(d.ab>100)|(d.ib>45))
print(d[m][s].sort_values('ab').round(2).to_string(index=False))
m=(d.ib>60);print(d[m][s].round(2).to_string(index=False))
print('short arc extremes 2024+');m=(d.yr>=2024)&(d.data_arc>25)&((d.ab>150)|(d.r>65)|(d.ib>45)|((d.qb>45)&(d.ab>50)))
print(d[m][s].sort_values('data_arc').tail(45).round(2).to_string(index=False))
d.to_parquet('tno2.parquet')
