import pandas as pd,sys
from up import *
from binv import binv
L=[('V0168',0,0),('V0181',0,0),('V0420',0,0)]
v=pd.read_csv('v_id.csv',low_memory=False).set_index('id')
L=[('P84696',239.431411,27.464695),('P2447040',196.573989,53.652008)]
c="m.ra,m.dec,m.mjd_ep as mjd,m.w1mpro_ep,m.w1sigmpro_ep,m.w2mpro_ep,m.w2sigmpro_ep,m.qi_fact,m.saa_sep,m.moon_masked,m.cc_flags"
for a in range(2):
    try:
        d=neowise(range(len(L)),[x[1] for x in L],[x[2] for x in L],cols="m.ra,m.dec,m.mjd,m.w1mpro_ep,m.w1sigmpro_ep,m.w2mpro_ep,m.w2sigmpro_ep,m.qi_fact,m.saa_sep,m.moon_masked",tabn='allwise_p3as_mep',timeout=45); break
    except Exception as e: print('fail',str(e)[-250:],flush=True)
d['id']=[L[int(i)][0] for i in d.id]; d.to_csv('mep3.csv',index=False)
d['vis']=(d.mjd/90).round()
print(d[(d.qi_fact>0)].groupby(['id','vis']).agg(mjd=('mjd','median'),w1=('w1mpro_ep','median'),w2=('w2mpro_ep','median'),n=('mjd','size')).round(3).to_string())
