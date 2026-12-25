import requests,pandas as pd
A="https://api-lsst.alerce.online/object_api/list_objects";out=[]
for p in range(1,40):
  try: j=requests.get(A,params=[('survey','lsst'),('classifier','stamp_classifier_rubin_beta_20260421'),('class_name','asteroid'),('ranking',1),('n_det',4),('n_det',100000),('page_size',200),('page',p),('order_by','deltamjd'),('order_mode','DESC')],timeout=60).json();i=j['items']
  except Exception as e: print('ERR',p,str(e)[:80]);continue
  out+=i;print(p,i[-1]['deltamjd'],flush=True)
  if not j['has_next'] or i[-1]['deltamjd']<1: break
d=pd.DataFrame(out).drop_duplicates('oid');d=d[d.deltamjd>=1];d.to_pickle('al_AST.pkl');print('DONE',len(d))
