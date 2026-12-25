import json,sys,numpy as np,pandas as pd
pd.set_option('display.width',260,'display.max_columns',40,'display.max_rows',200)
k=set(pd.read_csv('hosts.csv').tic)
def rd(f):
    R=[]
    for l in open(f):
        o=json.loads(l)
        if o['status']!='OK': continue
        ev=np.array([e[2] for e in o.get('ev',[])]);n=len(ev);s=np.sort(ev)[::-1]
        o['nev']=n;o['z']=ev.sum()/np.sqrt(n) if n else 0;o['zcl']=np.minimum(ev,2.5*max(np.median(ev),.3)).sum()/np.sqrt(n) if n else 0
        o['ztop']=s[1:].sum()/np.sqrt(n-1) if n>1 else 0
        o['known']=o['tic'] in k;R.append(o)
    return pd.DataFrame(R)
d=rd(sys.argv[1])
p=d[(d.nev>=3)&(d.zcl>6.5)&(d.ztop>6)]
sgl=d[(d.ssnr>9)&(d.ssnr/d.supsnr>2)]
print(sys.argv[1],'n',len(d),'known',d.known.sum(),'periodic pass',len(p),'single-event pass',len(sgl))
print(p.sort_values('zcl',ascending=False)[['tic','known','nsec','rad','p','dur','snr','snr2','nev','z','zcl','ztop','depth','snr_red','half_sig','oe_sig','sec_sig','bright_sig','shape']].round(3).to_string(index=False))
print(sgl.sort_values('ssnr',ascending=False)[['tic','known','rad','sig1h','ssnr','supsnr','st','sdep','sdur']].round(2).head(30).to_string(index=False))
