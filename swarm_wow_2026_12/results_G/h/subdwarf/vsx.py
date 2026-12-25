import pandas as pd,requests,time
b=pd.read_pickle('sample.pkl');out=[]
for i in range(0,len(b),500):
    c=b.iloc[i:i+500]
    q='<<====LIST\n'+'\n'.join(f'{r:.6f} {d:+.6f}' for r,d in zip(c.RA_ICRS,c.DE_ICRS))+'\n====LIST\n'
    p=f'-source=B/vsx/vsx\n-out.max=unlimited\n-c.rs=8\n-sort=_r\n-out=OID,Name,Type,max,min,Period,RAJ2000,DEJ2000\n-out.add=_1,_r\n-c={q}'
    for k in range(3):
        r=requests.post('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv',data=p,timeout=100)
        if '#Column' in r.text:break
        time.sleep(3)
    else:print('FAIL',i,r.status_code,r.text[-200:])
    out.append(r.text);print(i,sum(1 for l in r.text.splitlines() if l and l[0]!='#'),flush=True)
open('dl/vsx.txt','w').write('\n'.join(out))
