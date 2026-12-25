import numpy as np
from fit import *
from survey_h import singles
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(3,1,figsize=(12,8))
for col,a in (('PDCSAP_FLUX',ax[0]),('SAP_FLUX',ax[1]),('SAP_BKG',ax[2])):
    g=segs(233190203,col)
    if col!='SAP_BKG':
        for y in g:
            c=S.clean_segment(y,'x')
            if c and singles([c],1.45,.8)['ssnr']>0:
                b=singles([c],1.45,.8);print(col,y['sector'],{k:round(float(v),2) for k,v in b.items()},'pts in window',int(sum(abs(c[0]-b['st'])<.15)),flush=True)
    y=[q for q in g if q['sector']==15][0];m=abs(y['t']-1722.67)<2;a.plot(y['t'][m],y['x'][m],'.-',ms=3);a.set_title(col+' TIC 233190203 S15')
plt.tight_layout();plt.savefig('p4.png',dpi=60)
