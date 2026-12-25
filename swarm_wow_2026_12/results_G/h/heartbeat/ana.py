import pandas as pd,sys,numpy as np
pd.set_option('display.width',260)
for f in sys.argv[1:]:
    o=pd.read_csv(f);print(f,len(o),o.err.value_counts().to_dict() if 'err' in o else '');o=o[o.dnear.notna()]
    g=(abs(o.phm)<=o.win);o['dw']=(o.om-o.gom+90)%180-90
    print('n',len(o),'top peak at Gaia periastron',g.sum(),'chance',round((2*o.win).clip(upper=1).sum(),1),'and |dw|<25:',(g&(abs(o.dw)<25)).sum())
    # null: peak within same window shifted by .25 and .5
    for s in (.2,-.2,.35,-.35): print(' shift',s,(abs((o.phm-s+.5)%1-.5)<=o.win).sum(),'& dw',((abs((o.phm-s+.5)%1-.5)<=o.win)&(abs(o.dw)<25)).sum())
    k=o[g&(o.dmax>.1)&(o.dmax>2.5*o.med)].sort_values('dmax',ascending=False)
    print(k[['tic','P','e','pred','dmax','phn','win','med','rchi','a','A2','om','gom','dw','ns','nsec','Tmag','known']].round(3).head(60).to_string())
