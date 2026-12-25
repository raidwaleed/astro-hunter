from sp import *;import pandas as pd
d=pd.read_csv('wd_sel.csv',dtype={'gaia_source_id':str});r=many(d.obsid)
print(sum(x is None for x in r),"failed")
R=[]
for i,x in d.iterrows():
    try:w,f,iv,h=load(x.obsid)
    except Exception as e: print(x.obsid,e);continue
    q=dict(uid=x.uid,gaia=x.gaia_source_id,G=round(x.gaia_g_mean_mag,2),lmjd=x.lmjd,obsid=x.obsid,snrg=round(x.snrg),cls=x.wd_subclass)
    for l,v in L.items():
        e,s=ew(w,f,iv,*v);q[l]=round(e,1);q['s_'+l]=round(s,1)
    R.append(q)
R=pd.DataFrame(R);R.to_csv('wd_ew.csv',index=False)
pd.set_option('display.width',250,'display.max_rows',300)
print(R[['uid','G','lmjd','snrg','cls','Hb','s_Hb','Hg','HeI4471','s_HeI4471','HeI5876','s_HeI5876','HeI6678','HeII4686','Ha','s_Ha']].to_string())
