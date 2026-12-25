import pandas as pd,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ids=[506347305284704896,430940392672798976,3119733165713513088,6213270870612138880,1861652994654889856,1284013458488521216]
f,a=plt.subplots(3,2,figsize=(15,12))
for s,x in zip(ids,a.flat):
    d=pd.read_csv(f'ztf/{s}.csv')
    for b,c in zip(('zg','zr','zi'),'grk'):
        y=d[d.filt==b]; x.plot(y.mjd,y.mag,'.',c=c,ms=3)
    x.set_title(s); x.invert_yaxis()
plt.tight_layout(); plt.savefig('p1.png',dpi=60)
